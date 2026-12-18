# `iot-product-manual` (`/am-skills:iot-product-manual`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** User Manual (`GSPE-<PRODUCT>-UM-001`) generator for NexaBrick / GSPE IoT product apps.

---

## Features

- **Mandatory Kickoff Discussion (Per Product)**: Confirms target `apps/<product>/`, whether to run database/menu/device seeds (plus preset/3D-scene variant), whether to run product middleware + `dummy_publisher`, UI theme (**Light Mode** / **Dark Mode**), and document language (**`id`**, **`en`**, or **`dual`**) before mutating any state.
- **Product-Focused Deep Analysis**: Inspects only the target `apps/<product>/`—reading `product.manifest.ts`, `scripts/presets/`, `templates/dashboard-templates/*.json`, `packages/module-*/MODULE.md`, `middleware.manifest.py`, `protocol.json`, `snmp-config.seed.json`, and all `seed*.js` scripts.
- **Live Simulation & Product-Specific Auth**: Can start `apps/<product>/middleware.manifest.py` and `dummy_publisher.py` (auto-building `dummy_publisher.py` from `DUMMY_SIMULATION_GUIDE.md` + device configs if missing) and always logs in using the product's own account (`<product>@gmail.com`, never generic `admin@gmail.com`).
- **Anti-Blank & Anti-Error Screenshot Gate**: Captures `1440 × 900` UI screenshots via `chrome-devtools` MCP only after `"Loading..."`/skeletons/charts finish rendering, skips restricted `404`/`Access Denied` routes, visually checks every PNG via `read_file`, and shuts down started daemons cleanly.
- **Official GSPE `UM-001` A4 Portrait PDF (`scripts/gspe_um_pdf.py`)**: Navy `#1b365c` theme, Times New Roman / Liberation Serif, GSPE cover & 3-column logo header (`Halaman : X dari Y`), Lembar Kendali & Pengesahan, numbered **bold-action** steps, `Gambar X.Y` / `Figure X.Y` captions, and Revision Mode for targeted updates.

---

## Workflow

1. **Kickoff & Deep Analysis**: Ask Kickoff Questions, inspect `apps/<product>/` manifests, modules, seeds, `dummy_publisher`, and `<product>@gmail.com` credentials.
2. **Prepare, Run & Capture**: Run approved seed, start middleware & `dummy_publisher` daemons, open web app, set theme, log in as `<product>@gmail.com`, capture & verify every active page/tab screenshot, then stop daemons.
3. **Author `UM-001` Markdown**: Follow [references/um-structure.md](./references/um-structure.md) (Lembar Kendali, RBAC, UI chapters, hardware/LED, troubleshooting).
4. **Export GSPE PDF**: Run `scripts/gspe_um_pdf.py` and verify `.md` + `.pdf` outputs.

---

## Usage Examples

```text
/am-skills:iot-product-manual buatkan user manual GSPE UM-001 untuk apps/smartrack (bahasa Indonesia, Light Mode)
```

```text
/am-skills:iot-product-manual create dual-language (id + en) User Manual for apps/powermeter using dark mode and dummy_publisher
```

```text
/am-skills:iot-product-manual revisi BAB 4 di docs/smartrack-user-manual/GSPE-SMARTRACK-UM-001_User_Manual_SmartRack.md
```

---

## Output Structure

```text
docs/<product>-user-manual/
  GSPE-<PRODUCT>-UM-001_User_Manual_<Product>.md     # or _ID.md + _EN.md for dual
  GSPE-<PRODUCT>-UM-001_User_Manual_<Product>.pdf    # or _ID.pdf + _EN.pdf
  assets/
    01-login.png
    02-dashboard-overview.png
```

---

## Prerequisites

- **Python 3** (stdlib only)
- **Google Chrome** or **Chromium**
- **`chrome-devtools` MCP** (for opening the web app and capturing verified per-page screenshots)

---

## Standalone Scripts

```bash
python3 skills/iot-product-manual/scripts/gspe_um_pdf.py \
  path/to/GSPE-POWERMETER-UM-001_User_Manual_PowerMeter.md \
  --lang id \
  --product "NexaBrick PowerMeter" \
  --doc-no "GSPE-POWERMETER-UM-001" \
  --revision "Rev. 00"
```

Supported flags: `--lang {id,en}`, `--product`, `--title`, `--subtitle`, `--doc-no`, `--revision`, `--date`, `--author`, `--company`, `--logo`.

---

## Skill Files

- [SKILL.md](./SKILL.md) — 4-phase workflow, Revision Mode gate, and product auth/screenshot rules.
- [references/um-structure.md](./references/um-structure.md) — Official `UM-001` frontmatter, Lembar Kendali, and chapter blueprint.
- [scripts/gspe_um_pdf.py](./scripts/gspe_um_pdf.py) — A4 Portrait GSPE `UM-001` Markdown-to-PDF generator.
- [assets/gspe-logo.jpg](./assets/gspe-logo.jpg) — Official PT GSPE logo for cover and running headers.
