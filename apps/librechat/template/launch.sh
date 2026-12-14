#!/bin/bash
# Runs inside the sif, in the network namespace (see namespace.sh).
# Replaces the sifs runscript so that all runtime logic is in these files.
set -u

# Write logs to session directory
LOGS="$OOD_SESSION_STAGED_ROOT"

export LIBRECHAT_LOG_DIR="$LOGS/librechat-logs"
mkdir -p "$LIBRECHAT_LOG_DIR" "$MONGO_DATA_DIR"

export MONGO_URI="mongodb://127.0.0.1:${MONGO_PORT}/LibreChat"

# Start MongoDB (no auth since inside network namespace)
echo "MongoDB log: $LOGS/mongod.log"
mongod \
    --bind_ip 127.0.0.1 \
    --port "$MONGO_PORT" \
    --dbpath "$MONGO_DATA_DIR" \
    --logpath "$LOGS/mongod.log" \
    --nounixsocket \
    --fork > /dev/null \
    || {
        echo "mongod failed to start (another LibreChat session running?)" >&2
        exit 1
    }

# Create LibreChat user; first user is admin
# Librechat persisted data is tied to this user
# The password is answered on stdin: as an argument it would show up in ps
out=$(
    cd /app &&
    printf '%s\n' "$LIBRECHAT_PASSWORD" |
    npm run create-user -- \
        "$LIBRECHAT_EMAIL" \
        "$USER" \
        "$USER" \
        --email-verified=true 2>&1
) || {
    if grep -q 'already exists' <<< "$out"; then
        echo "LibreChat user already exists; continuing."
    else
        echo "$out" >&2
        echo "ERROR: LibreChat user creation failed." >&2
        exit 1
    fi
}

# Json Web Token for the user, injected by Caddy
# This is to work around OOD's Apache stripping the Authorization header from requests.
# LibreChat only reads the user id and issue time from it; signed HS256 with JWT_SECRET
user_id=$(
    mongosh "$MONGO_URI" \
        --quiet \
        --eval 'print(db.users.findOne({ email: process.env.LIBRECHAT_EMAIL })._id.toString())'
) || {
    echo "ERROR: LibreChat user not found." >&2
    exit 1
}

# Helper: JWTs use base64url without padding
b64url () {
    basenc --base64url -w0 |
    tr -d '='
}

header=$(
    printf '{"alg":"HS256","typ":"JWT"}' |
    b64url
)

now=$(date +%s)  # %s -> unix time
payload=$(
    printf '{"id":"%s","iat":%d,"exp":%d}' "$user_id" "$now" $((now + 86400)) |
    b64url
)

# JWT_SECRET will be visible in ps while openssl runs
# TODO: with OpenSSL >= 4.0 in the image, use -hmac-env JWT_SECRET to keep it out of ps
signature=$(
    printf '%s.%s' "$header" "$payload" |
    openssl dgst -sha256 -hmac "$JWT_SECRET" -binary |
    b64url
)
[ -n "$signature" ] || {
    echo "ERROR: JWT signing failed." >&2
    exit 1
}

LIBRECHAT_JWT="$header.$payload.$signature"

# Start Caddy: the only entry point (slirp forwards $port here).
# Handles cookie gate + JWT injection. (See Caddyfile.)
echo "Caddy log: $LOGS/caddy.log"
LIBRECHAT_JWT="$LIBRECHAT_JWT" /usr/bin/caddy run \
    --adapter caddyfile \
    --config "$OOD_SESSION_STAGED_ROOT/Caddyfile" \
    >> "$LOGS/caddy.log" 2>&1 &

# Start LibreChat
echo "LibreChat log: $LOGS/output.log"
export SCHEDULES_SINGLE_PROCESS=true
export NODE_ENV=production
cd /app && PORT="$LIBRECHAT_PORT" exec npm run backend
