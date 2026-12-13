#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export SALTMERE_CLOUD=0 HOST=127.0.0.1 PORT=4188
if [[ -f runtime/node ]]; then
  [[ -x runtime/node ]] || chmod u+x runtime/node
  exec ./runtime/node server/index.js
fi
exec node server/index.js
