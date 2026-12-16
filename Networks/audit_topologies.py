"""Audit TopologyBench workbooks independently of the QKD engines.

Run: python Networks/audit_topologies.py Networks --output audit.json
The report flags suspicious data; it does not repair source files. A warning
for a short edge is not proof of a coordinate error. Exit 1 on structural errors.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from zipfile import BadZipFile

import openpyxl


def node_id(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value)


def distance_km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(min(1.0, max(0.0, h))))


def audit(path):
    result = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "nodes": 0, "edges": 0, "errors": [], "warnings": []}
    errors, warnings = result["errors"], result["warnings"]
    try:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            node_sheets = [s for s in wb.sheetnames if s.lower().startswith("nodes")]
            edge_sheets = [s for s in wb.sheetnames if s.lower().startswith("edges")]
            if len(node_sheets) != 1 or len(edge_sheets) != 1:
                errors.append("Expected exactly one Nodes and one Edges sheet")
                return result
            node_header = tuple(next(wb[node_sheets[0]].values, ())[:3])
            edge_header = tuple(next(wb[edge_sheets[0]].values, ())[:4])
            if node_header != ("Node_ID", "Latitude", "Longitude") or edge_header != (
                "Edge_ID", "Source", "Destination", "Computed Length (km)"
            ):
                errors.append("Unexpected node or edge column headers")
                return result
            nodes = {}
            for rowno, row in enumerate(wb[node_sheets[0]].iter_rows(min_row=2, values_only=True), 2):
                if not any(value is not None for value in row):
                    continue
                if len(row) < 3 or row[0] is None:
                    errors.append(f"Node row {rowno}: missing ID or coordinates")
                    continue
                nid = node_id(row[0])
                if nid in nodes:
                    errors.append(f"Node row {rowno}: duplicate ID {nid}")
                    continue
                try:
                    lat, lon = float(row[1]), float(row[2])
                    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
                        raise ValueError
                except (ValueError, TypeError):
                    errors.append(f"Node row {rowno}: invalid coordinates")
                    continue
                nodes[nid] = (lat, lon)
            result["nodes"] = len(nodes)
            seen = set()
            for rowno, row in enumerate(wb[edge_sheets[0]].iter_rows(min_row=2, values_only=True), 2):
                if not any(value is not None for value in row):
                    continue
                result["edges"] += 1
                if len(row) < 4 or row[1] is None or row[2] is None:
                    errors.append(f"Edge row {rowno}: missing endpoints or length")
                    continue
                a, b = node_id(row[1]), node_id(row[2])
                if a not in nodes or b not in nodes:
                    errors.append(f"Edge row {rowno}: unknown endpoint {a}, {b}")
                    continue
                edge = tuple(sorted((a, b)))
                if a == b:
                    warnings.append(f"Edge row {rowno}: self-loop at {a}")
                if edge in seen:
                    warnings.append(f"Edge row {rowno}: repeated endpoint pair {a}, {b}")
                seen.add(edge)
                try:
                    length = float(row[3])
                    if not math.isfinite(length) or length <= 0:
                        raise ValueError
                except (TypeError, ValueError):
                    errors.append(f"Edge row {rowno}: missing or invalid length")
                    continue
                great_circle = distance_km(nodes[a], nodes[b])
                if length + 0.1 < great_circle:
                    warnings.append(f"Edge row {rowno}: {length:.2f} km below great-circle {great_circle:.2f} km ({a}, {b})")
            if not nodes or not result["edges"]:
                errors.append("Empty node or edge table")
        finally:
            wb.close()
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        errors.append(f"Could not read workbook: {exc}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", required=True, help="New JSON file; existing files are not overwritten")
    args = parser.parse_args()
    paths = sorted(args.directory.glob("TOP_*.xlsx"))
    if not paths:
        parser.error("No TOP_*.xlsx files found")
    results = [audit(path) for path in paths]
    with open(args.output, "x", encoding="utf-8") as output:
        json.dump({"files": len(results), "topologies": results}, output, indent=2)
        output.write("\n")
    errors = sum(len(r["errors"]) for r in results)
    warnings = sum(len(r["warnings"]) for r in results)
    print(f"Audited {len(results)} workbooks: {errors} errors, {warnings} warnings")
    return int(errors > 0)


if __name__ == "__main__":
    raise SystemExit(main())
