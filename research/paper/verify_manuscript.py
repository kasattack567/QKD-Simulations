"""Check manuscript evidence, regenerated assets, citations and compiled PDFs.

Requires PyMuPDF 1.26.7 in the document-review environment. This verifies the
presentation build; it does not substitute for independent scientific review.
"""

import argparse
import csv
import hashlib
import json
import platform
import re
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def records(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build_directory", type=Path)
    parser.add_argument("--asset-repeat", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    assets = HERE / "assets"
    manifest = json.loads((assets / "manifest.json").read_text())
    for name, digest in manifest["source_sha256"].items():
        require(sha(HERE / name) == digest, f"asset source changed: {name}")
    for name, digest in manifest["input_sha256"].items():
        require(
            sha(HERE.parent / "finite-key" / name) == digest,
            f"evidence changed: {name}",
        )
    for name, digest in manifest["output_sha256"].items():
        require(sha(assets / name) == digest, f"tracked asset changed: {name}")
        require(
            sha(args.asset_repeat / name) == digest,
            f"asset is not byte-reproducible: {name}",
        )
    require(
        sha(args.asset_repeat / "manifest.json") == sha(assets / "manifest.json"),
        "repeat asset receipt differs",
    )
    facts = json.loads((assets / "facts.json").read_text())
    definitions = set(
        re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (assets / "facts.tex").read_text())
    )
    require(set(facts) == definitions, "fact/macros differ")
    require(len(facts) == 42, "unexpected number of declared manuscript facts")
    for value in facts.values():
        require(
            (HERE.parent / "finite-key" / value["source"]).exists(),
            "fact source is missing",
        )
    expected_rows = {
        "link_points.csv": 54,
        "relay_ratios.csv": 210,
        "resource_summary.csv": 4,
        "cost_surface.csv": 156,
        "sensitivity_points.csv": 29,
    }
    for name, count in expected_rows.items():
        require(
            len(records(assets / name)) == count,
            f"incomplete presentation data: {name}",
        )
    surfaces = records(assets / "cost_surface.csv")
    require(all(int(r["count"]) == 105 for r in surfaces), "cost cell omits topologies")
    points = records(assets / "link_points.csv")
    zero_counts = {
        p: sum(r["protocol"] == p and int(r["key_bits"]) == 0 for r in points)
        for p in ["BB84", "GG02"]
    }
    require(zero_counts == {"BB84": 6, "GG02": 15}, "headline zero cases changed")
    citations = set()
    for name in ["manuscript.tex", "supplement.tex"]:
        for group in re.findall(r"\\cite\{([^}]+)\}", (HERE / name).read_text()):
            citations.update(group.split(","))
    bibliography = set(
        re.findall(r"@\w+\{([^,]+),", (HERE / "references.bib").read_text())
    )
    consulted = {
        r["citation_key"]
        for r in json.loads((HERE / "sources-consulted.json").read_text())["sources"]
    }
    require(
        citations <= bibliography and citations <= consulted,
        "uncatalogued or unresolved citation",
    )
    require(bibliography == consulted, "bibliography/source register differ")
    claims = records(HERE / "claim-ledger.csv")
    require(len({r["claim_id"] for r in claims}) == len(claims), "duplicate claim ID")
    for claim in claims:
        require(
            (HERE / claim["evidence_path"]).exists(),
            f"missing claim evidence: {claim['claim_id']}",
        )
        require(
            set(filter(None, claim["citation_keys"].split(";"))) <= bibliography,
            "unknown claim citation",
        )
    pdf_records = {}
    for name in ["manuscript", "supplement"]:
        path = args.build_directory / f"{name}.pdf"
        log = (args.build_directory / f"{name}.log").read_text(errors="replace")
        require("Overfull" not in log, f"overfull typesetting box in {name}")
        require(
            not re.search(
                r"(?:Citation|Reference).*undefined|undefined references", log
            ),
            f"unresolved LaTeX reference in {name}",
        )
        doc = fitz.open(path)
        require(
            7 <= len(doc) <= 8 if name == "manuscript" else 1 <= len(doc) <= 6,
            f"unexpected page count: {name}/{len(doc)}",
        )
        word_counts = []
        all_text = []
        for page in doc:
            text = page.get_text()
            all_text.append(text)
            word_counts.append(len(text.split()))
            require("??" not in text, f"unresolved marker in {name}")
            require(word_counts[-1] >= 80, f"nearly empty page in {name}")
            for block in page.get_text("blocks"):
                x0, y0, x1, y1 = block[:4]
                require(
                    x0 >= -0.5
                    and y0 >= -0.5
                    and x1 <= page.rect.width + 0.5
                    and y1 <= page.rect.height + 0.5,
                    f"text extends beyond page in {name}",
                )
        pdf_records[name] = {
            "pages": len(doc),
            "words_per_page": word_counts,
            "pdf_sha256": sha(path),
            "extracted_text_sha256": hashlib.sha256(
                "\n".join(all_text).encode()
            ).hexdigest(),
            "log_sha256": sha(args.build_directory / f"{name}.log"),
            "overfull_boxes": 0,
            "unresolved_references": 0,
            "underfull_warnings": log.count("Underfull"),
            "text_within_pages": True,
        }
    report = {
        "status": "passed",
        "scope": "Manuscript presentation/evidence checks; independent scientific review remains Task 8.",
        "command": sys.argv,
        "python": platform.python_version(),
        "pymupdf": fitz.VersionBind,
        "numerical_source_commit": manifest["numerical_source_commit"],
        "evidence_commit": manifest["evidence_commit"],
        "checked_evidence_inputs": len(manifest["input_sha256"]),
        "exactly_repeated_assets": len(manifest["output_sha256"]),
        "figures": 4,
        "numeric_fact_records": len(facts),
        "claim_records": len(claims),
        "consulted_citations": len(citations),
        "zero_link_cases": zero_counts,
        "presentation_data_rows": expected_rows,
        "pdfs": pdf_records,
        "source_sha256": {
            n: sha(HERE / n)
            for n in [
                "manuscript.tex",
                "supplement.tex",
                "references.bib",
                "claim-ledger.csv",
                "sources-consulted.json",
                "build_assets.py",
                "verify_manuscript.py",
                "figure_config.json",
                "toolchain.json",
            ]
        },
        "visual_review": "Separate human-readable review record in README; this program checks bounds, not visual semantics.",
    }
    with args.report.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: report[k]
                for k in [
                    "status",
                    "figures",
                    "numeric_fact_records",
                    "claim_records",
                    "consulted_citations",
                    "exactly_repeated_assets",
                    "pdfs",
                ]
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
