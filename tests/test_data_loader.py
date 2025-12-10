"""Tests for data loading."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import pytest

from llm_batch_runner.data_loader import DataLoader


def test_load_csv():
    """Test loading CSV data."""
    with TemporaryDirectory() as tmpdir:
        csv_file = Path(tmpdir) / "test.csv"
        df = pd.DataFrame({"text": ["A", "B"], "id": [1, 2]})
        df.to_csv(csv_file, index=False)

        rows = list(DataLoader.load(csv_file))
        assert len(rows) == 2
        assert rows[0]["text"] == "A"
        assert rows[0]["id"] == 1


def test_load_excel():
    """Test loading Excel data."""
    with TemporaryDirectory() as tmpdir:
        excel_file = Path(tmpdir) / "test.xlsx"
        df = pd.DataFrame({"text": ["A", "B"], "id": [1, 2]})
        df.to_excel(excel_file, index=False, engine="openpyxl")

        rows = list(DataLoader.load(excel_file))
        assert len(rows) == 2
        assert rows[0]["text"] == "A"


def test_load_json_array():
    """Test loading JSON array."""
    with TemporaryDirectory() as tmpdir:
        json_file = Path(tmpdir) / "test.json"
        data = [{"text": "A", "id": 1}, {"text": "B", "id": 2}]
        json_file.write_text(json.dumps(data))

        rows = list(DataLoader.load(json_file))
        assert len(rows) == 2
        assert rows[0]["text"] == "A"


def test_load_json_object():
    """Test loading JSON object."""
    with TemporaryDirectory() as tmpdir:
        json_file = Path(tmpdir) / "test.json"
        data = {"text": "A", "id": 1}
        json_file.write_text(json.dumps(data))

        rows = list(DataLoader.load(json_file))
        assert len(rows) == 1
        assert rows[0]["text"] == "A"


def test_save_csv():
    """Test saving data to CSV."""
    with TemporaryDirectory() as tmpdir:
        output_file = Path(tmpdir) / "output.csv"
        data = [{"text": "A", "id": 1}, {"text": "B", "id": 2}]
        DataLoader.save(output_file, data)

        assert output_file.exists()
        df = pd.read_csv(output_file)
        assert len(df) == 2


def test_save_json():
    """Test saving data to JSON."""
    with TemporaryDirectory() as tmpdir:
        output_file = Path(tmpdir) / "output.json"
        data = [{"text": "A", "id": 1}]
        DataLoader.save(output_file, data)

        assert output_file.exists()
        loaded = json.loads(output_file.read_text())
        assert len(loaded) == 1
        assert loaded[0]["text"] == "A"

