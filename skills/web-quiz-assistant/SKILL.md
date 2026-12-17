---
name: web-quiz-assistant
description: >
  Use when asked to inspect, assist with, or complete quizzes, exams,
  assignments, or interactive forms on any website or LMS portal with
  varying authentication methods.
license: MIT
metadata:
  version: "1.0"
  mode: browser-first
compatibility: Requires a browser automation MCP (e.g., chrome-devtools) to open pages, inspect DOM/network requests, and interact with UI elements.
---

# `web-quiz-assistant` — Generic Web & Quiz Automation

A browser-first, human-in-the-loop workflow for inspecting any website or LMS portal, adapting to its authentication method, analyzing its structure, and executing quizzes or assignments only after explicit user confirmation.

**Core principle:** Inspect first, confirm target and method second, execute with human-in-the-loop guardrails.

---

## Prerequisites (Preflight Check)

Before starting Phase 2, verify that a browser automation MCP (`chrome-devtools`: `new_page`, `navigate_page`, `take_snapshot`, `list_network_requests`) is available in the current session.

- **If `chrome-devtools` tools are missing**: STOP and inform the user that this skill requires **Node.js (v18+)**, **Google Chrome/Chromium**, and the **`chrome-devtools` MCP server** (`npx -y chrome-devtools-mcp@latest`). Point them to [README.md](./README.md) for the exact setup snippet.

---

## Quick Reference: 5-Phase Gated Workflow

| Phase | Goal | Mandatory Gate / Stop Condition | Primary Tools |
|---|---|---|---|
| **1. Collect Input** | Get Target URL & Auth method | Ask user if URL or auth method is missing | Chat |
| **2. Open & Auth** | Open page & log in | Stop if SSO/2FA/CAPTCHA/anti-bot appears | `new_page`, `navigate_page`, `fill`, `click` |
| **3. Analyze (Read-Only)** | Map DOM, tasks, & network APIs | Never click Start Attempt, Submit, or mutate state | `take_snapshot`, `list_network_requests`, `get_network_request` |
| **4. Confirm Plan** | Present analysis & ask user | Ask **what** to work on + **which method** (A/B/C) | Chat |
| **5. Execute** | Draft, fill, or run chosen method | Pause and get explicit approval before final Submit | `fill`, `click`, or approved session request |

---

## Phase Details

### Phase 1: Collect Target & Auth Input
Before opening any page, ask the user for:
1. **Target URL**: Exact website or portal link.
2. **Account / Auth Method**: Credentials (username/email & password), token, or manual browser login (SSO, OAuth, 2FA).

If both are already provided, proceed to Phase 2.

### Phase 2: Open Browser & Authenticate
Open the URL with `chrome-devtools` (`new_page` or `navigate_page`), then inspect the login state with `take_snapshot`:
- **Already logged in**: Proceed to Phase 3.
- **Standard form login**: Fill credentials and submit.
- **SSO / OAuth / 2FA / OTP / CAPTCHA / Anti-Bot**: **STOP immediately** and ask the user to complete login/verification in the visible browser. Never attempt to bypass CAPTCHAs, proof-of-work gates, or access controls.

**Credential Hygiene**: Keep credentials in session memory only. Never write passwords, cookies, or tokens to repository files.

### Phase 3: Analyze the Website First (Read-Only)
Perform both **DOM inspection** and **Network inspection** before touching any quiz or assignment:
1. **DOM (`take_snapshot`)**: Identify menus, courses/modules, quizzes/assignments, deadlines, question types, timers, attempt limits, and proctoring/blur warnings.
2. **Network (`list_network_requests`, `get_network_request`)**: Check whether the site uses REST/GraphQL JSON APIs, CSRF tokens, or server-rendered HTML forms.

See [references/analysis-and-methods.md](./references/analysis-and-methods.md) for the auth matrix, inspection checklist, and method details.

Report findings using this structure:
- **Portal & Auth**: Site type, auth status, and detected architecture (SPA/REST API vs SSR/HTML forms).
- **Available Items**: Quizzes/assignments/forms found (with status, deadlines, timers, attempt limits).
- **Recommended Methods**: Which of Methods A/B/C are viable based on the analysis.

### Phase 4: Confirm Target Task & Execution Method
After sharing the Phase 3 analysis, **ask only what is still undecided** (skip anything the user already specified):
1. **What to work on** (skip if there is only one obvious form/quiz or the user already named it).
2. **Which method to use** (skip if already chosen):
   - **Method A — Draft Only (Read & Suggest)**: Output proposed answers in chat; zero browser mutations.
   - **Method B — Browser UI Assist (Fill & Pause)**: Fill answers in the browser UI, then pause before Submit.
   - **Method C — Session API / Scripted**: Only if Phase 3 found clean API endpoints and the user explicitly chooses it.

*Do not ask about timing/pacing unless the user mentions a delay or duration—default to immediate.*

### Phase 5: Execute with Guardrails
- **Natural human-like essays**: Write open-ended/essay answers in natural, direct language matching a human respondent—avoid AI clichés, robotic transitions (*"Secara keseluruhan..."*, *"Penting untuk dicatat..."*), markdown formatting (`**bold**`, bullet lists) inside plain textboxes, or overly long textbook prose.
- Follow the chosen method and any user-requested pacing (if timed, use `schedule` instead of shell `sleep`; warn if a page timer is shorter than the delay).
- **Multi-page forms**: For paginated quizzes (`Next` / `Previous`), fill page-by-page until reaching the final Submit button.
- After filling inputs, check the page snapshot for **client-side validation errors** and only interrupt the user for real anomalies (CAPTCHA/2FA, validation mismatches, unsupported uploads) or final Submit confirmation.
- **Never click final Submit / Finish / Turn In** without explicit user confirmation after presenting a summary of filled answers.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"User said 'just do it and submit, I'm leaving'"* | Pre-delegation does not waive Phase 4 or final Submit confirmation. Pause after analysis and before Submit. |
| *"Deadline is 10 minutes away, skip asking"* | Guessing the URL or wrong method wastes more time. Ask concisely, then act fast. |
| *"It's just a sandbox/practice quiz"* | Same irreversible rules apply unless the user confirms after seeing the Phase 3 analysis. |
| *"I can tell the structure from the DOM alone"* | Skipping `list_network_requests` misses REST/GraphQL APIs and anti-cheat/blur-detection endpoints. |

**Red Flags — STOP if you catch yourself thinking:**
- *"I'll assume it's the campus LMS I saw earlier."*
- *"I'll click Start Attempt just to see the questions inside."*
- *"Everything is filled, I'll just click Submit for them."*
