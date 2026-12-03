# The slirp hostfwd opens ${port} before LibreChat is up, so a port check passes too early;
# instead ask LibreChat's /health through Caddy (with the gate cookie)
# The cookie is passed on stdin (-H @-) so the token does not show up in ps
wait_until_librechat_ready () {
  local maxwait=$1
  while ((maxwait-- > 0)); do
    curl -sf -o /dev/null -H @- "http://localhost:${port}/health" \
      <<< "Cookie: _ood_token_${OOD_TOKEN_NAME}=${OOD_TOKEN}" && return
    sleep 1
  done
  return 1
}

# Wait for the LibreChat server to start
echo "Waiting for LibreChat server behind port ${LIBRE_PORT}..."
echo "TIMING - Starting wait at: $(date)"
if wait_until_librechat_ready 90; then
  echo "Discovered LibreChat server ready on port ${LIBRE_PORT}!"
  echo "TIMING - Wait ended at: $(date)"
else
  echo "Timed out waiting for LibreChat server on port ${LIBRE_PORT}!"
  echo "TIMING - Wait ended at: $(date)"
  pkill -P "${SCRIPT_PID}"
  clean_up 1
fi
sleep 2
