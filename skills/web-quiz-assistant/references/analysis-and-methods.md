# Website Analysis Checklist & Execution Methods

Reference guide for Phase 3 (Read-Only Analysis) and Phase 4 (Method Selection) in `web-quiz-assistant`.

---

## 1. Authentication Pattern Matrix

| Auth Type | Detection Signal | Agent Action |
|---|---|---|
| **Session / Cookie** | Dashboard loads immediately without redirect | Proceed directly to Phase 3 analysis. |
| **Standard Username/Password** | HTML `<form>` with text/email + password inputs | Fill credentials from Phase 1 and click submit. |
| **SSO / OAuth (Google, Microsoft, SAML)** | Redirects to external IdP (`accounts.google.com`, `login.microsoftonline.com`, campus SSO) | If user provided credentials and no MFA/CAPTCHA is present, fill carefully; otherwise pause and ask user to complete SSO in the browser. |
| **2FA / OTP / CAPTCHA / PoW** | Turnstile, reCAPTCHA, hCaptcha, OTP input, or anti-bot gate | **STOP.** Ask the user to solve/complete it in the visible browser, then resume after confirmation. |
| **Bearer / Custom Header API** | `Authorization: Bearer ...` or custom header (e.g., `college-id`) seen in `list_network_requests` | Note the header structure during Phase 3 for Method C eligibility. |

---

## 2. Phase 3: Read-Only Reconnaissance Checklist

When inspecting the authenticated portal:
1. **DOM & Layout (`take_snapshot`)**:
   - Locate main navigation, course/module cards, or quiz/assignment lists.
   - Check if questions are on a single scrollable page or paginated (`Next` / `Previous`).
   - Identify input types: radio buttons, checkboxes, dropdowns, textareas, rich-text editors, or file upload widgets.
2. **Exam/Quiz Constraints**:
   - Check for countdown timers (`durasi`, `time remaining`), attempt limits, or "Start Attempt" buttons that trigger an irreversible timer.
   - **Rule**: Never click "Start Quiz / Attempt" during Phase 3 analysis unless the user explicitly asked to start it.
   - Note any proctoring / tab-blur / fullscreen detection warnings visible in the UI.
3. **Network Layer (`list_network_requests`, `get_network_request`)**:
   - Filter XHR/Fetch requests to see if the frontend calls structured JSON APIs (REST or GraphQL).
   - Check if answers are autosaved per question (`PATCH`/`POST`) or submitted all at once (`POST`/`PUT`).

---

## 3. Execution Methods Comparison (Phase 4)

### Method A: Draft Only (Read & Suggest)
- **Best for**: Strict proctored exams, single-attempt quizzes, or when the user wants full manual control.
- **Behavior**: Agent reads visible questions, reasons through the answers, and outputs a structured answer key in chat. Zero form mutations in the browser.

### Method B: Browser UI Assist (Fill & Pause)
- **Best for**: Standard web forms, Google Forms, Moodle/Canvas/Sevima quizzes, multi-page questionnaires.
- **Behavior**: Agent uses `click` and `fill` on form controls, verifies each selection via `take_snapshot`, and **stops before clicking Submit/Finish**. Agent presents a summary of filled answers for user approval.

### Method C: Session API / Scripted
- **Best for**: Portals with clean REST/GraphQL endpoints discovered in Phase 3 where UI interaction is slow or paginated.
- **Behavior**: Uses authenticated session context (or `evaluate_script` fetch within the same origin) to query questions or save drafts, still pausing for user confirmation before calling any finalization endpoint.

---

## 4. Optional Pacing Modes (Phase 4 & 5)

Keep pacing simple—default to **Immediate** unless the user specifies otherwise:
- **Immediate (Default)**: Fill all questions right away, check validation messages, and pause before Submit.
- **Per-Question Interval** (e.g., `2 min/question`): Fill one question (or page), wait the requested interval using `schedule`, then proceed to the next.
- **Minimum Total Duration** (e.g., `wait 30 min total`): Fill answers (or pace them), then hold before final Submit confirmation until the target duration has elapsed.
