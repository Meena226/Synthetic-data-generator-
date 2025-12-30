"""
Data Profiler Module

This module analyzes uploaded data to:
1. Infer schema (structure and types)
2. Detect data types (string, number, date, etc.)
3. Identify missingness patterns
4. Calculate marginals (column distributions)
5. Summarize relationships between columns
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import re
from collections import Counter


def detect_type(series: pd.Series) -> Dict[str, Any]:
    """
    Detect the data type of a column.
    
    Checks for:
    - UUID (unique identifiers)
    - Date/DateTime
    - Integer
    - Float
    - Boolean
    - String (categorical or text)
    
    Args:
        series: pandas Series (a column of data)
        
    Returns:
        Dictionary with type information
    """
    # Remove null values for type detection
    non_null = series.dropna()
    
    if len(non_null) == 0:
        return {"type": "unknown", "nullable": True}
    
    # Check for UUID pattern
    uuid_pattern = re.compile(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
        re.IGNORECASE
    )
    if all(non_null.astype(str).str.match(uuid_pattern)):
        return {"type": "uuid", "nullable": series.isna().any()}
    
    # Check for date patterns
    date_patterns = [
        r'^\d{4}-\d{2}-\d{2}$',  # YYYY-MM-DD
        r'^\d{2}/\d{2}/\d{4}$',  # MM/DD/YYYY
        r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}',  # DateTime
    ]
    
    date_matches = 0
    for pattern in date_patterns:
        matches = non_null.astype(str).str.match(pattern).sum()
        if matches > len(non_null) * 0.8:  # 80% match threshold
            date_matches += matches
    
    if date_matches > len(non_null) * 0.8:
        return {"type": "date", "nullable": series.isna().any()}
    
    # Check for numeric types
    try:
        numeric = pd.to_numeric(non_null, errors='coerce')
        if numeric.notna().sum() > len(non_null) * 0.9:  # 90% are numeric
            if (numeric % 1 == 0).all():  # All are integers
                return {
                    "type": "integer",
                    "min": int(numeric.min()),
                    "max": int(numeric.max()),
                    "nullable": series.isna().any()
                }
            else:  # Floats
                return {
                    "type": "float",
                    "min": float(numeric.min()),
                    "max": float(numeric.max()),
                    "nullable": series.isna().any()
                }
    except:
        pass
    
    # Check for boolean
    bool_values = non_null.astype(str).str.lower()
    if set(bool_values.unique()).issubset({'true', 'false', '1', '0', 'yes', 'no'}):
        return {"type": "boolean", "nullable": series.isna().any()}
    
    # Check if categorical (few unique values)
    unique_ratio = non_null.nunique() / len(non_null)
    if unique_ratio < 0.1 and non_null.nunique() < 50:  # Less than 10% unique, max 50 categories
        return {
            "type": "categorical",
            "categories": non_null.unique().tolist(),
            "nullable": series.isna().any()
        }
    
    # Default to string/text
    return {
        "type": "string",
        "nullable": series.isna().any(),
        "avg_length": non_null.astype(str).str.len().mean() if len(non_null) > 0 else 0
    }


def analyze_missingness(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyze patterns of missing values.
    
    Args:
        df: pandas DataFrame
        
    Returns:
        Dictionary with missingness statistics
    """
    missing_stats = {}
    total_rows = len(df)
    
    for col in df.columns:
        missing_count = df[col].isna().sum()
        missing_stats[col] = {
            "missing_count": int(missing_count),
            "missing_percentage": round((missing_count / total_rows) * 100, 2) if total_rows > 0 else 0,
            "complete_count": int(total_rows - missing_count)
        }
    
    return missing_stats


