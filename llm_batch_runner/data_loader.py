"""Data loading and iteration for CSV, Excel, and JSON."""

import json
from pathlib import Path
from typing import Any, Dict, Iterator, List

import pandas as pd

from llm_batch_runner.types import DataIterator, RowData


class DataLoader:
    """Loads data from various formats and provides row-by-row iteration."""

    @staticmethod
    def load(file_path: Path) -> DataIterator:
        """Load data from a file and return an iterator over rows/elements."""
        file_path = Path(file_path)
        suffix = file_path.suffix.lower()

        if suffix == ".csv":
            return DataLoader._load_csv(file_path)
        elif suffix in (".xlsx", ".xls"):
            return DataLoader._load_excel(file_path)
        elif suffix == ".json":
            return DataLoader._load_json(file_path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    @staticmethod
    def _load_csv(file_path: Path) -> DataIterator:
        """Load CSV file and iterate over rows."""
        df = pd.read_csv(file_path)
        for _, row in df.iterrows():
            yield row.to_dict()

    @staticmethod
    def _load_excel(file_path: Path) -> DataIterator:
        """Load Excel file and iterate over rows."""
        df = pd.read_excel(file_path)
        for _, row in df.iterrows():
            yield row.to_dict()

    @staticmethod
    def _load_json(file_path: Path) -> DataIterator:
        """Load JSON file and iterate over elements."""
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Handle different JSON structures
        if isinstance(data, list):
            # List of objects
            for item in data:
                if isinstance(item, dict):
                    yield item
                else:
                    # Wrap primitive values
                    yield {"value": item}
        elif isinstance(data, dict):
            # Single object or object with array values
            if data and all(isinstance(v, list) for v in data.values()):
                # Convert to row format
                keys = list(data.keys())
                max_len = max(len(v) for v in data.values())
                for i in range(max_len):
                    yield {k: data[k][i] if i < len(data[k]) else None for k in keys}
            else:
                # Single object - yield as one row
                yield data
        else:
            # Primitive value
            yield {"value": data}

    @staticmethod
    def save(
        output_path: Path, data: List[Dict[str, Any]], format: str | None = None
    ) -> None:
        """Save data to a file in the specified format."""
        output_path = Path(output_path)
        if format is None:
            format = output_path.suffix.lower().lstrip(".")

        # Serialize complex objects (dicts, lists) to JSON strings for CSV/Excel
        def serialize_value(value: Any) -> Any:
            """Serialize complex values to strings for CSV/Excel compatibility."""
            if isinstance(value, (dict, list)):
                return json.dumps(value, ensure_ascii=False)
            return value

        if format == "csv":
            # Convert complex objects to JSON strings
            serialized_data = [
                {k: serialize_value(v) for k, v in row.items()} for row in data
            ]
            df = pd.DataFrame(serialized_data)
            df.to_csv(output_path, index=False)
        elif format in ("xlsx", "xls"):
            # Convert complex objects to JSON strings
            serialized_data = [
                {k: serialize_value(v) for k, v in row.items()} for row in data
            ]
            df = pd.DataFrame(serialized_data)
            df.to_excel(output_path, index=False, engine="openpyxl")
        elif format == "json":
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"Unsupported output format: {format}")

