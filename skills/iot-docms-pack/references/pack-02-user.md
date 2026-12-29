# Pack 02 — `02_User_Pack` Templates (`UM`, `AM`, `ADD`)

Save all files in `<out_dir>/02_User_Pack/` using exact DocMS filenames (`<Product>_[Variant_]<Code>_<Name>_v<X.Y>_<YYYYMMDD>.{md,pdf}`).

## Shared Frontmatter Template

```yaml
---
docms_product: Smart_Rack
docms_variant: ""
docms_pack: 02_User_Pack
docms_code: UM # UM | AM | ADD
docms_name: User-Manual
docms_version: v1.0
docms_date: 20261228
lang: id # or en
theme: light # or dark
accent: "#2563eb"
orientation: portrait
layout: standard
toc: true
title: <Product Name> — <User Manual / Admin Manual>
subtitle: <Panduan Operasional / Konfigurasi Administrator>
author: PT Graha Sumber Prima Elektronik (GSPE)
header: <Product Name> — 02 User Pack
footer: PT Graha Sumber Prima Elektronik — DocMS
---
```

**No-Fabrication Rule:** Every screen walkthrough MUST be grounded in live browser observation (`chrome-devtools` MCP logged in with `<product>@gmail.com`, never generic `admin@gmail.com` unless testing Admin-only `AM` views) and `packages/module-*/MODULE.md`. Mark unverified site credentials/URLs as `[TBD — Site Configuration]`.

---

## `UM` — User Manual *(Required · Portrait · `layout: standard`)*
- **Evidence:** Live web UI captures (`../assets/01-login.png`, `02-dashboard.png`, ...), `product.manifest.ts`, `scripts/presets/`, and `MODULE.md` docs.
- **Required Sections:**
  1. **Overview & Access Prerequisites** — Product purpose, supported browser, login URL (`[TBD — Site URL]`), and role overview (Viewer/Operator).
  2. **Authentication & Navigation** — Login screen (`../assets/01-login.png`), theme toggle, sidebar layout.
  3. **Dashboard & Live Monitoring** — Step-by-step walkthrough of every active tab/dashboard (3D view, Power, Cooling, Environment, Analytics) with numbered **bold-action** steps and verified screenshots.
  4. **Alarms, Notifications & Reports** — Viewing active alarms, acknowledging alerts, exporting historical reports.
  5. **Basic Operator FAQ** — Common non-technical user questions.
  6. **Document Control & Revision History**.

## `AM` — Admin Manual *(Required · Portrait · `layout: standard`)*
- **Evidence:** Admin UI routes, `middleware.manifest.py`, `snmp-config.seed.json`, `deploy/mqtt_config.json`, backup/restore scripts, RBAC rules.
- **Required Sections:**
  1. **Administrator Scope & RBAC Matrix** — Role definitions, user provisioning, password & session policies.
  2. **Device & Poller Configuration** — Adding/editing Modbus, SNMP, Modular, and MQTT devices in the UI.
  3. **Northbound Protocol Configuration** — Configuring SNMP Agent (`sysOID`, community/v3, traps), Modbus TCP Server, and MQTT broker settings.
  4. **Rule Chains, Thresholds & Alarm Policies** — Creating automation rules, escalation thresholds, and notification channels.
  5. **Backup, Restore & Audit Logs** — Routine backup verification, restore workflow, and reading audit logs.
  6. **Document Control & Revision History**.

## `ADD` — Addendum *(Optional · Portrait · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY` unless delta/override notes exist in `sources/`.
- **Required Sections:** Reference Base Manual (`UM` / `AM` version), Summary of Site/Variant Deviations (`[TBD — Site Delta]`), Updated Screens/Procedures, Effective Date & Approval.
