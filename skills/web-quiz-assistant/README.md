# `web-quiz-assistant`

A generic, browser-first Agent Skill for inspecting any website or LMS portal, handling diverse authentication flows safely, analyzing page/API structure, and assisting with quizzes or assignments under explicit user confirmation.

## Prerequisites

To run this skill on your desktop, you need:
1. **Node.js (v18+)** and `npx`
2. **Google Chrome** or **Chromium** installed on your machine
3. **`chrome-devtools` MCP server** enabled in your AI client (Antigravity, Claude Code, Gemini CLI, etc.):

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

## Quick Install

From the repository root (`am-skills`), run:

```bash
# Check prerequisites and install skill into your local skills directories
bash install.sh

# Or only check prerequisites
bash install.sh --check
```

After installing, **start a new session or restart your CLI/IDE** so `/web-quiz-assistant` appears in the slash-command list.

## Workflow Overview

1. **Ask for Target & Auth**: Requests the website URL and account/login method before opening anything.
2. **Open & Authenticate**: Opens the URL via browser tools (`chrome-devtools`), pausing for the user whenever SSO, 2FA, or CAPTCHA appears.
3. **Analyze First**: Inspects DOM structure, available quizzes/tasks, constraints (timers/attempts), and network/API calls in read-only mode.
4. **Confirm Task & Method**: Reports findings and asks **what** to work on and **which method** to use (Draft Only, Browser UI Assist, or Session API).
5. **Execute Safely**: Fills or drafts answers and always asks for confirmation before final submission.

## Structure

- `SKILL.md` — Core gated workflow, preflight check, and safety rules.
- `references/analysis-and-methods.md` — Auth pattern matrix, read-only reconnaissance checklist, and execution method comparison.
