"""
Schema-Based Generator Module

This module generates synthetic data based on an inferred schema (blueprint)
from the profiler. It can work with any schema, not just hardcoded patient records.
"""

from faker import Faker
from datetime import datetime, timedelta, date
from typing import Dict, List, Any, Optional
import uuid
from dateutil.relativedelta import relativedelta
import random

# Create a Faker instance
fake = Faker('en_US')


def calculate_age(birth_date: datetime) -> int:
    """Calculate age in years from a birth date."""
    today = datetime.now()
    age_delta = relativedelta(today, birth_date)
    return age_delta.years


def format_phone_number() -> str:
    """Generate a phone number in consistent format: XXX-XXX-XXXX"""
    area_code = fake.random_int(min=200, max=999)
    exchange = fake.random_int(min=200, max=999)
    number = fake.random_int(min=0, max=9999)
    return f"{area_code:03d}-{exchange:03d}-{number:04d}"


def generate_value_for_column(col_name: str, col_info: Dict[str, Any], 
                              existing_values: Optional[List] = None) -> Any:
    """
    Generate a synthetic value for a column based on its schema information.
    
    Args:
        col_name: Name of the column
        col_info: Schema information for this column (from profiler)
        existing_values: Optional list of existing values (for categorical)
        
    Returns:
        Generated value matching the column type
    """
    col_type = col_info.get("type", "string")
    
    if col_type == "uuid":
        return str(uuid.uuid4())
    
    elif col_type == "date":
        # Generate a date in the past (last 10 years)
        days_ago = fake.random_int(min=1, max=3650)
        gen_date = date.today() - timedelta(days=days_ago)
        return gen_date.strftime("%Y-%m-%d")
    
    elif col_type == "integer":
        min_val = col_info.get("min", 0)
        max_val = col_info.get("max", 100)
        return fake.random_int(min=min_val, max=max_val)
    
    elif col_type == "float":
        min_val = col_info.get("min", 0.0)
        max_val = col_info.get("max", 100.0)
        return round(fake.random.uniform(min_val, max_val), 2)
    
    elif col_type == "boolean":
        return fake.boolean()
    
    elif col_type == "categorical":
        categories = col_info.get("categories", [])
        if categories:
            return fake.random_element(elements=categories)
        else:
            return fake.word()
    
    elif col_type == "string":
        # Check column name for hints
        col_lower = col_name.lower()
        
        if "email" in col_lower:
            return fake.email()
        elif "phone" in col_lower or "tel" in col_lower:
            return format_phone_number()
        elif "name" in col_lower:
            if "first" in col_lower:
                return fake.first_name()
            elif "last" in col_lower:
                return fake.last_name()
            else:
                return fake.name()
        elif "address" in col_lower:
            return fake.address()
        elif "city" in col_lower:
            return fake.city()
        elif "state" in col_lower:
            return fake.state()
        elif "zip" in col_lower or "postal" in col_lower:
            return fake.zipcode()
        elif "country" in col_lower:
            return fake.country()
        else:
            # Generic string
            avg_length = col_info.get("avg_length", 10)
            return fake.text(max_nb_chars=max(int(avg_length), 5))[:int(avg_length)]
    
    else:
        # Default: return a string
        return fake.word()


def apply_constraints(record: Dict[str, Any], constraints: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Apply rule-based constraints to a generated record.
    
    This ensures generated data follows logical rules like:
    - discharge_date > admit_date
    - age matches date_of_birth
    
    Args:
        record: The generated record
        constraints: List of constraint definitions
        
    Returns:
        Record with constraints applied
    """
    for constraint in constraints:
        constraint_type = constraint.get("type")
        
        if constraint_type == "date_ordering":
            earlier_col = constraint.get("earlier_column")
            later_col = constraint.get("later_column")
            
            if earlier_col in record and later_col in record:
                try:
                    earlier_date = datetime.strptime(record[earlier_col], "%Y-%m-%d").date()
                    # Ensure later_date is after earlier_date
                    stay_duration = fake.random_int(min=1, max=14)
                    later_date = earlier_date + timedelta(days=stay_duration)
                    
                    # Make sure it's not in the future
                    if later_date > date.today():
                        later_date = date.today()
                    
                    record[later_col] = later_date.strftime("%Y-%m-%d")
                except (ValueError, TypeError):
                    pass
        
        elif constraint_type == "age_birth_consistency":
            age_col = constraint.get("age_column")
            birth_col = constraint.get("birth_column")
            
            if birth_col in record and age_col in record:
                try:
                    birth_date = datetime.strptime(record[birth_col], "%Y-%m-%d")
                    calculated_age = calculate_age(birth_date)
                    record[age_col] = calculated_age
                except (ValueError, TypeError):
                    pass
    
    return record


def generate_record_from_schema(schema: Dict[str, Any], 
                                constraints: List[Dict[str, Any]] = None,
                                marginals: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Generate a single synthetic record based on an inferred schema.
    
    Args:
        schema: Schema blueprint from profiler (dict of column_name -> type_info)
        constraints: Optional list of constraints to apply
        marginals: Optional marginal distributions for better realism
        
    Returns:
        A single generated record as a dictionary
    """
    if constraints is None:
        constraints = []
    
    record = {}
    
    # Generate value for each column in the schema
    for col_name, col_info in schema.items():
        # Use marginal distribution if available for better realism
        if marginals and col_name in marginals:
            marginal = marginals[col_name]
            if "distribution" in marginal:
                # Use weighted random selection based on original distribution
                dist = marginal["distribution"]
                weights = list(dist.values())
                values = list(dist.keys())
                record[col_name] = random.choices(values, weights=weights)[0]
            else:
                record[col_name] = generate_value_for_column(col_name, col_info)
        else:
            record[col_name] = generate_value_for_column(col_name, col_info)
    
    # Apply constraints to ensure logical correctness
    record = apply_constraints(record, constraints)
    
    return record


def generate_from_blueprint(blueprint: Dict[str, Any], 
                           count: int = 1000,
                           constraints: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """
    Generate multiple synthetic records from a blueprint.
    
    Args:
        blueprint: Complete blueprint from profiler (includes schema, marginals, etc.)
        count: Number of records to generate
        constraints: Optional additional constraints
        
    Returns:
        List of generated records
    """
    schema = blueprint.get("schema", {})
    marginals = blueprint.get("marginals", {})
    relationships = blueprint.get("relationships", {})
    
    # Extract constraints from relationships
    auto_constraints = []
    
    # Date ordering constraints
    for date_pair in relationships.get("date_pairs", []):
        auto_constraints.append({
            "type": "date_ordering",
            "earlier_column": date_pair.get("earlier"),
            "later_column": date_pair.get("later")
        })
    
    # Age-birth consistency constraints
    for constraint in relationships.get("potential_constraints", []):
        if constraint.get("type") == "age_birth_consistency":
            auto_constraints.append({
                "type": "age_birth_consistency",
                "age_column": constraint.get("age_column"),
                "birth_column": constraint.get("birth_column")
            })
    
    # Merge with user-provided constraints
    all_constraints = auto_constraints + (constraints or [])
    
    # Generate records
    records = []
    used_uuids = set()
    
    for i in range(count):
        record = generate_record_from_schema(schema, all_constraints, marginals)
        
        # Ensure UUID uniqueness
        for col_name, col_info in schema.items():
            if col_info.get("type") == "uuid":
                while record[col_name] in used_uuids:
                    record[col_name] = str(uuid.uuid4())
                used_uuids.add(record[col_name])
        
        records.append(record)
    
    return records

