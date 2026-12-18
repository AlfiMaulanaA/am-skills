#!/usr/bin/env bash
set -euo pipefail

# Installer & Prerequisite Checker for am-skills plugin
# Usage:
#   bash install.sh              # Check prerequisites & install plugin/skills
#   bash install.sh --check      # Only check prerequisites
#   bash install.sh --copy       # Copy files instead of symlinking

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_NAME="am-skills"
SKILLS=("web-quiz-assistant" "dev-docs" "iot-product-manual" "iot-product-protocol" "iot-product-device" "iot-product-kicad" "iot-product-video-demo")

MODE="symlink"
CHECK_ONLY=false

for arg in "$@"; do
  case "$arg" in
    --check) CHECK_ONLY=true ;;
    --copy) MODE="copy" ;;
    --help|-h)
      echo "Usage: bash install.sh [--check] [--copy]"
      echo "  --check  Verify prerequisites without installing"
      echo "  --copy   Copy plugin/skill directories instead of creating symlinks"
      exit 0
      ;;
  esac
done

echo "=== Checking Prerequisites for ${PLUGIN_NAME} ==="
MISSING=0

if command -v python3 >/dev/null 2>&1; then
  echo "[OK] python3: $(python3 --version 2>&1)"
else
  echo "[WARN] python3 not found (required for dev-docs PDF export)"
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

if command -v kicad-cli >/dev/null 2>&1; then
  echo "[OK] kicad-cli: $(kicad-cli --version 2>&1)"
else
  echo "[WARN] kicad-cli not found in PATH (optional, required for iot-product-kicad)"
fi

if [[ "$MISSING" -ne 0 ]]; then
  echo ""
  echo "Please install Node.js (v18+) and Google Chrome/Chromium, then configure chrome-devtools MCP."
  echo "See README.md for the MCP configuration snippet."
fi

if [[ "$CHECK_ONLY" == true ]]; then
  exit "$MISSING"
fi

echo ""
echo "=== Installing ${PLUGIN_NAME} (${MODE}) ==="

# 1. Install as Antigravity Plugin (~/.gemini/config/plugins/am-skills) for am-skills:<skill> namespace
PLUGIN_DIR="${HOME}/.gemini/config/plugins"
mkdir -p "$PLUGIN_DIR"
PLUGIN_DEST="${PLUGIN_DIR}/${PLUGIN_NAME}"
if [[ "$MODE" == "copy" ]]; then
  rm -rf "$PLUGIN_DEST"
  cp -r "$SCRIPT_DIR" "$PLUGIN_DEST"
else
  ln -sfn "$SCRIPT_DIR" "$PLUGIN_DEST"
fi
echo "[PLUGIN INSTALLED] $PLUGIN_DEST (provides am-skills:dev-docs, am-skills:web-quiz-assistant, am-skills:iot-product-manual, am-skills:iot-product-protocol, am-skills:iot-product-device, am-skills:iot-product-kicad, am-skills:iot-product-video-demo)"

# 2. Clean up legacy/flat symlinks so Antigravity loads skills via the plugin namespace (am-skills:*)
for legacy in \
  "${HOME}/.gemini/antigravity-cli/skills/documentaion-dev-gen" \
  "${HOME}/.gemini/antigravity-cli/skills/web-quiz-assistant" \
  "${HOME}/.gemini/antigravity-cli/skills/iot-product-web" \
  "${HOME}/.gemini/antigravity-cli/skills/iot-product-manual" \
  "${HOME}/.agents/skills/documentaion-dev-gen" \
  "${HOME}/.agents/skills/dev-docs" \
  "${HOME}/.agents/skills/web-quiz-assistant" \
  "${HOME}/.claude/skills/documentaion-dev-gen" \
  "${HOME}/.claude/skills/dev-docs" \
  "${HOME}/.claude/skills/web-quiz-assistant"; do
  if [[ -L "$legacy" ]]; then
    rm -f "$legacy"
  fi
done

echo ""
echo "Done! Restart your agent CLI/IDE or open a new session to use am-skills."
echo "Make sure 'chrome-devtools' MCP is enabled in your client config."
