# Documentation Templates (`dev-docs`)

Use the appropriate structure below based on scope (**Single Feature** or **Full System**). Omit empty sections only if genuinely N/A (e.g., a pure CLI with no HTTP API), and state why briefly rather than inventing details.

---

## 1. Single Feature Template (`<docs_dir>/<feature-slug>/<feature-slug>.md`)

```markdown
# <Feature Name>

## 1. Overview
- **Purpose**: What problem this feature solves and who uses it.
- **Entry Points**: UI route(s), CLI command(s), or trigger events.
- **Dependencies / Env**: Required environment variables, services, or permissions.

## 2. User & System Flow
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
```

---

## 2. Full System Template (`<docs_dir>/system-overview/system-overview.md`)

Include all sections from the Single Feature template, plus:
- **Architecture Overview**: High-level Mermaid diagram connecting Client/Frontend, Backend Services, Databases, Brokers/External APIs, or Hardware/IoT nodes.
- **Local Setup & Runbook**: Prerequisites, `.env` setup, install/migrate/run commands verified against repo files.
- **Feature Index**: Summary table of every major module/feature with links or walkthrough screenshots for each key screen.

---

## 3. User Manual Template (`<docs_dir>/<scope-slug>/<scope-slug>.md`)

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
