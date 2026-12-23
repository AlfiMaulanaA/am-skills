# Documentation Templates (`dev-docs`)

Use the template matching the selected `doc_type` below. Omit empty sections only if genuinely N/A (e.g., a pure CLI with no HTTP API), and state why briefly rather than inventing details.

## Document Type Overview

| `doc_type` | Evidence Track | Primary Focus |
|---|---|---|
| `feature-<slug>` | Track A (Code + Browser) | Single feature flow, UI walkthrough, related APIs & schemas |
| `system-overview` | Track A (Code + Browser) | Full architecture, local setup, feature index, RBAC, APIs & DB |
| `user-manual` | Track A (Code + Browser) | Non-technical step-by-step UI guide & FAQ (omit internal API/DB) |
| `api-reference` | Track B (Code + Opt. Live API) | Auth, rate limits, endpoint catalog, request/response payloads, errors |
| `deployment-guide` | Track C (Code/Infra only) | Prerequisites, env vars, build/migrate/deploy, backup/restore, runbook |
| `database-schema` | Track C (Code/Schema only) | ERD Mermaid, enums, detailed column tables, indexes, migrations |
| `release-notes` | Track C (Git/Changelog only) | Version summary, new features, fixes, breaking changes, upgrade steps |

---

## 1. Single Feature Template (`<docs_dir>/<feature-slug>/<doc-type>_<app-name>_<YYYY-MM-DD>.md`)

Include YAML frontmatter at the top (`md_to_pdf.py` automatically generates the Cover Page and a dedicated 1-page Table of Contents / Daftar Isi from `##` and `###` headings):

```yaml
---
lang: en # or id
doc_type: feature-auth # e.g., system-overview, user-manual, feature-<slug>
app_name: docms # lowercase app/system slug
date: 2026-12-23
title: <Feature or System Name>
subtitle: Architecture, API Reference & Schema
author: Engineering Team
version: v1.0
header: <App Name> — Documentation
footer: Internal Engineering Documentation
theme: light # or dark (match the target app)
accent: "#2563eb" # match the target app's primary brand color (or emerald/violet/amber/rose/cyan/slate)
audience: Engineering & Operations
classification: Internal Engineering
summary: Concise 2-sentence overview of what this document covers.
toc: true
---
```

```markdown
# <Feature Name>

## 1. Overview
- **Purpose**: What problem this feature solves and who uses it.
- **Entry Points**: UI route(s), CLI command(s), or trigger events.
- **Dependencies / Env**: Required environment variables, services, or permissions.

## 2. User & System Flow
> Keep Mermaid diagrams compact (< 10–12 nodes) and prefer `flowchart LR` for multi-branch flows so they fit cleanly on A4 without clipping.

```mermaid
flowchart TD
  A[User opens feature] --> B{Authenticated?}
  B -- No --> C[Redirect to Login]
  B -- Yes --> D[Load data via API]
```

```mermaid
sequenceDiagram
  participant U as User/Browser
  participant F as Frontend
  participant B as Backend API
  participant D as Database
  U->>F: Trigger action
  F->>B: POST /api/...
  B->>D: Write/Query
  D-->>B: Result
  B-->>F: 200 OK
```

## 3. UI Walkthrough & Screenshots
1. **Step 1 — <Screen Name>**: Brief explanation of what the user sees and does.
   ![Step 1](./assets/01-step.png)
2. **Step 2 — <Result / Confirmation>**: Brief explanation.
   ![Step 2](./assets/02-result.png)

## 4. API Reference
> List each endpoint/method clearly (avoid merging unrelated routes into one row) and provide Request/Response examples for core endpoints.

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/...` | `POST` | Bearer / Cookie | Creates resource |

### `POST /api/...`
- **Request Body**:
  ```json
  { "field": "value" }
  ```
- **Response (`200 OK`)**:
  ```json
  { "status": "ok", "id": "123" }
  ```
- **Error Responses**: `400` (validation), `401` (unauthorized), `500` (server error).

## 5. Data & Schema
### Database / State Models
| Field | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `uuid` | `PK` | Primary identifier |

### Payload / Config Schema
```json
{
  "type": "object",
  "required": ["field"],
  "properties": {
    "field": { "type": "string" }
  }
}
```

## 6. Document Control & Revision History
| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| `v1.0` | `YYYY-MM-DD` | Engineering Team | Initial release |

- **Maintainer / Support**: `<team-email-or-channel>`
```

---

## 2. Full System Template (`<docs_dir>/system-overview/system-overview_<app-name>_<YYYY-MM-DD>.md`)

Include all sections from the Single Feature template, plus:
- **Architecture Overview**: High-level Mermaid diagram connecting Client/Frontend, Backend Services, Databases, Brokers/External APIs, or Hardware/IoT nodes.
- **Local Setup & Runbook**: Prerequisites, `.env` setup, install/migrate/run commands verified against repo files.
- **Feature Index**: Summary table of every major module/feature with links or walkthrough screenshots for each key screen.

---

## 3. User Manual Template (`<docs_dir>/<scope-slug>/user-manual_<app-name>_<YYYY-MM-DD>.md`)

Use when the user asks for a **User Manual** / end-user guide (omit internal API/DB schemas):

```markdown
---
title: <App / Feature Name> — User Manual
subtitle: Panduan Penggunaan Aplikasi
---

