# Pack 04 — `04_Support_Pack` Templates (`MG`, `TS`, `KL`, `RN`, `SL`, `SP`)

Save all files in `<out_dir>/04_Support_Pack/` using exact DocMS filenames (`<Product>_[Variant_]<Code>_<Name>_v<X.Y>_<YYYYMMDD>.{md,pdf}`).

## Shared Frontmatter Template

```yaml
---
docms_product: Smart_Rack
docms_variant: ""
docms_pack: 04_Support_Pack
docms_code: MG # MG | TS | KL | RN | SL | SP
docms_name: Maintenance-Guide
docms_version: v1.0
docms_date: 20261228
lang: id # or en
theme: light
accent: "#2563eb"
orientation: portrait # landscape for SL, SP
layout: standard
toc: true
title: <Product Name> — <Document Title>
subtitle: Support, Maintenance & Release Documentation
author: PT Graha Sumber Prima Elektronik (GSPE)
header: <Product Name> — 04 Support Pack
footer: PT Graha Sumber Prima Elektronik — DocMS
---
```

**No-Fabrication Rule:** Ground all commands, service names, limits, and part numbers in actual repo configs. Mark unconfirmed field intervals, warranty terms, or supplier lead times as `[TBD — Support/Procurement Input]`.

---

## `MG` — Maintenance Guide *(Required · Portrait · `layout: standard`)*
- **Evidence:** `docker-compose*.yml`, backup scripts, middleware services, installed sensors/hardware.
- **Required Sections:** Maintenance Schedule Matrix (Daily / Weekly / Monthly / Quarterly / Annual), Database & Config Backup Verification, Log Rotation & Disk Health Checks, Hardware & Sensor Preventive Checks (cleaning, calibration, UPS/battery checks — mark vendor-specific hardware intervals `[TBD]`), Escalation & Support Contact.

## `TS` — Troubleshooting Guide *(Required · Portrait · `layout: standard`)*
- **Evidence:** Middleware pollers, MQTT config, SNMP/Modbus server settings, web app health endpoints.
- **Required Sections:** Diagnostic Toolkit (`docker logs`, `mosquitto_sub`, `snmpwalk`, `modpoll`, health endpoints), Structured Troubleshooting Runbook (`Symptom | Likely Cause | Diagnostic Command | Resolution`) covering:
  - Web UI blank / login failure / permission denied
  - Telemetry frozen / MQTT broker disconnected
  - Modbus RTU/TCP timeout or CRC error
  - SNMP / Modbus TCP northbound unreachable from BMS
  - Database / disk full / container restart loops
- Escalation Log Collection Checklist.

## `KL` — Known Limits *(Required · Portrait · `layout: standard`)*
- **Evidence:** `installed_devices*` polling intervals, `ALARM_V2` ring-buffer capacity, `snmp-config.seed.json` OID structure, `productExcludedRoutes`, container resource notes.
- **Required Sections:** System & Capacity Limits (polling intervals, max ring buffer, data retention), Protocol & Integration Caveats (SNMPv2c/v3, Modbus register scaling, MQTT QoS), UI/Browser & 3D Rendering Requirements, Known Workarounds (`[TBD — Field Observations]` if none recorded).

## `RN` — Release Notes *(Required · Portrait · `layout: standard`)*
- **Evidence:** `package.json`, `CHANGELOG.md`, `git log` / tags.
- **Required Sections:** Release Summary (Version, Date, Commit/Tag Range), Highlights & New Features, Bug Fixes & Security Hardening, Breaking Changes & Upgrade/Migration Steps, Known Issues.

## `SL` — Service Log *(Optional · Landscape · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY`.
- **Required Sections:** Asset/Site Header (`[TBD — Site Name / Serial No.]`), Service History Log Table (`Date | Ticket ID | Activity Type (PM/CM/Upgrade) | Issue Description | Root Cause | Action Taken | Parts Replaced | Engineer | Customer Sign-Off`).

## `SP` — Spare Part List *(Optional · Landscape · `layout: standard`)*
- **Evidence:** `--extract EL` + user BOM in `sources/`.
- **Required Sections:** Criticality Legend (Critical / Major / Consumable), Spare Parts Table (`No. | Item Name | Part Number | Manufacturer | Qty Installed | Recommended Spare Qty | Lead Time | Notes` — mark unconfirmed qty/lead time `[TBD — Procurement Input]`), Storage & Handling Notes.
