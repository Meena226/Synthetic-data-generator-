"""
Data Ingestion Module

This module handles:
1. Accepting user-uploaded data (CSV/JSON)
2. Normalizing and canonicalizing the data
3. Storing raw and canonical versions
4. Building rehydration mapping for nested JSON
"""

import json
import csv
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd
from pathlib import Path

# Directory to store uploaded datasets
STORAGE_DIR = Path("data_storage")
STORAGE_DIR.mkdir(exist_ok=True)

RAW_DIR = STORAGE_DIR / "raw"
CANONICAL_DIR = STORAGE_DIR / "canonical"
RAW_DIR.mkdir(exist_ok=True)
CANONICAL_DIR.mkdir(exist_ok=True)


def normalize_json(data: Any, parent_key: str = "", sep: str = ".") -> Dict[str, Any]:
    """
    Flatten nested JSON structure into a flat dictionary.
    
    Example:
        {"patient": {"name": "John", "age": 30}}
        becomes
        {"patient.name": "John", "patient.age": 30}
    
    Args:
        data: The JSON data (can be nested)
        parent_key: The parent key prefix (for nested structures)
        sep: Separator for nested keys (default: ".")
        
    Returns:
        Flattened dictionary
    """
    items = []
    
    if isinstance(data, dict):
        # If it's a dictionary, process each key-value pair
        for key, value in data.items():
            new_key = f"{parent_key}{sep}{key}" if parent_key else key
            if isinstance(value, (dict, list)):
                # If value is nested, recursively flatten it
                items.extend(normalize_json(value, new_key, sep=sep).items())
            else:
                items.append((new_key, value))
    elif isinstance(data, list):
        # If it's a list, process each item
        for i, item in enumerate(data):
            new_key = f"{parent_key}{sep}{i}" if parent_key else str(i)
            if isinstance(item, (dict, list)):
                items.extend(normalize_json(item, new_key, sep=sep).items())
            else:
                items.append((new_key, item))
    else:
        # Base case: simple value
        return {parent_key: data} if parent_key else {}
    
    return dict(items)


def build_rehydration_mapping(flat_data: Dict[str, Any], original_data: Any) -> Dict[str, Any]:
    """
    Build a mapping to reconstruct nested JSON from flattened data.
    
    This tells us how to "rehydrate" (rebuild) the original structure
    from the flattened canonical format.
    
    Args:
        flat_data: The flattened dictionary
        original_data: The original nested structure
        
    Returns:
        Mapping dictionary showing the structure
    """
    mapping = {}
    
    def traverse(obj, path=""):
        if isinstance(obj, dict):
            for key, value in obj.items():
                current_path = f"{path}.{key}" if path else key
                if isinstance(value, (dict, list)):
                    mapping[current_path] = {"type": type(value).__name__, "nested": True}
                    traverse(value, current_path)
                else:
                    mapping[current_path] = {"type": type(value).__name__, "nested": False}
        elif isinstance(obj, list) and len(obj) > 0:
            # Use first item as template
            traverse(obj[0], path)
    
    traverse(original_data)
    return mapping


