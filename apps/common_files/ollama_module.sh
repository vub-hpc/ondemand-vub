# Prints the newest supported Ollama module, usage e.g.:
#   modules_to_load+=("$(latest_ollama_module)") || exit 1
latest_ollama_module () {
    local versions
    versions=$(module -t avail ollama/ 2>/dev/null | grep "^ollama/.*CUDA")

    # Drop CUDA versions > 12 for pascal
    if [[ $VSC_ARCH_LOCAL == "broadwell" ]]; then
        versions=$(awk -F'CUDA-' '{ split($2, v, "."); if (v[1] <= 12) print }' <<< "$versions")
    fi

    [ -n "$versions" ] || {
        echo "ERROR: no supported Ollama module." >&2
        return 1
    }
    sort -V <<< "$versions" | tail -1
}
