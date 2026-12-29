#!/usr/bin/env bash
# Update the existing deployment through the established backup/migration tool.
set -euo pipefail

# Parse the whole operation before Git can replace this running script.
main() {
    cd "$(dirname "$0")/.."
    if [[ -n "$(git status --porcelain)" ]]; then
        echo 'Lokale endringer finnes. Oppdatering stoppet.' >&2
        exit 1
    fi

    git fetch origin main
    git switch main
    git merge --ff-only origin/main
    app_image=$(bash scripts/build-app-image.sh)
    exec python3 scripts/update-runtime.py --image "$app_image"
}

main