def ingest_json(file_content: str, dataset_name: str) -> Dict[str, Any]:
    """
    Ingest JSON data from uploaded file.
    
    Args:
        file_content: The JSON file content as string
        dataset_name: Name for this dataset version
        
    Returns:
        Dictionary with ingestion results and paths
    """
    try:
        # Parse JSON
        data = json.loads(file_content)
        
        # Handle both single objects and arrays
        if isinstance(data, list):
            records = data
        elif isinstance(data, dict):
            records = [data]
        else:
            raise ValueError("JSON must be an object or array")
        
        # Create version timestamp
        version_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        dataset_version = f"{dataset_name}_{version_id}"
        
        # Save raw JSON
        raw_path = RAW_DIR / f"{dataset_version}.json"
        with open(raw_path, 'w') as f:
            json.dump(records, f, indent=2)
        
        # Normalize (flatten) the data
        normalized_records = []
        rehydration_mapping = None
        
        for record in records:
            flat_record = normalize_json(record)
            normalized_records.append(flat_record)
            
            # Build rehydration mapping from first record
            if rehydration_mapping is None:
                rehydration_mapping = build_rehydration_mapping(flat_record, record)
        
        # Convert to DataFrame for easier handling
        df = pd.DataFrame(normalized_records)
        
        # Save canonical (flattened) version as CSV
        canonical_path = CANONICAL_DIR / f"{dataset_version}.csv"
        df.to_csv(canonical_path, index=False)
        
        # Save rehydration mapping
        mapping_path = STORAGE_DIR / f"{dataset_version}_mapping.json"
        with open(mapping_path, 'w') as f:
            json.dump(rehydration_mapping, f, indent=2)
        
        return {
            "status": "success",
            "dataset_version": dataset_version,
            "raw_path": str(raw_path),
            "canonical_path": str(canonical_path),
            "mapping_path": str(mapping_path),
            "record_count": len(records),
            "rehydration_mapping": rehydration_mapping
        }
        
    except json.JSONDecodeError as e:
        return {"status": "error", "message": f"Invalid JSON: {str(e)}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def ingest_csv(file_content: str, dataset_name: str) -> Dict[str, Any]:
    """
    Ingest CSV data from uploaded file.
    
    Args:
        file_content: The CSV file content as string
        dataset_name: Name for this dataset version
        
    Returns:
        Dictionary with ingestion results and paths
    """
    try:
        # Read CSV into DataFrame
        from io import StringIO
        df = pd.read_csv(StringIO(file_content))
        
        # Create version timestamp
        version_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        dataset_version = f"{dataset_name}_{version_id}"
        
        # Save raw CSV
        raw_path = RAW_DIR / f"{dataset_version}.csv"
        df.to_csv(raw_path, index=False)
        
        # CSV is already flat, so canonical = raw
        canonical_path = CANONICAL_DIR / f"{dataset_version}.csv"
        df.to_csv(canonical_path, index=False)
        
        # No rehydration needed for CSV (already flat)
        rehydration_mapping = {}
        for col in df.columns:
            rehydration_mapping[col] = {"type": "column", "nested": False}
        
        mapping_path = STORAGE_DIR / f"{dataset_version}_mapping.json"
        with open(mapping_path, 'w') as f:
            json.dump(rehydration_mapping, f, indent=2)
        
        return {
            "status": "success",
            "dataset_version": dataset_version,
            "raw_path": str(raw_path),
            "canonical_path": str(canonical_path),
            "mapping_path": str(mapping_path),
            "record_count": len(df),
            "rehydration_mapping": rehydration_mapping
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}


def load_canonical_dataset(dataset_version: str) -> pd.DataFrame:
    """
    Load a canonical (flattened) dataset.
    
    Args:
        dataset_version: The dataset version identifier
        
    Returns:
        pandas DataFrame with the canonical data
    """
    canonical_path = CANONICAL_DIR / f"{dataset_version}.csv"
    if not canonical_path.exists():
        raise FileNotFoundError(f"Dataset {dataset_version} not found")
    
    return pd.read_csv(canonical_path)


def get_dataset_info(dataset_version: str) -> Dict[str, Any]:
    """
    Get information about a stored dataset.
    
    Args:
        dataset_version: The dataset version identifier
        
    Returns:
        Dictionary with dataset information
    """
    try:
        df = load_canonical_dataset(dataset_version)
        mapping_path = STORAGE_DIR / f"{dataset_version}_mapping.json"
        
        mapping = {}
        if mapping_path.exists():
            with open(mapping_path, 'r') as f:
                mapping = json.load(f)
        
        return {
            "dataset_version": dataset_version,
            "record_count": len(df),
            "column_count": len(df.columns),
            "columns": list(df.columns),
            "rehydration_mapping": mapping
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

