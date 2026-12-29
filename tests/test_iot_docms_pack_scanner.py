import importlib.util
import json
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parent.parent / "skills" / "iot-docms-pack" / "scripts" / "scan_product_sources.py"


def _load():
    spec = importlib.util.spec_from_file_location("scan_product_sources", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_sample_app(tmp_path: Path) -> Path:
    apps_dir = tmp_path / "apps"
    app = apps_dir / "smartrack-customer"
    (app / "scripts").mkdir(parents=True)
    (app / "deploy").mkdir(parents=True)
    (app / "package.json").write_text('{"name": "@nexabrick/app-smartrack-customer", "version": "1.2.0"}', encoding="utf-8")
    (app / "Dockerfile").write_text("FROM node:20-alpine\n", encoding="utf-8")
    (app / ".env.example").write_text("MQTT_HOST=localhost\nPORT=3000\n", encoding="utf-8")
    (app / "middleware.manifest.py").write_text('MW_PRODUCT_KEY = "smartrack-customer"\nENABLED = ["MODBUS", "SNMP"]\n', encoding="utf-8")
    (app / "product.manifest.ts").write_text(
        'export const productModules = ["dashboard", "alarms", "reports"];\n'
        'export const productDeviceInternalPollers = ["modbus", "modular"];\n'
        'export const productExcludedRoutes = ["/billing"];\n',
        encoding="utf-8",
    )
    (app / "installed_devices_modbus.json").write_text(json.dumps([
        {"profile": {"name": "PM-1", "part_number": "PM2200", "manufacturer": "Schneider", "topic": "sr/pm/1", "interval_publish": 5},
         "protocol_setting": {"protocol": "Modbus RTU", "address": 1, "device_bus": "/dev/ttyUSB0"}},
    ]), encoding="utf-8")
    (app / "scripts" / "seed-devices.js").write_text(
        'const DEVICES = [\n'
        '  { "name": "Pump 1", "topic": "sr/let-down/1", "address": 3, "meta": { "name": "Sub" } }\n'
        '];\n',
        encoding="utf-8",
    )
    (app / "snmp-config.seed.json").write_text(json.dumps({
        "product": "smartrack-customer",
        "sysOID": ".1.3.6.1.4.1.10000",
        "oidStructure": "10.14",
        "sections": {
            "power": {"sectionNumber": 4, "description": "Power"},
            "access": {"sectionNumber": 10, "description": "Access"},
        },
        "parameters": {
            "power.json": {"10.14.4.1.1": {"CustomName": "V1", "VarName": "v1", "Topic": "sr/pm/1", "Access": "RO", "Value": "220"}},
            "access.json": {"10.14.10.1.1": {"CustomName": "Door", "VarName": "d1", "Topic": "sr/door/1", "Access": "RO", "Value": "0"}},
        },
    }), encoding="utf-8")

    # Sibling app for FM comparison
    sib = apps_dir / "smartrack-modular"
    sib.mkdir(parents=True)
    (sib / "product.manifest.ts").write_text('export const productModules = ["dashboard", "rack3d"];\n', encoding="utf-8")
    return app


def test_taxonomy_has_exact_34_codes_24_required():
    mod = _load()
    assert len(mod.DOCMS_TAXONOMY) == 34
    assert sum(1 for c in mod.DOCMS_TAXONOMY if c["required"]) == 24
    assert sum(1 for c in mod.DOCMS_TAXONOMY if not c["required"]) == 10


def test_scan_sources_classifies_four_states_and_cad_warning(tmp_path):
    mod = _load()
    app = _make_sample_app(tmp_path)
    extra = tmp_path / "extra"
    extra.mkdir()
    (extra / "enclosure.step").write_text("ISO-10303-21;", encoding="utf-8")

    report = mod.scan_sources(app, docms_product="Smart_Rack", variant="Customer", extra_sources_dir=extra)
    by_code = {item["code"]: item for item in report["codes"]}

    assert by_code["RM"]["status"] == "READY_AUTO"
    assert by_code["EL"]["status"] == "READY_AUTO"
    assert by_code["FM"]["status"] == "READY_AUTO"
    assert by_code["DS"]["status"] == "PARTIAL"
    assert by_code["WD"]["status"] == "PARTIAL"
    assert by_code["PO"]["status"] == "NEEDS_USER_SOURCE"
    assert by_code["FW"]["status"] == "NEEDS_USER_SOURCE"
    assert by_code["HO"]["status"] == "TEMPLATE_ONLY"
    assert by_code["SAT"]["status"] == "TEMPLATE_ONLY"
    assert by_code["ADD"]["status"] == "TEMPLATE_ONLY"
    assert by_code["TEST"]["status"] == "TEMPLATE_ONLY"
    assert by_code["SP"]["status"] == "PARTIAL"

    md = mod.render_readiness_markdown(report)
    assert "enclosure.step" in md
    assert "PNG" in md or "GLB" in md
    assert "import-scanner" in md or "bulk" in md.lower()


def test_extract_data_real_oids_quoted_js_and_feature_matrix(tmp_path):
    mod = _load()
    app = _make_sample_app(tmp_path)
    out = mod.extract_data(app, ["EL", "RM", "FM", "CFG", "API"])
    assert "| 4 | power | `power.json` | 1 | Power |" in out
    assert "| 10 | access | `access.json` | 1 | Access |" in out
    assert "PM-1" in out
    assert "Pump 1" in out
    assert "Sub" not in out
    assert "smartrack-customer" in out and "smartrack-modular" in out


def test_scan_minimal_app_without_seeds_does_not_crash(tmp_path):
    mod = _load()
    minimal = tmp_path / "empty-app"
    minimal.mkdir()
    report = mod.scan_sources(minimal, docms_product="Containment")
    by_code = {item["code"]: item for item in report["codes"]}
    assert by_code["RM"]["status"] == "NEEDS_USER_SOURCE"
    assert by_code["EL"]["status"] == "NEEDS_USER_SOURCE"
    assert by_code["SP"]["status"] == "NEEDS_USER_SOURCE"


def test_collect_devices_deduplicates_deploy_mirrors_and_matches_el_rows(tmp_path):
    mod = _load()
    app = _make_sample_app(tmp_path)
    deploy_inst = app / "deploy" / "installed_devices"
    deploy_inst.mkdir(parents=True)
    # Mirror of root PM-1 plus 1 genuinely unique deploy device
    (deploy_inst / "modbus_snmp.json").write_text(json.dumps([
        {"profile": {"name": "dummy PM-1", "part_number": "PM2200", "manufacturer": "Schneider", "topic": "sr/pm/1", "interval_publish": 5},
         "protocol_setting": {"protocol": "Modbus RTU", "address": 1, "device_bus": "/dev/ttyUSB0"}},
        {"profile": {"name": "UPS-SNMP-1", "part_number": "UPS5000", "manufacturer": "Huawei", "topic": "sr/ups/1", "interval_publish": 10},
         "protocol_setting": {"protocol": "SNMP", "ip_address": "192.168.1.90", "port": 161}},
    ]), encoding="utf-8")

    devs = mod.collect_installed_devices(app)
    # 1 root (PM-1) + 1 seed (Pump 1) + 1 unique deploy (UPS-SNMP-1) = 3 (NOT 4!)
    assert devs["total"] == 3
    el_md = mod.extract_data(app, ["EL"])
    assert "Total devices: **3**" in el_md
    assert "UPS-SNMP-1" in el_md


def test_scanner_ignores_config_files_finds_nested_snmp_and_pcb_zip(tmp_path):
    mod = _load()
    app = tmp_path / "container-20ft"
    (app / "protocol_out" / "dummy").mkdir(parents=True)
    (app / "vitest.config.ts").write_text("export default {};\n", encoding="utf-8")
    (app / "pcb_gerber_rev2.zip").write_bytes(b"PK\x03\x04")
    (app / "protocol_out" / "dummy" / "snmp-config.seed.json").write_text(json.dumps({
        "product": "container-20ft",
        "sysOID": ".1.3.6.1.4.1.10000",
        "oidStructure": "10.16",
        "sections": {"Power": {"sectionNumber": 1, "description": "Power"}},
        "parameters": {"Power.json": {"10.16.1.1.1": {"CustomName": "V", "VarName": "v", "Topic": "c/pm", "Access": "RO", "Value": "220"}}},
    }), encoding="utf-8")

    report = mod.scan_sources(app, docms_product="Container", variant="20ft")
    by_code = {c["code"]: c for c in report["codes"]}
    assert by_code["TEST"]["status"] == "TEMPLATE_ONLY"
    assert by_code["RM"]["status"] == "READY_AUTO"
    assert report["summary"]["snmp_oid_count"] == 1
    assert by_code["PCB"]["status"] == "READY_AUTO"
    assert "| 1 | Power | `Power.json` | 1 | Power |" in mod.extract_data(app, ["RM"])


def test_extract_rm_full_cfg_and_hardware_template_generation(tmp_path):
    mod = _load()
    app = _make_sample_app(tmp_path)
    out_dir = tmp_path / "docms-out"
    extra = out_dir / "sources"
    extra.mkdir(parents=True)
    (extra / "cabinet.step").write_text("ISO-10303-21;", encoding="utf-8")

    # 1. RM-FULL emits individual OID rows
    rm_full = mod.extract_data(app, ["RM-FULL"])
    assert "`.1.3.6.1.4.1.10000.10.14.4.1.1.0`" in rm_full
    assert "`Voltage`" in rm_full or "`V1`" in rm_full

    # 2. Standalone CFG includes device IP/bus & SNMP sysOID summary
    cfg_only = mod.extract_data(app, ["CFG"])
    assert "10.9.1.112" in cfg_only or "MQTT_HOST" in cfg_only
    assert ".1.3.6.1.4.1.10000" in cfg_only

    # 3. DS row includes raw CAD warning when .step exists
    report = mod.scan_sources(app, docms_product="Smart_Rack", variant="Customer", extra_sources_dir=extra)
    ds_item = next(c for c in report["codes"] if c["code"] == "DS")
    assert any("CAD" in m or "PNG" in m or "GLB" in m for m in ds_item["missing"])

    # 4. Hardware input template generated cleanly
    tpl = mod.render_hardware_input_template(report)
    assert "Smart_Rack" in tpl
    assert "Dimensions" in tpl or "Dimensi" in tpl
    assert "Power" in tpl
