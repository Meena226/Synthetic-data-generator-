"""
Data Validator Module

This module validates generated synthetic data against:
1. Schema constraints (types, formats)
2. Rule-based constraints (e.g., discharge_date > admit_date)
3. Data integrity rules
"""

from typing import Dict, List, Any
import pandas as pd
from datetime import datetime, date
import re


def validate_schema(record: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
    """
    Validate a single record against the schema.
    
    Args:
        record: A single generated record
        schema: The schema blueprint from profiler
        
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    
    for col_name, col_info in schema.items():
        if col_name not in record:
            if not col_info.get("nullable", False):
                errors.append(f"Missing required column: {col_name}")
            continue
        
        value = record[col_name]
        col_type = col_info.get("type", "unknown")
        
        # Check null values
        if value is None or (isinstance(value, str) and value.strip() == ""):
            if not col_info.get("nullable", False):
                errors.append(f"Column {col_name} cannot be null")
            continue
        
        # Type-specific validation
        if col_type == "uuid":
            uuid_pattern = re.compile(
                r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
                re.IGNORECASE
            )
            if not uuid_pattern.match(str(value)):
                errors.append(f"Column {col_name} must be a valid UUID")
        
        elif col_type == "date":
            date_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}$')
            if not date_pattern.match(str(value)):
                errors.append(f"Column {col_name} must be in YYYY-MM-DD format")
        
        elif col_type == "integer":
            try:
                int_val = int(value)
                if "min" in col_info and int_val < col_info["min"]:
                    errors.append(f"Column {col_name} value {int_val} is below minimum {col_info['min']}")
                if "max" in col_info and int_val > col_info["max"]:
                    errors.append(f"Column {col_name} value {int_val} is above maximum {col_info['max']}")
            except (ValueError, TypeError):
                errors.append(f"Column {col_name} must be an integer")
        
        elif col_type == "float":
            try:
                float_val = float(value)
                if "min" in col_info and float_val < col_info["min"]:
                    errors.append(f"Column {col_name} value {float_val} is below minimum {col_info['min']}")
                if "max" in col_info and float_val > col_info["max"]:
                    errors.append(f"Column {col_name} value {float_val} is above maximum {col_info['max']}")
            except (ValueError, TypeError):
                errors.append(f"Column {col_name} must be a number")
        
        elif col_type == "categorical":
            if "categories" in col_info:
                if value not in col_info["categories"]:
                    errors.append(f"Column {col_name} value '{value}' not in allowed categories")
    
    return errors


def validate_constraints(record: Dict[str, Any], constraints: List[Dict[str, Any]]) -> List[str]:
    """
    Validate a record against rule-based constraints.
    
    Args:
        record: A single generated record
        constraints: List of constraint definitions
        
    Returns:
        List of constraint violation messages (empty if valid)
    """
    errors = []
    
    for constraint in constraints:
        constraint_type = constraint.get("type")
        
        if constraint_type == "date_ordering":
            # Check that later_date > earlier_date
            earlier_col = constraint.get("earlier_column")
            later_col = constraint.get("later_column")
            
            if earlier_col in record and later_col in record:
                try:
                    earlier_date = datetime.strptime(record[earlier_col], "%Y-%m-%d").date()
                    later_date = datetime.strptime(record[later_col], "%Y-%m-%d").date()
                    
                    if later_date <= earlier_date:
                        errors.append(
                            f"Constraint violation: {later_col} ({later_date}) must be after "
                            f"{earlier_col} ({earlier_date})"
                        )
                except (ValueError, TypeError):
                    pass  # Date parsing errors handled by schema validation
        
        elif constraint_type == "age_birth_consistency":
            # Check that age matches date_of_birth
            age_col = constraint.get("age_column")
            birth_col = constraint.get("birth_column")
            
            if age_col in record and birth_col in record:
                try:
                    birth_date = datetime.strptime(record[birth_col], "%Y-%m-%d").date()
                    today = date.today()
                    calculated_age = (today.year - birth_date.year - 
                                    ((today.month, today.day) < (birth_date.month, birth_date.day)))
                    actual_age = int(record[age_col])
                    
                    if abs(calculated_age - actual_age) > 1:  # Allow 1 year tolerance
                        errors.append(
                            f"Constraint violation: {age_col} ({actual_age}) does not match "
                            f"{birth_col} (calculated age: {calculated_age})"
                        )
                except (ValueError, TypeError):
                    pass
        
        elif constraint_type == "custom":
            # For custom constraint expressions (future enhancement)
            expression = constraint.get("expression")
            if expression:
                # This would need a safe expression evaluator
                pass
    
    return errors


def validate_dataset(records: List[Dict[str, Any]], 
                    schema: Dict[str, Any],
                    constraints: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Validate an entire generated dataset.
    
    Args:
        records: List of generated records
        schema: Schema blueprint from profiler
        constraints: Optional list of constraints to check
        
    Returns:
        Validation report with errors and statistics
    """
    if constraints is None:
        constraints = []
    
    total_records = len(records)
    schema_errors = []
    constraint_errors = []
    valid_records = 0
    
    for i, record in enumerate(records):
        # Validate schema
        schema_errs = validate_schema(record, schema)
        if schema_errs:
            schema_errors.append({
                "record_index": i,
                "errors": schema_errs
            })
        
        # Validate constraints
        constraint_errs = validate_constraints(record, constraints)
        if constraint_errs:
            constraint_errors.append({
                "record_index": i,
                "errors": constraint_errs
            })
        
        # Record is valid if no errors
        if not schema_errs and not constraint_errs:
            valid_records += 1
    
    # Build validation report
    report = {
        "total_records": total_records,
        "valid_records": valid_records,
        "invalid_records": total_records - valid_records,
        "validity_rate": round((valid_records / total_records * 100), 2) if total_records > 0 else 0,
        "schema_errors": schema_errors,
        "constraint_errors": constraint_errors,
        "total_schema_errors": len(schema_errors),
        "total_constraint_errors": len(constraint_errors),
        "is_valid": len(schema_errors) == 0 and len(constraint_errors) == 0
    }
    
    return report

