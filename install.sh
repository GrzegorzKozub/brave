#!/usr/bin/env bash
set -eo pipefail -ux

DIR=$(dirname "$(realpath "$0")")
 HOSTS=$XDG_CONFIG_HOME/BraveSoftware/Brave-Origin/NativeMessagingHosts

mkdir -p "$HOSTS"

for MANIFEST in "$DIR"/*/host/*.json; do
  jq --arg path "$(dirname "$MANIFEST")/host.py" '.path = $path' "$MANIFEST" > "$HOSTS/$(basename "$MANIFEST")"
done
