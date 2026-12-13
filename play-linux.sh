#!/usr/bin/env bash
# This is a Windows game running through Proton. Use a separate prefix per install.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
bin="$root/build/Coast/Windows/Saltmere/Binaries/Win64/Saltmere.exe"
if [[ ! -f "$bin" ]]; then
  echo 'Extract Saltmere-Play.zip from Releases first. The source archive has no executable.' >&2
  exit 2
fi
cd -- "$(dirname -- "$bin")"
args=(-dx11 -noraytracing -LightWater -windowed -ResX=1280 -ResY=720)
if [[ "${1:-}" == --dx12 ]]; then
  shift
  args[0]=-dx12
fi
prefix="${SALTMERE_PREFIX:-${XDG_DATA_HOME:-$HOME/.local/share}/saltmere}"
if [[ -n "${SALTMERE_PROTON:-}" ]]; then
  if [[ ! -x "$SALTMERE_PROTON" || "$SALTMERE_PROTON" != /* ]]; then
    echo 'SALTMERE_PROTON must be the absolute path of an executable GE-Proton proton script.' >&2
    exit 2
  fi
  export STEAM_COMPAT_DATA_PATH="$prefix/compat"
  export STEAM_COMPAT_CLIENT_INSTALL_PATH="${STEAM_COMPAT_CLIENT_INSTALL_PATH:-$prefix/client}"
  mkdir -p -- "$STEAM_COMPAT_DATA_PATH" "$STEAM_COMPAT_CLIENT_INSTALL_PATH"
  export UMU_ID=umu-default PROTON_USE_WOW64=1 PROTON_USE_XALIA=0
  export SteamAppId=0 SteamGameId=0
  exec "$SALTMERE_PROTON" run "$bin" "${args[@]}" "$@"
fi
if command -v umu-run >/dev/null 2>&1; then
  export WINEPREFIX="$prefix/umu" GAMEID=umu-default
  exec umu-run "$bin" "${args[@]}" "$@"
fi
echo 'Install umu-launcher, set SALTMERE_PROTON to a GE-Proton script, or add the game to Steam. See PLAY.md.' >&2
exit 2
