#!/usr/bin/env bash
set -euo pipefail

# Installer & Prerequisite Checker for am-skills plugin
# Usage:
#   bash install.sh                                  # Check prerequisites & install for Antigravity (default)
#   bash install.sh --target claude                  # Install for Claude Code (~/.claude/plugins & ~/.claude/skills)
#   bash install.sh --target agents                  # Install to standard ~/.agents/skills (Codex, Cursor, Copilot, Windsurf, OpenCode)
#   bash install.sh --target all                     # Install to all supported AI agent directories
#   bash install.sh --check                          # Only check prerequisites
#   bash install.sh --copy [--target <target>]       # Copy clean files (excluding .git & caches) instead of symlinking

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_NAME="am-skills"
SKILLS=("web-quiz-assistant" "dev-docs" "iot-product-manual" "iot-product-protocol" "iot-product-device" "iot-product-video-demo" "software-video-demo" "iot-docms-pack")

MODE="symlink"
CHECK_ONLY=false
TARGET="antigravity"

usage() {
  cat <<EOF
Usage: bash install.sh [--check] [--copy] [--target <target>]
  --check            Verify prerequisites without installing
  --copy             Copy clean plugin/skill directories instead of creating symlinks
  --target <target>  Target AI agent runtime (default: antigravity)
                     Values: antigravity | agents | codex | claude | cursor | gemini | opencode | all
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check) CHECK_ONLY=true; shift ;;
    --copy) MODE="copy"; shift ;;
    --target)
      if [[ $# -lt 2 ]]; then
        echo "Error: --target requires a value." >&2
        exit 1
      fi
      TARGET="$2"
      shift 2
      ;;
    --target=*)
      TARGET="${1#*=}"
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$TARGET" in
  antigravity|agents|codex|claude|cursor|gemini|opencode|all) ;;
  *)
    echo "Error: unsupported --target '$TARGET'." >&2
    usage >&2
    exit 1
    ;;
esac

echo "=== Checking Prerequisites for ${PLUGIN_NAME} ==="
MISSING=0

if command -v python3 >/dev/null 2>&1; then
  echo "[OK] python3: $(python3 --version 2>&1)"
else
  echo "[WARN] python3 not found (required for PDF export and GSPE parsers)"
fi

if command -v node >/dev/null 2>&1; then
  echo "[OK] node: $(node -v)"
else
  echo "[MISSING] node (required to run chrome-devtools-mcp via npx)"
  MISSING=1
fi

if command -v npx >/dev/null 2>&1; then
  echo "[OK] npx: $(npx --version)"
else
  echo "[MISSING] npx (included with Node.js/npm)"
  MISSING=1
fi

CHROME_BIN=""
for bin in google-chrome chromium chromium-browser; do
  if command -v "$bin" >/dev/null 2>&1; then
    CHROME_BIN="$bin"
    break
  fi
done

if [[ -n "$CHROME_BIN" ]]; then
  echo "[OK] browser: $CHROME_BIN"
else
  echo "[WARN] No Chrome/Chromium binary found in PATH (needed by chrome-devtools MCP and PDF export)"
fi

if command -v ffmpeg >/dev/null 2>&1; then
  echo "[OK] ffmpeg: $(ffmpeg -version | head -n 1)"
else
  echo "[INFO] ffmpeg not found (optional; required for video demo skills)"
fi

if command -v ffprobe >/dev/null 2>&1; then
  echo "[OK] ffprobe: available"
else
  echo "[INFO] ffprobe not found (optional; recommended for video demo skills)"
fi

if command -v edge-tts >/dev/null 2>&1; then
  echo "[OK] edge-tts: $(command -v edge-tts)"
elif [[ -x "${HOME}/.local/bin/edge-tts" ]]; then
  echo "[OK] edge-tts: ${HOME}/.local/bin/edge-tts"
else
  echo "[INFO] edge-tts not found (optional; required for TTS voiceover in video demo skills)"
fi

if [[ "$MISSING" -ne 0 ]]; then
  echo ""
  echo "Please install Node.js (v18+) and Google Chrome/Chromium, then configure chrome-devtools MCP."
  echo "See README.md for the MCP configuration snippet."
fi

if [[ "$CHECK_ONLY" == true ]]; then
  exit "$MISSING"
fi

copy_clean_dir() {
  local src="$1"
  local dst="$2"
  rm -rf "$dst"
  mkdir -p "$dst"
  tar \
    --exclude='.git' \
    --exclude='.pytest_cache' \
    --exclude='.superpowers' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='tests' \
    --exclude='docs/superpowers' \
    --exclude='TASK.md' \
    -cf - -C "$src" . | tar -xf - -C "$dst"
}

install_plugin_bundle() {
  local plugin_dir="$1"
  local dest="${plugin_dir}/${PLUGIN_NAME}"
  mkdir -p "$plugin_dir"
  if [[ "$MODE" == "copy" ]]; then
    copy_clean_dir "$SCRIPT_DIR" "$dest"
  else
    rm -rf "$dest"
    ln -sfn "$SCRIPT_DIR" "$dest"
  fi
  echo "[PLUGIN INSTALLED] $dest"
}

install_skills_dir() {
  local skills_root="$1"
  mkdir -p "$skills_root"
  for skill in "${SKILLS[@]}"; do
    local src="${SCRIPT_DIR}/skills/${skill}"
    local dst="${skills_root}/${skill}"
    if [[ "$MODE" == "copy" ]]; then
      copy_clean_dir "$src" "$dst"
    else
      rm -rf "$dst"
      ln -sfn "$src" "$dst"
    fi
  done
  echo "[SKILLS INSTALLED] ${skills_root} (${#SKILLS[@]} skills: ${SKILLS[*]})"
}

install_antigravity() {
  install_plugin_bundle "${HOME}/.gemini/config/plugins"
  # Clean up legacy flat Antigravity symlinks so skills load via plugin namespace (am-skills:*)
  for legacy in \
    "${HOME}/.gemini/antigravity-cli/skills/documentaion-dev-gen" \
    "${HOME}/.gemini/antigravity-cli/skills/web-quiz-assistant" \
    "${HOME}/.gemini/antigravity-cli/skills/iot-product-web" \
    "${HOME}/.gemini/antigravity-cli/skills/iot-product-manual"; do
    if [[ -L "$legacy" ]]; then
      rm -f "$legacy"
    fi
  done
}

install_claude() {
  install_plugin_bundle "${HOME}/.claude/plugins"
  install_skills_dir "${HOME}/.claude/skills"
}

echo ""
echo "=== Installing ${PLUGIN_NAME} (mode=${MODE}, target=${TARGET}) ==="

case "$TARGET" in
  antigravity) install_antigravity ;;
  agents|codex) install_skills_dir "${HOME}/.agents/skills" ;;
  claude) install_claude ;;
  cursor) install_skills_dir "${HOME}/.cursor/skills" ;;
  gemini) install_skills_dir "${HOME}/.gemini/skills" ;;
  opencode) install_skills_dir "${HOME}/.config/opencode/skills" ;;
  all)
    install_antigravity
    install_skills_dir "${HOME}/.agents/skills"
    install_claude
    install_skills_dir "${HOME}/.cursor/skills"
    install_skills_dir "${HOME}/.gemini/skills"
    install_skills_dir "${HOME}/.config/opencode/skills"
    ;;
esac

echo ""
echo "Done! Restart your agent CLI/IDE or open a new session to load ${PLUGIN_NAME}."
echo "Make sure 'chrome-devtools' MCP is enabled in your client config for browser-based skills."
