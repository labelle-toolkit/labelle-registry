#!/usr/bin/env python3
"""Check that providers.json (schema 2) and providers.v3.json (schema 3) agree.

The registry publishes the same releases twice: providers.json for labelle CLI
2.x, which refuses any schema but 1 and 2, and providers.v3.json for newer
CLIs. This fails unless both list the same defaults and the same release
records in the same order, the v3 file differing only by the
`command_contract` every one of its records must carry.

It does not check that a `command_contract` matches the release's
`plugin.labelle`; `labelle providers resolve --accept` does that.

Usage: python3 scripts/check_registry.py [registry directory]
"""
import json
import sys
from pathlib import Path


def no_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise ValueError(f"duplicate keys: {sorted(dup)}")
    return dict(pairs)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    v2 = load(root / "providers.json")
    v3 = load(root / "providers.v3.json")
    errors = []
    if v2.get("schema_version") != 2:
        errors.append(f"providers.json: schema_version is {v2.get('schema_version')!r}, expected 2 (CLI 2.x reads it)")
    if v3.get("schema_version") != 3:
        errors.append(f"providers.v3.json: schema_version is {v3.get('schema_version')!r}, expected 3")
    if v2.get("defaults") != v3.get("defaults"):
        errors.append("defaults differ between providers.json and providers.v3.json")
    r2, r3 = v2.get("providers", []), v3.get("providers", [])
    for i in range(max(len(r2), len(r3))):
        a = r2[i] if i < len(r2) else None
        b = r3[i] if i < len(r3) else None
        name = f"{(a or b)['package']} {(a or b)['version']}"
        if a is None or b is None:
            errors.append(f"record {i} ({name}) is only in {'providers.v3.json' if a is None else 'providers.json'}")
            continue
        if "command_contract" in a:
            errors.append(f"providers.json record {i} ({name}) carries command_contract (schema 2 must not)")
        contract = b.get("command_contract")
        if not isinstance(contract, str) or not contract.strip():
            errors.append(f"providers.v3.json record {i} ({name}) has no command_contract")
        if {k: v for k, v in b.items() if k != "command_contract"} != a:
            errors.append(f"record {i} ({name}) differs between providers.json and providers.v3.json")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1
    print(f"ok: {len(r2)} releases, providers.json (schema 2) and providers.v3.json (schema 3) agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
