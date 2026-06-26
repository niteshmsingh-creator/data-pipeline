import csv
import json
import sys
from pathlib import Path


def read_csv(filepath: str) -> list[dict]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {filepath}")
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def transform(records: list[dict]) -> dict:
    if not records:
        return {"total_records": 0, "summary": []}

    numeric_fields = {
        key for key in records[0]
        if all(row[key].replace(".", "", 1).lstrip("-").isdigit() for row in records if row[key])
    }

    summary = []
    for field in numeric_fields:
        values = [float(row[field]) for row in records if row[field]]
        summary.append({
            "field": field,
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": round(sum(values) / len(values), 2),
        })

    return {"total_records": len(records), "summary": summary}


def run(input_file: str, output_file: str | None = None):
    records = read_csv(input_file)
    result = transform(records)
    output = json.dumps(result, indent=2)

    if output_file:
        Path(output_file).write_text(output)
        print(f"Output written to {output_file}")
    else:
        print(output)

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pipeline.py <input.csv> [output.json]")
        sys.exit(1)
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