def calculate_marginals(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate marginal distributions for each column.
    
    Marginals = the distribution of values in each column
    
    Args:
        df: pandas DataFrame
        
    Returns:
        Dictionary with marginal statistics for each column
    """
    marginals = {}
    
    for col in df.columns:
        series = df[col]
        col_type = detect_type(series)
        
        marginal = {
            "type_info": col_type,
            "total_count": len(series),
            "unique_count": series.nunique()
        }
        
        # Add type-specific statistics
        if col_type["type"] == "categorical":
            value_counts = series.value_counts().to_dict()
            marginal["distribution"] = {str(k): int(v) for k, v in value_counts.items()}
        
        elif col_type["type"] in ["integer", "float"]:
            non_null = series.dropna()
            if len(non_null) > 0:
                marginal["mean"] = float(non_null.mean())
                marginal["median"] = float(non_null.median())
                marginal["std"] = float(non_null.std()) if len(non_null) > 1 else 0.0
        
        elif col_type["type"] == "string":
            # Sample of unique values
            unique_vals = series.dropna().unique()
            marginal["sample_values"] = unique_vals[:10].tolist()  # First 10 unique values
        
        marginals[col] = marginal
    
    return marginals


def analyze_relationships(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyze relationships between columns.
    
    Looks for:
    - Date relationships (e.g., discharge_date > admit_date)
    - Numeric correlations
    - Categorical dependencies
    
    Args:
        df: pandas DataFrame
        
    Returns:
        Dictionary with relationship summaries
    """
    relationships = {
        "date_pairs": [],
        "numeric_correlations": {},
        "potential_constraints": []
    }
    
    # Find date columns
    date_cols = []
    for col in df.columns:
        col_type = detect_type(df[col])
        if col_type["type"] == "date":
            date_cols.append(col)
    
    # Check for date pairs that might have ordering constraints
    for i, col1 in enumerate(date_cols):
        for col2 in date_cols[i+1:]:
            # Check if names suggest ordering (e.g., "admit" vs "discharge")
            if any(keyword in col1.lower() for keyword in ['start', 'begin', 'admit', 'created']):
                if any(keyword in col2.lower() for keyword in ['end', 'finish', 'discharge', 'completed']):
                    relationships["date_pairs"].append({
                        "earlier": col1,
                        "later": col2,
                        "constraint": f"{col2} > {col1}"
                    })
    
    # Check for age/date_of_birth relationships
    age_cols = [col for col in df.columns if 'age' in col.lower()]
    dob_cols = [col for col in df.columns if any(kw in col.lower() for kw in ['birth', 'dob', 'date_of_birth'])]
    
    if age_cols and dob_cols:
        relationships["potential_constraints"].append({
            "type": "age_birth_consistency",
            "age_column": age_cols[0],
            "birth_column": dob_cols[0],
            "constraint": f"age must match {dob_cols[0]}"
        })
    
    # Numeric correlations (simple version)
    numeric_cols = []
    for col in df.columns:
        col_type = detect_type(df[col])
        if col_type["type"] in ["integer", "float"]:
            numeric_cols.append(col)
    
    if len(numeric_cols) > 1:
        numeric_df = df[numeric_cols].select_dtypes(include=[np.number])
        if len(numeric_df.columns) > 1:
            corr_matrix = numeric_df.corr()
            # Store strong correlations (>0.7 or <-0.7)
            for i, col1 in enumerate(corr_matrix.columns):
                for col2 in corr_matrix.columns[i+1:]:
                    corr_value = corr_matrix.loc[col1, col2]
                    if abs(corr_value) > 0.7:
                        relationships["numeric_correlations"][f"{col1} vs {col2}"] = round(float(corr_value), 3)
    
    return relationships


def profile_dataset(dataset_version: str) -> Dict[str, Any]:
    """
    Complete profiling of a dataset.
    
    This is the main function that runs all profiling steps:
    1. Schema inference
    2. Type detection
    3. Missingness analysis
    4. Marginal calculations
    5. Relationship analysis
    
    Args:
        dataset_version: The dataset version to profile
        
    Returns:
        Complete blueprint with all profiling information
    """
    from ingestion import load_canonical_dataset
    
    # Load the canonical dataset
    df = load_canonical_dataset(dataset_version)
    
    # Run all profiling steps
    schema = {}
    for col in df.columns:
        schema[col] = detect_type(df[col])
    
    missingness = analyze_missingness(df)
    marginals = calculate_marginals(df)
    relationships = analyze_relationships(df)
    
    # Build the complete blueprint
    blueprint = {
        "dataset_version": dataset_version,
        "schema": schema,
        "missingness_patterns": missingness,
        "marginals": marginals,
        "relationships": relationships,
        "record_count": len(df),
        "column_count": len(df.columns),
        "columns": list(df.columns),
        "profiled_at": datetime.now().isoformat()
    }
    
    return blueprint