# <App / Feature Name> — User Manual

## 1. Pengenalan & Persiapan
- Fungsi utama fitur/aplikasi dan siapa penggunanya.
- Hal yang perlu disiapkan sebelum mulai (akun/akses, browser).

## 2. Panduan Langkah demi Langkah
### Langkah 1: Masuk (Login)
1. Buka halaman utama aplikasi.
2. Masukkan username/email dan kata sandi, lalu klik **Masuk**.
   ![Halaman Login](./assets/01-login.png)

### Langkah 2: <Nama Fitur / Tugas>
1. Klik menu **<Menu>** di sebelah kiri.
2. Isi kolom yang diminta lalu klik **Simpan**.
   ![Tampilan Fitur](./assets/02-feature.png)

## 3. Kendala Umum & Solusi (FAQ)
| Masalah | Penyebab | Solusi |
|---|---|---|
| Tidak bisa simpan data | Kolom wajib belum diisi | Periksa tanda merah pada form |
```

---

## 4. API Reference Template (`<docs_dir>/<app-name>/api-reference_<app-name>_<YYYY-MM-DD>.md`)

```markdown
# <App Name> — API Reference

## 1. Overview & Authentication
- **Base URL**: `https://...` / `http://localhost:<port>/api`
- **Auth Mechanism**: Cookie (`<session_cookie>`) / Bearer JWT / API Key
- **Rate Limiting & Headers**: Required headers, CORS, security headers.

## 2. Endpoint Summary
> List each endpoint and method clearly (do not merge unrelated routes into one row).

| Endpoint | Method | Auth / Role | Description |
|---|---|---|---|
| `/api/auth/login` | `POST` | Public | Authenticate user and issue session |

## 3. Endpoint Specifications
### `POST /api/<resource>`
- **Auth**: `EDITOR+`
- **Request Body**:
  ```json
  { "name": "example" }
  ```
- **Response (`200 OK` / `201 Created`)**:
  ```json
  { "id": "<ID>", "name": "example" }
  ```
- **Error Responses**: `400` (validation), `401` (unauthenticated), `403` (forbidden), `429` (rate limit).

## 4. Standard Error Format & Status Codes
| Status | Meaning | Example Payload |
|---|---|---|
| `400` | Validation / malformed input | `{ "error": "Invalid input" }` |
```

---

## 5. Deployment Guide Template (`<docs_dir>/<app-name>/deployment-guide_<app-name>_<YYYY-MM-DD>.md`)

```markdown
# <App Name> — Deployment & Operations Guide

## 1. Infrastructure & Prerequisites
- Runtime versions (Node.js / Python / Docker), database, reverse proxy, storage paths.

## 2. Environment Variables
| Variable | Required | Default / Example | Purpose |
|---|---|---|---|
| `DATABASE_URL` | Yes | `postgresql://...` | Primary database connection |

## 3. Build, Migrate & Run
### Local / Bare-Metal
1. Install dependencies, run migrations, build, and start service.

### Docker / Container
1. `docker compose up -d --build` and volume mount notes.

## 4. Health Checks, Backup & Restore
- Health/readiness endpoints (`/api/health`), scheduled backup mechanism, and restore procedure.

## 5. Troubleshooting Runbook
| Symptom | Likely Cause | Resolution |
|---|---|---|
| `503 Service Unavailable` | Maintenance lock active | Wait for restore or clear lock |
```

---

## 6. Database Schema Template (`<docs_dir>/<app-name>/database-schema_<app-name>_<YYYY-MM-DD>.md`)

```markdown
# <App Name> — Database Schema

## 1. Entity Relationship Diagram (ERD)
```mermaid
erDiagram
  USER ||--o{ SESSION : has
  USER {
    string id PK
    string email UK
  }
```

## 2. Enums
| Enum | Values | Usage |
|---|---|---|
| `Role` | `ADMIN`, `EDITOR`, `VIEWER` | User access level |

## 3. Tables & Models
### `<ModelName>`
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `String` | `PK, cuid()` | Primary identifier |

## 4. Indexes, Full-Text Search & Migrations
- Composite indexes, unique constraints, FTS triggers (`tsvector`/GIN), and migration commands.
```

---

## 7. Release Notes Template (`<docs_dir>/<app-name>/release-notes_<app-name>_<YYYY-MM-DD>.md`)

```markdown
# <App Name> — Release Notes

## 1. Release Summary
- **Version**: `vX.Y.Z`
- **Release Date**: `YYYY-MM-DD`
- **Commit / Tag Range**: `<prev-tag>..<new-tag>`

## 2. Highlights & New Features
- Bullet list of user-facing or developer-facing additions grounded in commits/PRs.

## 3. Bug Fixes & Security Improvements
- Resolved defects and security/hardening updates.

## 4. Breaking Changes & Upgrade Steps
- Required `.env` changes, database migrations (`npx prisma migrate deploy`), or manual steps.
```
