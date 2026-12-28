#!/usr/bin/env bash
set -euo pipefail

# Assemble final 1080p demo video from recorded scenes, optional intro/outro,
# voiceover audio, and background music (BGM) with ffmpeg sidechain auto-ducking.
#
# Usage:
#   bash assemble_demo.sh --list scenes.txt --out final.mp4 [--vo vo.mp3] [--bgm bgm.mp3] [--bgm-vol 0.22]

LIST_FILE=""
OUT_FILE=""
VO_FILE=""
BGM_FILE=""
BGM_VOL="0.22"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --list) LIST_FILE="$2"; shift 2 ;;
    --out) OUT_FILE="$2"; shift 2 ;;
    --vo) VO_FILE="$2"; shift 2 ;;
    --bgm) BGM_FILE="$2"; shift 2 ;;
    --bgm-vol) BGM_VOL="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: bash assemble_demo.sh --list <concat.txt> --out <out.mp4> [--vo vo.mp3] [--bgm bgm.mp3] [--bgm-vol 0.22]"
      exit 0
      ;;
    *) echo "Unknown arg: $1" >&2; exit 1 ;;
  esac
done

if [[ -z "$LIST_FILE" || -z "$OUT_FILE" ]]; then
  echo "Error: --list and --out are required." >&2
  exit 1
fi

if [[ ! -f "$LIST_FILE" ]]; then
  echo "Error: concat list file not found: $LIST_FILE" >&2
  exit 1
fi

if [[ -n "$VO_FILE" && ! -f "$VO_FILE" ]]; then
  echo "Error: voiceover file not found: $VO_FILE" >&2
  exit 1
fi

if [[ -n "$BGM_FILE" && ! -f "$BGM_FILE" ]]; then
  echo "Error: BGM file not found: $BGM_FILE" >&2
  exit 1
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "Error: ffmpeg not found in PATH." >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT_FILE")"
TMP_VIDEO="$(mktemp --suffix=.mp4)"
trap 'rm -f "$TMP_VIDEO"' EXIT

# 1. Concatenate video clips (re-encode uniformly to 1920x1080 30fps h264 yuv420p)
ffmpeg -y -f concat -safe 0 -i "$LIST_FILE" \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 -an "$TMP_VIDEO"

VIDEO_DUR=""
if command -v ffprobe >/dev/null 2>&1; then
  VIDEO_DUR="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$TMP_VIDEO" || true)"
  if [[ -n "$VO_FILE" && -n "$VIDEO_DUR" ]]; then
    VO_DUR="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VO_FILE" || true)"
    if [[ -n "$VO_DUR" ]] && awk -v v="$VO_DUR" -v d="$VIDEO_DUR" 'BEGIN { exit !(v > d + 0.1) }'; then
      echo "[WARN] Voiceover (${VO_DUR}s) is longer than video (${VIDEO_DUR}s); audio will be trimmed to video length." >&2
    fi
  fi
fi

VO_PAD_FILTER="apad"
if [[ -n "$VIDEO_DUR" ]]; then
  VO_PAD_FILTER="apad=whole_dur=${VIDEO_DUR},atrim=0:${VIDEO_DUR}"
fi

# 2. Mix audio (VO + auto-ducked BGM, or VO-only, or BGM-only, or silent)
if [[ -n "$VO_FILE" && -n "$BGM_FILE" ]]; then
  ffmpeg -y -i "$TMP_VIDEO" -i "$VO_FILE" -stream_loop -1 -i "$BGM_FILE" \
    -filter_complex "[1:a]${VO_PAD_FILTER},asplit=2[vo_sc][vo_mix];[2:a]volume=${BGM_VOL}[bgm];[bgm][vo_sc]sidechaincompress=threshold=0.03:ratio=8:attack=25:release=350[ducked];[vo_mix][ducked]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[aout]" \
    -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT_FILE"
elif [[ -n "$VO_FILE" ]]; then
  ffmpeg -y -i "$TMP_VIDEO" -i "$VO_FILE" \
    -filter_complex "[1:a]${VO_PAD_FILTER},loudnorm=I=-16:TP=-1.5:LRA=11[aout]" \
    -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT_FILE"
elif [[ -n "$BGM_FILE" ]]; then
  ffmpeg -y -i "$TMP_VIDEO" -stream_loop -1 -i "$BGM_FILE" \
    -filter_complex "[1:a]volume=${BGM_VOL},loudnorm=I=-16:TP=-1.5:LRA=11[aout]" \
    -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT_FILE"
else
  mv "$TMP_VIDEO" "$OUT_FILE"
fi

echo "Assembled demo video: $OUT_FILE"
