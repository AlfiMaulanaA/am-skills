# Pack 05 — `05_Engineering_Source` Templates (`FM`, `EL`, `PO`, `RM`, `QC`, `WI`, `FW`, `API`, `ARCH`, `PCB`, `TEST`)

Save all files in `<out_dir>/05_Engineering_Source/` using exact DocMS filenames (`<Product>_[Variant_]<Code>_<Name>_v<X.Y>_<YYYYMMDD>.{md,pdf}`).

> **DocMS Governance Note:** In DocMS, uploads and updates to `05_Engineering_Source` require Admin `ChangeRequest` approval.

## Shared Frontmatter Template

```yaml
---
docms_product: Smart_Rack
docms_variant: ""
docms_pack: 05_Engineering_Source
docms_code: RM # FM | EL | PO | RM | QC | WI | FW | API | ARCH | PCB | TEST
docms_name: Register-Map
docms_version: v1.0
docms_date: 20261228
lang: id # or en
theme: light
accent: "#2563eb"
orientation: landscape # landscape for FM, EL, PO, RM; portrait for QC, WI, FW, API, ARCH, TEST
layout: standard
toc: true
title: <Product Name> — <Document Title>
subtitle: Engineering Source Specification
author: PT Graha Sumber Prima Elektronik (GSPE)
header: <Product Name> — 05 Engineering Source
footer: PT Graha Sumber Prima Elektronik — DocMS
---
```

**No-Fabrication Rule:** Always run `<skill-dir>/scripts/scan_product_sources.py --extract EL,RM,FM,CFG,API` rather than counting devices or OIDs manually. Mark missing hardware pinouts, mechanical tolerances, or unexecuted test data explicitly as `[TBD — Requires Engineering Source]`.

---

## `FM` — Feature Matrix *(Required · Landscape · `layout: standard`)*
- **Evidence:** `--extract FM` (`product.manifest.ts` across target app and sibling apps).
- **Required Sections:** Variant Scope Summary, Module Comparison Matrix (`productModules`), Internal Pollers & Northbound Protocols Comparison (`productDeviceInternalPollers`, `middleware.manifest.py`), Excluded Routes & Licensing Notes.

## `EL` — Equipment List *(Required · Landscape · `layout: standard`)*
- **Evidence:** `--extract EL` + user BOM in `sources/`.
- **Required Sections:** Quantitative Device Summary Callout, Master Installed Devices Table (Modbus / SNMP / Modular), Seeded External/MQTT Devices Table, Non-Sensor Hardware / Enclosure BOM (`[TBD — Mechanical BOM]` if not supplied), Root vs Deploy Discrepancy Callout (if any).

## `PO` — Pinout Spec *(Required · Landscape · `layout: standard`)*
- **Evidence:** KiCad schematic (`.kicad_sch`), hardware pinout PDF/CSV in `sources/`, or firmware GPIO headers (`--firmware-dir`).
- **Required Sections:** Controller / Interface Board Overview, Connector & Pin Assignment Tables (`Connector | Pin | Signal Name | Direction | Voltage Level | Function | Connected Device` — `[TBD — Requires KiCad/Hardware Schematic]` if missing), I2C / RS485 / Relay / Dry-Contact Electrical Ratings.

## `RM` — Register Map *(Required · Landscape · `layout: standard`)*
- **Evidence:** `--extract RM` (`snmp-config.seed.json` with `oidStructure`-aware counts) + `PROTOCOL_OUT_SERVER` Modbus TCP implementation.
- **Required Sections:** Multi-Protocol Northbound Architecture, SNMP Agent Configuration (`sysOID`, `oidStructure`), Per-Section Summary Table, Complete OID Parameter Tables & Trap/Alarm Map, Modbus TCP Register Map & Data Codecs (`ALARM_V2`), BMS CLI Verification Commands (`snmpwalk`, `modpoll`, `pyModbusTCP`).

## `QC` — Quality Control *(Required · Portrait · `layout: standard`)*
- **Evidence:** User QC SOP in `sources/` + software/poller/protocol verification baseline.
- **Required Sections:** Pre-FAT QC Scope, Hardware Visual & Electrical Inspection Criteria (`[TBD — Production QC Tolerances]` if absent), Software Image & Config Verification, Poller/MQTT/SNMP Automated Sanity Checks, QC Pass/Reject Sign-Off Table.

## `WI` — Work Instruction *(Required · Portrait · `layout: standard`)*
- **Evidence:** User assembly SOP in `sources/` + Dockerfile/provisioning/flashing scripts.
- **Required Sections:** Tools, ESD Safety & Prerequisites, Hardware Assembly & Wiring Steps (`[TBD — Production Assembly SOP]` if absent), OS/Firmware Flashing & Provisioning Steps, Software Deployment & Initial Calibration, Final Verification Checklist.

## `FW` — Firmware Notes *(Required · Portrait · `layout: standard`)*
- **Evidence:** `--firmware-dir` (`CHANGELOG.md`, `README.md`, board folders, `tools/`) and/or `--node-dir`.
- **Required Sections:** Firmware Version & Supported Hardware Revisions, Release Changelog, Build & Flashing Procedure (CLI/tools/serial settings), Partition/Memory & Boot Notes, Rollback & Recovery Procedure.

## `API` — API / MQTT Spec *(Required · Portrait · `layout: standard`)*
- **Evidence:** `--extract API`, app route handlers (`app/api/**`), `dummy_data*.json`, `scripts/seed-logging-configs.js`.
- **Required Sections:** Architecture & Auth Overview, HTTP REST Endpoints Table (1 endpoint per row + redacted Request/Response JSON examples), MQTT Broker & Topic Hierarchy, Per-Topic Telemetry JSON Payload Schemas, Error Codes & Rate Limits.

## `ARCH` — System Architecture *(Required · Portrait · `layout: standard`)*
- **Evidence:** App structure, `middleware.manifest.py`, `docker-compose*.yml`, `product.manifest.ts`, `snmp-config.seed.json`.
- **Required Sections:** High-Level End-to-End Architecture Diagram (compact Mermaid `flowchart LR` < 12 nodes: Hardware → Pollers → MQTT → Backend/DB → Web UI & Northbound BMS), Component Responsibilities Table, Network & Security Boundaries, Data Flow & Failure Modes.

## `PCB` — PCB Files *(Optional · Artifact `.zip`, No PDF)*
- **Evidence:** KiCad/Altium/Gerber files in `sources/`.
- **Action:** Do NOT render a PDF. If CAD/Gerber files are provided, package them into `<Product>_[Variant_]PCB_PCB-Files_v<X.Y>_<YYYYMMDD>.zip` inside `05_Engineering_Source/` and verify with `docms_pdf.py --validate-dir`. Otherwise leave logged as `NEEDS_USER_SOURCE` in `SOURCE_READINESS.md`.

## `TEST` — Engineering Test Report *(Optional · Portrait · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY` unless test logs exist in app or `sources/`.
- **Required Sections:** Test Environment & Build Under Test, Test Suite Summary (Unit / Integration / Burn-in / Protocol Stress), Detailed Results & Logs (`[TBD — Test Execution Results]`), Defects & Sign-Off.
