# `web-quiz-assistant` (`/am-skills:web-quiz-assistant`)

A generic, browser-first, human-in-the-loop Agent Skill for inspecting any website or LMS portal, adapting safely to diverse authentication flows, analyzing DOM and network APIs in read-only mode, and assisting with quizzes, exams, or interactive forms under explicit user confirmation.

---

## Features

- **Preflight MCP Guardrail**: Verifies `chrome-devtools` MCP availability before starting and stops immediately with exact setup instructions if missing.
- **Safe Diverse Authentication**: Handles standard form login and pauses cleanly for human intervention on SSO, OAuth, 2FA/OTP, or CAPTCHA/anti-bot gates (never bypasses CAPTCHAs or access controls; keeps credentials in session memory only).
- **Read-Only Reconnaissance First**: Inspects both DOM (`take_snapshot`) and network requests (`list_network_requests`, `get_network_request`) to detect quizzes, deadlines, attempt limits, timers, anti-cheat/blur flags, and REST/GraphQL vs SSR HTML architecture before touching anything.
- **3 Flexible Execution Methods**:
  - **Method A — Draft Only**: Outputs proposed answers in chat with zero browser mutations.
  - **Method B — Browser UI Assist**: Fills answers page-by-page in the visible browser UI, checks client-side validation, and pauses before final Submit.
  - **Method C — Session API / Scripted**: Uses discovered endpoints only when viable and explicitly selected by the user.
- **Natural Essay Writing & Multi-Page Handling**: Writes open-ended responses in natural, direct human prose (no AI clichés or markdown inside plain textboxes), navigates paginated forms (`Next`/`Previous`), and **never clicks final Submit / Finish / Turn In without explicit user confirmation**.

---

## Workflow

1. **Collect Input**: Ask for Target URL and Account / Auth Method if not already provided.
2. **Open & Authenticate**: Open the page via `chrome-devtools` MCP, log in or pause for SSO/2FA/CAPTCHA.
3. **Analyze (Read-Only)**: Map DOM structure, available items/deadlines/timers, and network APIs without mutating state or starting timed attempts unprompted.
4. **Confirm Plan**: Present findings and ask **what** to work on and **which method** (A / B / C) to use.
5. **Execute with Guardrails**: Draft or fill answers, verify client-side validation, summarize results, and pause for explicit confirmation before final submission.

---

## Usage Examples

```text
/am-skills:web-quiz-assistant cek tugas dan kuis aktif di https://lms.example.ac.id lalu tampilkan ringkasannya dulu
```

```text
/am-skills:web-quiz-assistant bantu isi form evaluasi di https://portal.example.com dengan metode Browser UI Assist, jangan klik submit sebelum saya konfirmasi
```

---

## Prerequisites

- **Node.js (v18+)** and `npx`
- **Google Chrome** or **Chromium**
- **`chrome-devtools` MCP server** enabled in your AI client (`npx -y chrome-devtools-mcp@latest`)

---

## Skill Files

- [SKILL.md](./SKILL.md) — 5-phase gated workflow, preflight check, credential hygiene, and red-flag rules.
- [references/analysis-and-methods.md](./references/analysis-and-methods.md) — Auth pattern matrix, read-only reconnaissance checklist, and Method A/B/C comparison.
