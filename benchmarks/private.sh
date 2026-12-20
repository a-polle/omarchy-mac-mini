#!/bin/bash
set -euo pipefail
[[ ${ODESK_PRIVATE:-} == 1 && -S ${SWAYSOCK:-} && $SWAYSOCK == "$XDG_RUNTIME_DIR/"* ]]
case "$1" in window|terminals|play) ;; *) exit 2;; esac
swaymsg -q output '*' mode 1920x1080@60Hz
swaymsg -t get_outputs -r | jq -e 'length==1 and .[0].rect.width==1920 and .[0].rect.height==1080' >/dev/null
export WLR_BACKENDS=headless
exec python3 "$1.py" > "$1.jsonl"
