import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(rel_path: str):
    p = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(p.stem, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


parse_protocol = _load("skills/iot-product-protocol/scripts/parse_protocol_seed.py")
parse_devices = _load("skills/iot-product-device/scripts/parse_installed_devices.py")


def test_parse_protocol_seed_populates_section_files_and_counts(tmp_path):
    seed = {
        "product": "smartrack",
        "sysOID": ".1.3.6.1.4.1.10000",
        "oidStructure": "10.14",
        "sections": {
            "power": {"sectionNumber": 1, "description": "Power metrics"},
            "env": {"sectionNumber": 2, "description": "Environment sensors"},
            "empty": {"sectionNumber": 9, "description": "Unused section"},
        },
        "parameters": {
            "power_params.json": {
                "1.1": {"CustomName": "VoltageA", "VarName": "v_a", "Topic": "pm/1", "Access": "RO", "Value": "220"},
                "1.2": {"CustomName": "CurrentA", "VarName": "i_a", "Topic": "pm/1", "Access": "RO", "Value": "5.2"},
            },
            "env_params.json": {
                "2.1": {"CustomName": "Temp1", "VarName": "t1", "Topic": "env/1", "Access": "RO", "Value": "24.5"},
            },
        },
    }
    seed_file = tmp_path / "snmp-config.seed.json"
    seed_file.write_text(json.dumps(seed), encoding="utf-8")

    md = parse_protocol.summarize(seed_file, as_markdown=True)
    assert "| 1 | power | `power_params.json` | 2 | Power metrics |" in md
    assert "| 2 | env | `env_params.json` | 1 | Environment sensors |" in md
    assert "| 9 | empty | - | 0 | Unused section |" in md


def test_extract_seed_devices_handles_single_quotes_nested_objects_and_numbers(tmp_path):
    js = """
    const DEVICES_DATA = [
      {
        name: 'Power Meter Main',
        partNumber: 'PM-2200',
        manufacturer: 'Schneider',
        protocol: 'Modbus RTU',
        address: 1,
        topic: 'nexabrick/pm/main',
        metadata: { rack: 'R1', phase: '3P' }
      },
      {
        name: "Temp Sensor Rack 2",
        partNumber: "TH-100",
        manufacturer: "GSPE",
        protocol: "MQTT",
        address: "192.168.1.50",
        topic: "nexabrick/env/r2"
      }
    ];
    """
    seed_js = tmp_path / "seed-devices.js"
    seed_js.write_text(js, encoding="utf-8")

    items = parse_devices.extract_seed_devices(seed_js)
    assert len(items) == 2
    assert items[0]["name"] == "Power Meter Main"
    assert items[0]["address"] == "1"
    assert items[0]["topic"] == "nexabrick/pm/main"
    assert items[1]["name"] == "Temp Sensor Rack 2"
    assert items[1]["address"] == "192.168.1.50"
