#!/bin/bash
# Runs inside `unshare -rn` (see script.sh.erb): waits for slirp4netns, starts Ollama,
# then runs launch.sh in the sif (the sif's own runscript is bypassed).

echo $$ > "$NS_PID_FILE"

# Wait until tap0 device exists
if ! wait_for_file "$SLIRP_READY_FILE" 30; then
    echo "slirp4netns not ready" >&2
    exit 1
fi

# Start Ollama
echo "Modules to load: $MODULES_TO_LOAD, Ollama log: $OOD_SESSION_STAGED_ROOT/ollama.log"
(
  module load $MODULES_TO_LOAD || exit 1
  export OLLAMA_HOST="127.0.0.1:${OLLAMA_PORT}"
  export OLLAMA_NOPRUNE=1  # Needed if model dir is read-only
  export OLLAMA_NUM_THREADS="$SLURM_CPUS_ON_NODE"
  export OLLAMA_KEEP_ALIVE=-1  # Do not unload model after 5 mins
  exec ollama serve
) >> "$OOD_SESSION_STAGED_ROOT/ollama.log" 2>&1 &

# LibreChat, MongoDB and Caddy.
# LibreChat writes files to fixed paths in the (read-only) sif: bind persistent dirs there
mkdir -p "$LIBRECHAT_DATA_DIR/uploads" "$LIBRECHAT_DATA_DIR/images"
exec apptainer exec \
  --bind "$TMPDIR" --bind "$OOD_SESSION_STAGED_ROOT" --bind "$LIBRECHAT_HOME" \
  --bind "$LIBRECHAT_DATA_DIR/uploads:/opt/librechat/uploads" \
  --bind "$LIBRECHAT_DATA_DIR/images:/opt/librechat/client/public/images" \
  "$LIBRE_IMAGE" bash "$OOD_SESSION_STAGED_ROOT/launch.sh"
