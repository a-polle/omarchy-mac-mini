#!/bin/bash
# Only probe a locked session. Do not unlock or send input.
set -eu
[[ $1 == cpu || $1 == gpu ]]
instances=$(hyprctl instances -j)
export HYPRLAND_INSTANCE_SIGNATURE=$(jq -er 'select(length==1)|.[0].instance' <<<"$instances")
export WAYLAND_DISPLAY=$(jq -er 'select(length==1)|.[0].wl_socket' <<<"$instances")
[[ -n "$HYPRLAND_INSTANCE_SIGNATURE" && -n "$WAYLAND_DISPLAY" ]]
omarchy-hyprland-session-locked
exec gliff-server --stdio --headless --instance "$HYPRLAND_INSTANCE_SIGNATURE" --video "$1"
