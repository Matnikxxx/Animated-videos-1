#!/usr/bin/env bash
# Frames + narration + music + sfx + centre captions -> YouTube Shorts MP4 (1080x1920, 30 fps, H.264/AAC).
# usage: assemble.sh <frames dir> <voice.wav> <music.wav> <sfx.wav> <captions.ass> <fonts dir> <out.mp4>
set -euo pipefail
FR=$1 VOICE=$2 MUSIC=$3 SFX=$4 ASS=$5 FONTS=$6 OUT=$7
DUR=$(ls "$FR" | grep -c "\.jpg$" | awk '{print $1/30}')  # explicit end: -shortest can hang on the endless apad
ffmpeg -v error -nostats -y -framerate 30 -i "$FR/f%05d.jpg" -i "$VOICE" -i "$MUSIC" -i "$SFX" -filter_complex "
[1:a]aformat=channel_layouts=stereo,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=1.0,apad,asplit=2[v][key];
[2:a]volume=0.30[m];
[m][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[md];
[3:a]volume=0.45[s];
[v][md][s]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.35:level=false,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.79[a];
[0:v]ass=$ASS:fontsdir=$FONTS,format=yuv420p[vid]" \
  -map "[vid]" -map "[a]" -t "$DUR" -c:v libx264 -preset "${PRESET:-slow}" -crf "${CRF:-18}" -profile:v high -r 30 \
  -c:a aac -b:a 192k -ar 48000 "$OUT.tmp.mp4" || [ -s "$OUT.tmp.mp4" ]  # ffmpeg can exit non-zero after a harmless "No space left" message
# second pass on audio only: one-pass loudnorm in the mix lands anywhere from -11 to -14 LUFS, so re-level to -13 LUFS with true peak below -1 dB
ffmpeg -v error -nostats -y -i "$OUT.tmp.mp4" -c:v copy -af "aresample=192000,alimiter=limit=0.6:level=false,aresample=48000,loudnorm=I=-13:TP=-2:LRA=11" \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
rm -f "$OUT.tmp.mp4"
