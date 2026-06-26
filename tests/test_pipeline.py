import json
import pytest
from pathlib import Path
from pipeline import read_csv, transform, run


SAMPLE_CSV = Path(__file__).parent.parent / "data" / "sample.csv"


def test_read_csv():
    records = read_csv(str(SAMPLE_CSV))
    assert len(records) == 99
    assert records[0]["name"] == "Alice"


def test_read_csv_missing_file():
    with pytest.raises(FileNotFoundError):
        read_csv("nonexistent.csv")


def test_transform_empty():
    result = transform([])
    assert result["total_records"] == 0
    assert result["summary"] == []


def test_transform_counts():
    records = read_csv(str(SAMPLE_CSV))
    result = transform(records)
    assert result["total_records"] == 5


def test_transform_numeric_summary():
    records = read_csv(str(SAMPLE_CSV))
    result = transform(records)
    fields = {s["field"] for s in result["summary"]}
    assert "age" in fields
    assert "score" in fields
    assert "salary" in fields


def test_transform_avg_age():
    records = read_csv(str(SAMPLE_CSV))
    result = transform(records)
    age_summary = next(s for s in result["summary"] if s["field"] == "age")
    assert age_summary["avg"] == 30.0


def test_run_stdout(capsys):
    run(str(SAMPLE_CSV))
    captured = capsys.readouterr()
    output = json.loads(captured.out)
    assert output["total_records"] == 5


def test_run_to_file(tmp_path):
    out = tmp_path / "result.json"
    run(str(SAMPLE_CSV), str(out))
    result = json.loads(out.read_text())
    assert result["total_records"] == 5
