#!/bin/bash
# Render the full video in 4 parallel segments into ./segments/, then concat + mux music.
cd "$(dirname "$0")" && mkdir -p segments
node render.cjs 0 840 segments/p0.mp4 30 png > segments/p0.log 2>&1 &
node render.cjs 840 1680 segments/p1.mp4 30 png > segments/p1.log 2>&1 &
node render.cjs 1680 2520 segments/p2.mp4 30 png > segments/p2.log 2>&1 &
node render.cjs 2520 3330 segments/p3.mp4 30 png > segments/p3.log 2>&1 &
wait
printf "file '%s'\n" segments/p0.mp4 segments/p1.mp4 segments/p2.mp4 segments/p3.mp4 > segments/list.txt
ffmpeg -y -f concat -safe 0 -i segments/list.txt -i ../music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" -movflags +faststart -shortest ../GAL_Nebrodi_Plus_4K.mp4
