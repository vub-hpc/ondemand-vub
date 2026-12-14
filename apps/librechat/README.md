# LibreChat with Ollama

An Open OnDemand app that runs LibreChat with Ollama on a GPU node.

Adapted from Duke's [ood-ollama-librechat](https://gitlab.oit.duke.edu/flamin-hot/ood-ollama-librechat)
app (MIT, see [LICENSE](LICENSE)), using their
[librechat-apptainer](https://gitlab.oit.duke.edu/flamin-hot/librechat-apptainer) image.

## VUB changes

- **Access:** everything runs in a private network namespace (`unshare` + `slirp4netns`), reached
  through OOD's `/rnode` proxy. Caddy only lets in the browser that holds the session cookie and
  logs the user in automatically, so no LibreChat credentials are shown or typed.
- **Ollama:** loaded from the site `ollama` module (newest CUDA build the GPU supports) instead of
  the image; models come from `/databases/ollama` or a directory picked in the form.
- **Image:** the Duke image with updated versions and Ollama commented out
  (`/apps/brussel/containers/librechat`). Its runscript is not used: `template/launch.sh` starts
  MongoDB, Caddy and LibreChat.
- **Data:** chats, settings and uploads persist per user in `$VSC_DATA/.librechat`
  (one session at a time).
- **Config:** a fixed `template/librechat.yaml`; the model list is fetched from Ollama, file search
  (RAG) is disabled and attached PDFs are sent to the model as text.
- **Form:** VUB's shared fields (cluster, GPU fraction, hours, working dir) instead of Duke's.
