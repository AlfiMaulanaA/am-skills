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


def test_parse_protocol_seed_strips_oid_structure_prefix(tmp_path):
    seed = {
        "product": "smartrack-customer",
        "sysOID": ".1.3.6.1.4.1.10000",
        "oidStructure": "10.14",
        "sections": {
            "power": {"sectionNumber": 4, "description": "Power"},
            "cooling": {"sectionNumber": 7, "description": "Cooling"},
            "access": {"sectionNumber": 10, "description": "Access"},
        },
        "parameters": {
            "power.json": {
                "10.14.4.1.1": {"CustomName": "V1", "VarName": "v1", "Topic": "pm/1", "Access": "RO", "Value": "220"},
                "10.14.4.1.2": {"CustomName": "V2", "VarName": "v2", "Topic": "pm/1", "Access": "RO", "Value": "221"},
            },
            "cooling.json": {
                "10.14.7.1.1": {"CustomName": "T1", "VarName": "t1", "Topic": "cool/1", "Access": "RO", "Value": "23"},
            },
            "access.json": {
                "10.14.10.1.1": {"CustomName": "Door", "VarName": "door", "Topic": "acc/1", "Access": "RO", "Value": "0"},
            },
        },
    }
    seed_file = tmp_path / "snmp-config.seed.json"
    seed_file.write_text(json.dumps(seed), encoding="utf-8")

    md = parse_protocol.summarize(seed_file, as_markdown=True)
    assert "| 4 | power | `power.json` | 2 | Power |" in md
    assert "| 7 | cooling | `cooling.json` | 1 | Cooling |" in md
    assert "| 10 | access | `access.json` | 1 | Access |" in md


def test_extract_seed_devices_skips_nested_objects_with_name(tmp_path):
    js = """
    const DEVICES_DATA = [
      {
        name: 'Power Meter Main',
        partNumber: 'PM-2200',
        address: 1,
        meta: { name: 'Rack 1 Sub', zone: 'A' }
      }
    ];
    """
    seed_js = tmp_path / "seed-devices.js"
    seed_js.write_text(js, encoding="utf-8")

    items = parse_devices.extract_seed_devices(seed_js)
    assert len(items) == 1
    assert items[0]["name"] == "Power Meter Main"


def test_extract_seed_devices_ignores_keywords_in_strings_and_comments(tmp_path):
    js = """
    const DEVICES_DATA = [
      {
        name: 'Pump 1',
        topic: 'nexabrick/let-down/1',
        address: 3
      },
      {
        name: 'Rack PDU',
        // return value cached by const poller
        topic: 'nexabrick/return-air/7',
        address: 7
      }
    ];
    """
    seed_js = tmp_path / "seed-devices.js"
    seed_js.write_text(js, encoding="utf-8")

    items = parse_devices.extract_seed_devices(seed_js)
    assert [d["name"] for d in items] == ["Pump 1", "Rack PDU"]


def test_extract_seed_devices_supports_quoted_json_keys(tmp_path):
    js = """
    const DEVICES = [
      {
        "name": "Influent Flow Meter",
        "partNumber": "FM-900",
        "manufacturer": "GSPE",
        "protocol": "Modbus TCP",
        "address": "192.168.10.20",
        "topic": "ww/flow/influent"
      }
    ];
    """
    seed_js = tmp_path / "seed-devices.js"
    seed_js.write_text(js, encoding="utf-8")

    items = parse_devices.extract_seed_devices(seed_js)
    assert len(items) == 1
    assert items[0]["name"] == "Influent Flow Meter"
    assert items[0]["topic"] == "ww/flow/influent"

