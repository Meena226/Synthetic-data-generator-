"""
Quality Report Module

This module generates quality reports comparing synthetic data to original data:
1. Column Shapes (distributions)
2. Column Pair Trends (relationships)
3. Statistical comparisons
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from collections import Counter


def compare_column_shapes(original_df: pd.DataFrame, 
                         synthetic_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compare the shape (distribution) of each column between original and synthetic data.
    
    Column shape = how values are distributed in that column
    
    Args:
        original_df: Original dataset
        synthetic_df: Generated synthetic dataset
        
    Returns:
        Dictionary with shape comparisons for each column
    """
    shape_comparison = {}
    
    # Get common columns
    common_cols = set(original_df.columns) & set(synthetic_df.columns)
    
    for col in common_cols:
        orig_series = original_df[col].dropna()
        synth_series = synthetic_df[col].dropna()
        
        comparison = {
            "column": col,
            "original_count": len(orig_series),
            "synthetic_count": len(synth_series)
        }
        
        # For numeric columns: compare statistics
        if pd.api.types.is_numeric_dtype(orig_series):
            comparison["original_mean"] = float(orig_series.mean())
            comparison["synthetic_mean"] = float(synth_series.mean())
            comparison["mean_difference"] = abs(comparison["original_mean"] - comparison["synthetic_mean"])
            comparison["mean_difference_pct"] = round(
                (comparison["mean_difference"] / abs(comparison["original_mean"]) * 100) 
                if comparison["original_mean"] != 0 else 0, 2
            )
            
            comparison["original_std"] = float(orig_series.std())
            comparison["synthetic_std"] = float(synth_series.std())
            comparison["std_difference"] = abs(comparison["original_std"] - comparison["synthetic_std"])
        
        # For categorical columns: compare value distributions
        else:
            orig_counts = orig_series.value_counts(normalize=True).to_dict()
            synth_counts = synth_series.value_counts(normalize=True).to_dict()
            
            # Get all unique values
            all_values = set(orig_counts.keys()) | set(synth_counts.keys())
            
            distribution_diff = {}
            for val in all_values:
                orig_pct = orig_counts.get(val, 0) * 100
                synth_pct = synth_counts.get(val, 0) * 100
                distribution_diff[str(val)] = {
                    "original_pct": round(orig_pct, 2),
                    "synthetic_pct": round(synth_pct, 2),
                    "difference": round(abs(orig_pct - synth_pct), 2)
                }
            
            comparison["distribution_comparison"] = distribution_diff
        
        shape_comparison[col] = comparison
    
    return shape_comparison


def compare_column_pair_trends(original_df: pd.DataFrame,
                               synthetic_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compare relationships between pairs of columns.
    
    Column pair trends = how two columns relate to each other
    
    Args:
        original_df: Original dataset
        synthetic_df: Generated synthetic dataset
        
    Returns:
        Dictionary with pair trend comparisons
    """
    pair_trends = {}
    
    # Get numeric columns for correlation analysis
    orig_numeric = original_df.select_dtypes(include=[np.number])
    synth_numeric = synthetic_df.select_dtypes(include=[np.number])
    
    common_numeric_cols = set(orig_numeric.columns) & set(synth_numeric.columns)
    
    if len(common_numeric_cols) > 1:
        # Calculate correlation matrices
        orig_corr = orig_numeric[list(common_numeric_cols)].corr()
        synth_corr = synth_numeric[list(common_numeric_cols)].corr()
        
        # Compare correlations
        correlation_comparison = {}
        for col1 in orig_corr.columns:
            for col2 in orig_corr.columns:
                if col1 < col2:  # Avoid duplicates
                    orig_corr_val = orig_corr.loc[col1, col2]
                    synth_corr_val = synth_corr.loc[col1, col2]
                    
                    if not (np.isnan(orig_corr_val) or np.isnan(synth_corr_val)):
                        correlation_comparison[f"{col1} vs {col2}"] = {
                            "original_correlation": round(float(orig_corr_val), 3),
                            "synthetic_correlation": round(float(synth_corr_val), 3),
                            "difference": round(abs(orig_corr_val - synth_corr_val), 3)
                        }
        
        pair_trends["numeric_correlations"] = correlation_comparison
    
    # Check date relationships
    date_cols = []
    for col in original_df.columns:
        if original_df[col].dtype == 'object':
            # Simple check: if column name suggests it's a date
            if any(keyword in col.lower() for keyword in ['date', 'time', 'birth', 'admit', 'discharge']):
                date_cols.append(col)
    
    if len(date_cols) >= 2:
        date_relationships = []
        for i, col1 in enumerate(date_cols):
            for col2 in date_cols[i+1:]:
                # Check if relationship is preserved
                if col1 in synthetic_df.columns and col2 in synthetic_df.columns:
                    # Count how many times the relationship holds
                    # (This is simplified - would need proper date parsing)
                    date_relationships.append({
                        "pair": f"{col1} vs {col2}",
                        "note": "Date relationship check (requires date parsing for full analysis)"
                    })
        
        pair_trends["date_relationships"] = date_relationships
    
    return pair_trends


def generate_quality_report(original_dataset_version: str,
                          synthetic_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a complete quality report comparing synthetic data to original.
    
    Args:
        original_dataset_version: Version ID of the original dataset
        synthetic_records: List of generated synthetic records
        
    Returns:
        Complete quality report
    """
    from ingestion import load_canonical_dataset
    
    # Load original dataset
    original_df = load_canonical_dataset(original_dataset_version)
    
    # Convert synthetic records to DataFrame
    synthetic_df = pd.DataFrame(synthetic_records)
    
    # Run comparisons
    column_shapes = compare_column_shapes(original_df, synthetic_df)
    pair_trends = compare_column_pair_trends(original_df, synthetic_df)
    
    # Calculate overall quality score (simplified)
    quality_score = 100.0
    
    # Penalize for large differences in column shapes
    for col, comparison in column_shapes.items():
        if "mean_difference_pct" in comparison:
            if comparison["mean_difference_pct"] > 20:  # More than 20% difference
                quality_score -= 5
        elif "distribution_comparison" in comparison:
            # Check for large distribution differences
            max_diff = max(
                [v["difference"] for v in comparison["distribution_comparison"].values()],
                default=0
            )
            if max_diff > 15:  # More than 15% difference
                quality_score -= 5
    
    quality_score = max(0, quality_score)  # Don't go below 0
    
    # Build the report
    report = {
        "original_dataset": original_dataset_version,
        "synthetic_record_count": len(synthetic_records),
        "original_record_count": len(original_df),
        "quality_score": round(quality_score, 2),
        "column_shapes": column_shapes,
        "column_pair_trends": pair_trends,
        "summary": {
            "columns_compared": len(column_shapes),
            "numeric_pairs_compared": len(pair_trends.get("numeric_correlations", {})),
            "overall_assessment": "good" if quality_score >= 80 else "needs_improvement" if quality_score >= 60 else "poor"
        }
    }
    
    return report

