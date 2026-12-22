#!/usr/bin/env bash
# Resolve a SharePoint folder link via Microsoft Graph, then download it or upload results with rclone.
#   sharepoint_rclone.sh download
#       copy the folder to $DATA_DIR/<name>; writes $OOD_SESSION_STAGED_ROOT/sharepoint.env (LOCAL, DRIVE_ID, ITEM_ID)
#   sharepoint_rclone.sh upload [extra rclone flags, e.g. --dry-run]
#       copy $DATA_DIR/<name>/output to output/ in the folder (copy only: nothing online is deleted)
# A fresh access token is fetched on every call, so a long run in between does not matter.
# The rclone remote is defined only through environment variables (nothing in ~/.config/rclone)
# and is rooted at the folder's item ID, so rclone never walks/creates the parent folders.
# Expects exported: CONF, DATA_DIR, SHAREPOINT_LINK, ONEDRIVE_CLIENT_ID
set -euo pipefail

mode=${1:?usage: $0 download|upload [rclone flags]}; shift

module load rclone/1.68.1

# 1. Access token from the onedrive client's refresh token (token never printed)
REFRESH_TOKEN=$(cat "$CONF/refresh_token")
tokjson=$(curl -sf https://login.microsoftonline.com/common/oauth2/v2.0/token \
  --data-urlencode client_id="$ONEDRIVE_CLIENT_ID" \
  --data-urlencode grant_type=refresh_token \
  --data-urlencode "refresh_token=$REFRESH_TOKEN" \
  --data-urlencode 'scope=Files.ReadWrite.All Sites.ReadWrite.All offline_access')
TOKEN=$(jq -r .access_token <<<"$tokjson")
[[ -n "$TOKEN" && "$TOKEN" != null ]] || { echo "ERROR: could not get an access token"; exit 1; }
expiry=$(date -u -d "+$(jq -r .expires_in <<<"$tokjson") seconds" +%Y-%m-%dT%H:%M:%SZ)

# 2. Resolve the link with /shares
enc="u!$(printf '%s' "$SHAREPOINT_LINK" | base64 -w0 | tr '+/' '-_' | tr -d '=')"
item=$(curl -sf -H "Authorization: Bearer $TOKEN" \
  "https://graph.microsoft.com/v1.0/shares/$enc/driveItem?\$select=id,name,folder,parentReference") \
  || { echo "ERROR: could not resolve link (no access, or not a SharePoint 'Copy link' link)"; exit 1; }

jq -e .folder >/dev/null <<<"$item" || { echo "ERROR: link points to a file, not a folder"; exit 1; }

DRIVE_ID=$(jq -r .parentReference.driveId <<<"$item")
ITEM_ID=$(jq -r .id <<<"$item")
name=$(jq -r .name <<<"$item")
LOCAL="$DATA_DIR/$name"

# 3. rclone remote "sp:" from env vars only; root = the shared folder itself
#    RCLONE_CONFIG points at a file in the (700) confdir, so ~/.config/rclone is never read or written
export RCLONE_CONFIG="$CONF/rclone.conf"
export RCLONE_CONFIG_SP_TYPE=onedrive
export RCLONE_CONFIG_SP_CLIENT_ID="$ONEDRIVE_CLIENT_ID"
export RCLONE_CONFIG_SP_DRIVE_ID="$DRIVE_ID"
export RCLONE_CONFIG_SP_DRIVE_TYPE=documentLibrary
export RCLONE_CONFIG_SP_ROOT_FOLDER_ID="$ITEM_ID"
RCLONE_CONFIG_SP_TOKEN=$(jq -cn --arg a "$TOKEN" --arg r "$REFRESH_TOKEN" --arg e "$expiry" \
  '{access_token:$a, token_type:"Bearer", refresh_token:$r, expiry:$e}')
export RCLONE_CONFIG_SP_TOKEN
unset TOKEN REFRESH_TOKEN tokjson

case $mode in
  download)
    # 4. Download: remote -> local only, never creates anything online
    echo "Downloading SharePoint folder '$name' to $LOCAL"
    rclone copy sp: "$LOCAL" --create-empty-src-dirs --stats 500s --stats-log-level NOTICE
    # 5. Hand the results of the lookup to the next steps
    printf 'LOCAL=%q\nDRIVE_ID=%q\nITEM_ID=%q\n' "$LOCAL" "$DRIVE_ID" "$ITEM_ID" \
      > "$OOD_SESSION_STAGED_ROOT/sharepoint.env"
    ;;
  upload)
    # 4. Upload: local results -> output/ inside the shared folder (copy, never sync)
    echo "Uploading $LOCAL/output to '$name/output'"
    rclone copy "$LOCAL/output" sp:output --stats 500s --stats-log-level NOTICE "$@"
    ;;
  *) echo "ERROR: unknown mode '$mode' (use download or upload)"; exit 1 ;;
esac
