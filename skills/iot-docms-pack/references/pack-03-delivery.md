# Pack 03 — `03_Delivery_Pack` Templates (`IG`, `CC`, `WD`, `FAT`, `SAT`, `UAT`, `HO`, `DEP`, `CFG`)

Save all files in `<out_dir>/03_Delivery_Pack/` using exact DocMS filenames (`<Product>_[Variant_]<Code>_<Name>_v<X.Y>_<YYYYMMDD>.{md,pdf}`).

## Shared Frontmatter Template

```yaml
---
docms_product: Smart_Rack
docms_variant: ""
docms_pack: 03_Delivery_Pack
docms_code: FAT # IG | CC | WD | FAT | SAT | UAT | HO | DEP | CFG
docms_name: Factory-Acceptance-Test
docms_version: v1.0
docms_date: 20261228
lang: id # or en
theme: light
accent: "#2563eb"
orientation: portrait # landscape for WD, CFG
layout: standard
toc: true
title: <Product Name> — <Document Title>
subtitle: Delivery, Commissioning & Acceptance Documentation
author: PT Graha Sumber Prima Elektronik (GSPE)
header: <Product Name> — 03 Delivery Pack
footer: PT Graha Sumber Prima Elektronik — DocMS
---
```

**No-Fabrication Rule:** Never fabricate field IP addresses, MAC addresses, measured test voltages, serial numbers, or client sign-off names. Always leave measurement/sign-off cells blank or marked `[TBD — Field/Site Verification]`.

---

## `IG` — Install Guide *(Required · Portrait · `layout: standard`)*
- **Evidence:** `Dockerfile`, `docker-compose*.yml`, `.env.example`, `middleware.manifest.py`, serial/I2C bus paths (`--extract CFG`).
- **Required Sections:** Prerequisites (HW/OS/Docker/Network ports), Physical & Bus Connection Checklist (`/dev/ttyUSB*`, I2C, Ethernet; physical mounting marked `[TBD — Mechanical Spec]` if absent), Environment Configuration (`.env` table with redacted secrets), Container/Service Deployment Steps, Post-Install Verification (`docker ps`, health endpoints, MQTT test).

## `CC` — Commissioning Checklist *(Required · Portrait · `layout: standard`)*
- **Evidence:** `--extract EL,RM,CFG`.
- **Required Sections:** Pre-Commissioning Inspection, Network & MQTT Broker Verification, Per-Device Poller Verification Table (auto-populated from `EL`: Device Name, Protocol, Address/Bus, Expected Topic, Status `[ ] Pass / [ ] Fail`), Northbound Protocol Verification (`snmpwalk` / `modpoll`), Sign-Off Block (Commissioning Engineer / Supervisor / Date).

## `WD` — Wiring Diagram *(Required · Landscape · `layout: standard`)*
- **Evidence:** User-supplied schematic/KiCad/PDF wiring files in `sources/` + serial/I2C/LAN bus table from `installed_devices*` and `docker-compose.middleware.yml`.
- **Required Sections:** Embedded Electrical/Panel Wiring Diagram (`../assets/...` or `[TBD — Requires Electrical/CAD Wiring Drawing]`), Communication Bus Topology Diagram (Mermaid `flowchart LR`), Terminal & Cable Schedule Table (RS485 A/B/GND, I2C SDA/SCL, Ethernet, Power — mark unverified terminal pin numbers `[TBD]`), Safety & Grounding Notes.

## `FAT` — Factory Acceptance Test *(Required · Portrait · `layout: standard`)*
- **Evidence:** `--extract EL,RM,FM`.
- **Required Sections:** Test Objectives & Reference Standards, Test Setup & Tools, Functional Test Matrix:
  - Power-On & Service Health Tests
  - Southbound Telemetry Tests (1 row per installed device from `EL`)
  - Northbound SNMP/Modbus Tests (sample OIDs per section from `RM`)
  - Alarm, Rule Chain & UI Dashboard Tests (from `FM`)
  - Columns: `Test ID | Item | Procedure | Expected Result | Actual Result | Pass/Fail | Remarks`
- Witness & Factory Sign-Off Block (GSPE QA / Engineering / Customer Witness).

## `SAT` — Site Acceptance Test *(Required · Portrait · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY` (pre-populated with product protocol/device scope, blank site measurements).
- **Required Sections:** Site Prerequisites & Network Readiness (`[TBD — Site IP/VLAN]`), Physical Installation Verification, Live Sensor Telemetry Accuracy Check, BMS Integration Verification (`SNMP`/`Modbus TCP` from customer BMS host), Power/Network Failover & Recovery Test, Final SAT Sign-Off Block.

## `UAT` — User Acceptance Test *(Required · Portrait · `layout: standard`)*
- **Evidence:** `product.manifest.ts` active modules & RBAC roles.
- **Required Sections:** UAT Scope & Roles, User Scenario Test Cases (Login, Dashboard Monitoring, Filtering/Search, Alarm Acknowledgement, Report Export, Admin Configuration — with `Scenario ID | Role | Steps | Expected | Pass/Fail`), Defect Log Table, User Sign-Off Block.

## `HO` — Handover Record *(Required · Portrait · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY` (BAST / Handover form).
- **Required Sections:** Project & Product Identification (`[TBD — PO/Project No.]`), Hardware & Software Asset Handover List, Documentation Pack Handover Checklist (listing Packs 01–04), Training & Credential Transfer Record, Formal Handover Sign-Off Block (Vendor & Client).

## `DEP` — Deployment Record *(Optional · Portrait · `layout: standard`)*
- **Evidence:** `package.json`, git commit SHA, `Dockerfile`/compose tags.
- **Required Sections:** Deployed Software Versions & Git Commit, Container/Service Inventory, Site Target Info (`[TBD — Hostname/IP/Deploy Date]`), Verification Evidence & Rollback Reference.

## `CFG` — Configuration Sheet *(Optional · Landscape · `layout: standard`)*
- **Evidence:** `--extract EL,RM,CFG`.
- **Required Sections:** Network & Port Allocation Table, Environment Variables (secrets redacted), Installed Device Address/Bus/Topic Mapping, MQTT Broker & Northbound SNMP/Modbus Settings (`[TBD — Site Production IP]` where placeholder).
