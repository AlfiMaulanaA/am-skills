# Pack 01 — `01_Sales_Pack` Templates (`BR`, `DS`, `CAT`, `PROP`, `QA`)

Save all files in `<out_dir>/01_Sales_Pack/` using exact DocMS filenames (`<Product>_[Variant_]<Code>_<Name>_v<X.Y>_<YYYYMMDD>.{md,pdf}`).

## Shared Frontmatter Template

```yaml
---
docms_product: Smart_Rack
docms_variant: "" # optional (or pass --variant-in-name for DocMS bulk import)
docms_pack: 01_Sales_Pack
docms_code: BR # BR | DS | CAT | PROP | QA
docms_name: Brochure
docms_version: v1.0
docms_date: 20261228
lang: id # or en
theme: light # or dark
accent: "#2563eb"
orientation: portrait
layout: brochure # brochure (BR/CAT) | datasheet (DS) | standard (PROP/QA)
toc: false
title: <Product Name> — <Document Title>
subtitle: <Concise Value Proposition>
author: PT Graha Sumber Prima Elektronik (GSPE)
header: <Product Name> — 01 Sales Pack
footer: PT Graha Sumber Prima Elektronik — DocMS
---
```

**No-Fabrication Rule:** Never invent physical dimensions, weight, IP ratings, power consumption, or commercial pricing. When hardware specs or product photos are not supplied, mark missing values explicitly as `[TBD — Requires Hardware/Commercial Input]`.

---

## `BR` — Brochure *(Required · Portrait · `layout: brochure`)*
- **Evidence:** Live web UI screenshot (`../assets/...`), 3D hardware render (live 3D viewer capture, user PNG/JPG, or `.glb` render), and active capabilities from `product.manifest.ts`.
- **Target Length:** 1–2 crisp pages.
- **Required Sections:**
  1. **Product Visual & Value Proposition** — Hero image (`![Product](../assets/...)`) + 3-line summary of the operational problem solved.
  2. **Key Highlights** — 4–6 concrete product capabilities grounded in active modules (e.g., 3D Digital Twin, real-time SNMP/Modbus telemetry, rule-chain automation, multi-level alarming).
  3. **Core Telemetry & Protocol Capabilities** — Compact summary of supported southbound pollers & northbound BMS protocols.
  4. **Deployment Scenarios & Contact** — Typical use cases + GSPE contact block.

## `DS` — Datasheet *(Required · Portrait · `layout: datasheet`)*
- **Evidence:** Run `python3 <skill-dir>/scripts/scan_product_sources.py --app-dir <app> --docms-product <P> --extract EL,RM,FM` + user BOM/hardware spec sheet if provided.
- **Required Sections:**
  1. **Overview & Product Visual** — Technical description + product/3D thumbnail.
  2. **Technical Specifications Table** — Architecture, OS/Runtime, Southbound Protocols, Northbound Protocols (`SNMP`, `Modbus TCP`, `MQTT`), Supported Devices count, Telemetry Interval.
  3. **Physical, Electrical & Environmental Specs** — Dimensions, Weight, Power Supply, Operating Temp/Humidity (use verified hardware data or `[TBD — Requires Hardware Spec Input]`).
  4. **Ordering & Variant Information** — SKU / Model / Variant summary table.

## `CAT` — Catalogue *(Optional · Portrait · `layout: brochure`)*
- **Evidence:** `--extract FM` across target app and sibling apps in `apps/`.
- **Required Sections:** Product family overview, variant comparison table (modules, pollers, target capacity), per-variant highlights, and ordering guide (`[TBD — Requires Commercial SKU/Pricing]`).

## `PROP` — Proposal / SOW *(Optional · Portrait · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY` unless client brief is provided.
- **Required Sections:** Executive Summary, Scope of Supply (hardware + software modules from manifest), Deliverables Checklist (referencing DocMS packs), Implementation Timeline (`[TBD — Project Schedule]`), Assumptions & Exclusions, Acceptance Criteria, Sign-Off Block.

## `QA` — Quotation Assumptions *(Optional · Portrait · `layout: standard`)*
- **Status:** `TEMPLATE_ONLY` unless commercial brief is provided.
- **Required Sections:** Technical Prerequisites (power, LAN, rack space, BMS network), Commercial & Scope Assumptions (`[TBD — Commercial Terms]`), Client Responsibilities vs Vendor Responsibilities (RACI table), Exclusions.
