#!/bin/bash
set -eu
for format in 1280x720:30 1920x1080:30 1920x1080:60 3840x2160:30; do
 ffmpeg -nostdin -v error -f lavfi -i "testsrc2=size=${format%:*}:rate=${format#*:}" -t 4 -c:v libx264 -threads 3 -preset veryfast -crf 23 -pix_fmt yuv420p "${format/:/-}.mp4"
done
for codec in libx265 libvpx-vp9 libsvtav1;do
 case $codec in
 libx265) flags=(-preset ultrafast -x265-params pools=3);;
 libvpx-vp9) flags=(-deadline realtime -cpu-used 6);;
 libsvtav1) flags=(-preset 11 -svtav1-params lp=3);;
 esac
 ffmpeg -nostdin -v error -i 1920x1080-30.mp4 -c:v "$codec" -threads 3 "${flags[@]}" -crf 32 "$codec.mkv"
done
