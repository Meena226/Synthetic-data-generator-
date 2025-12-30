"""
Encounter Data Generator Module

This module generates synthetic healthcare encounter records in the exact format:
- encounters array with nested patient, account, encounter objects
- codingStatus, docs, autocodes, cdicodes, codercodes, finalcodes
- nlpQueries, payer, quality, reviews, queryInfo arrays
"""

from faker import Faker
from datetime import datetime, timedelta, date
from typing import Dict, List, Any, Tuple
import uuid
from dateutil.relativedelta import relativedelta
import random

# Create a Faker instance
fake = Faker('en_US')


def generate_uuid() -> str:
    """Generate a unique UUID string."""
    return str(uuid.uuid4())


def generate_identifier(system_prefix: str = "2.16.840.1.113883.3.21.3267747409") -> Dict[str, str]:
    """Generate an identifier object with system and value."""
    return {
        "system": f"urn:oid:{system_prefix}.{fake.random_int(min=1, max=9)}.{fake.random_int(min=1, max=9)}",
        "value": str(fake.random_int(min=10000, max=99999))
    }


def generate_date_time_string(days_ago: int = 0, include_time: bool = True) -> str:
    """Generate a datetime string in ISO format."""
    target_date = datetime.now() - timedelta(days=days_ago)
    if include_time:
        return target_date.strftime("%Y-%m-%dT%H:%M:%S.000000+00:00")
    else:
        return target_date.strftime("%Y-%m-%dT%H:%M")


def calculate_age(birth_date_obj: datetime) -> int:
    """Calculate age in years from birth date."""
    today = datetime.now()
    age_delta = relativedelta(today, birth_date_obj)
    return age_delta.years


def generate_patient() -> Tuple[Dict[str, Any], int]:
    """
    Generate a patient object and return it with calculated age.
    
    Returns:
        Tuple of (patient_dict, age_in_years)
    """
    # Generate birth date (can be any age, including pediatric)
    years_ago = fake.random_int(min=0, max=90)
    birth_date_obj = datetime.now() - relativedelta(years=years_ago)
    birth_date_obj = birth_date_obj - timedelta(days=fake.random_int(min=0, max=364))
    
    # Calculate age from birth date (not randomly generated)
    age = calculate_age(birth_date_obj)
    
    patient_dict = {
        "id": generate_uuid(),
        "identifier": generate_identifier("2.16.840.1.113883.3.21.3267747409.9.2"),
        "lastKnownPatientFirstname": fake.first_name(),
        "lastKnownPatientLastname": fake.last_name(),
        "dateOfBirth": birth_date_obj.strftime("%Y-%m-%d"),
        "age": age  # FIX 5: Age field MUST exist and be derived from dateOfBirth
    }
    
    return patient_dict, age


def generate_account() -> Dict[str, Any]:
    """Generate an account object."""
    return {
        "id": generate_uuid(),
        "identifier": generate_identifier("2.16.840.1.113883.3.21.3267747409.9.13")
    }


def generate_encounter(patient_age: int, admit_date_str: str, discharge_date_str: str) -> Dict[str, Any]:
    """
    Generate an encounter object with dates in the past.
    
    Args:
        patient_age: Patient's age in years (for service consistency)
        admit_date_str: Admit date string
        discharge_date_str: Discharge date string
    """
    ### FIX 1: AGE ↔ ADMIT SERVICE CONSISTENCY ###
    # Rule: If age >= 18: admitService MUST NOT be "PEDIATRICS"
    # Rule: If age < 18: admitService MUST be "PEDIATRICS"
    if patient_age >= 18:
        # Adult services only (exclude PEDIATRICS)
        services = ["SURGERY", "CARDIOLOGY", "NEUROLOGY", "ONCOLOGY", "ORTHOPEDICS"]
    else:
        # Pediatric patients must have PEDIATRICS service
        services = ["PEDIATRICS"]
    
    # Discharge service can be any service (not restricted)
    all_services = ["SURGERY", "CARDIOLOGY", "NEUROLOGY", "ONCOLOGY", "ORTHOPEDICS", "PEDIATRICS"]
    
    ### FIX 2: VISIT TYPE ↔ PATIENT TYPE CONSISTENCY ###
    # Rule: visitTypeDescription = "Inpatient" → patientTypeDescription ∈ ["Inpatient", "Observation"]
    # Rule: visitTypeDescription = "Emergency" → patientTypeDescription ∈ ["Emergency", "Observation"]
    # Rule: visitTypeDescription = "Ambulatory" → patientTypeDescription = "Outpatient"
    
    # First choose visit type
    visit_type = fake.random_element(elements=["Inpatient", "Emergency", "Ambulatory", "Outpatient", "Observation"])
    
    # Then choose patient type based on visit type
    if visit_type == "Inpatient":
        patient_type = fake.random_element(elements=["Inpatient", "Observation"])
    elif visit_type == "Emergency":
        patient_type = fake.random_element(elements=["Emergency", "Observation"])
    elif visit_type == "Ambulatory":
        patient_type = "Outpatient"
    else:
        # For "Outpatient" or "Observation" visit types, use matching patient type
        patient_type = visit_type
    
    financial_classes = ["Part B Medicare", "Part A Medicare", "Commercial", "Medicaid", "Self Pay"]
    discharge_statuses = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10"]
    
    return {
        "id": generate_uuid(),
        "identifier": generate_identifier("2.16.840.1.113883.3.21.3267747409.9.3"),
        "dischargeStatus": fake.random_element(elements=discharge_statuses),
        "totalCharges": str(round(fake.random.uniform(10000.0, 500000.0), 2)),
        "visitTypeDescription": visit_type,
        "facilityId": fake.random_element(elements=["fac", "fac1", "fac2", "main", "satellite"]),
        "facilityName": fake.random_element(elements=["Facility", "Main Hospital", "Regional Medical Center", "Community Hospital"]),
        "patientTypeDescription": patient_type,
        "admitService": fake.random_element(elements=services),
        "dischargeService": fake.random_element(elements=all_services),
        "financialClassDescription": fake.random_element(elements=financial_classes),
        "admitDate": admit_date_str,
        "dischargeDate": discharge_date_str
    }


def generate_coding_status(admit_date: str, discharge_date: str) -> List[Dict[str, str]]:
    """Generate coding status array."""
    statuses = ["Coded", "Hold", "Pending", "In Progress", "Complete"]
    return [
        {
            "statusDate": discharge_date,
            "codingStatus": fake.random_element(elements=statuses)
        },
        {
            "statusDate": admit_date,
            "codingStatus": fake.random_element(elements=statuses)
        }
    ]


def generate_docs(admit_date: str) -> List[Dict[str, Any]]:
    """Generate docs array."""
    doc_types = [
        {"system": "urn:oid:2.16.840.1.113883.6.1", "code": "18842-5", "display": "Discharge summary"},
        {"system": "urn:oid:2.16.840.1.113883.6.1", "code": "34117-2", "display": "History and physical"},
        {"system": "urn:oid:2.16.840.1.113883.6.1", "code": "11506-3", "display": "Progress note"},
        {"system": "urn:oid:2.16.840.1.113883.6.1", "code": "51848-0", "display": "Operative note"}
    ]
    
    num_docs = fake.random_int(min=1, max=3)
    docs = []
    
    for _ in range(num_docs):
        days_offset = fake.random_int(min=0, max=30)
        doc_date = datetime.now() - timedelta(days=days_offset)
        
        docs.append({
            "id": generate_uuid(),
            "identifier": generate_identifier("2.16.840.1.113883.3.21.3267747409.1.1"),
            "importDate": doc_date.strftime("%Y-%m-%dT%H:%M:%S.095454195+00:00"),
            "dateOfService": doc_date.strftime("%Y-%m-%dT%H:%M:%S.095454195+00:00"),
            "authors": [
                {
                    "firstName": fake.first_name(),
                    "lastName": fake.last_name(),
                    "officialIdentifier": generate_identifier("2.16.840.1.113883.3.21.70615055389.9.62748288639.4")
                }
            ],
            "type": [fake.random_element(elements=doc_types)]
        })
    
    return docs


def generate_drg() -> Dict[str, str]:
    """Generate a DRG object."""
    drg_codes = ["305", "306", "307", "308", "309", "310", "311", "312"]
    return {
        "type": "MSDRG",
        "drg": fake.random_element(elements=drg_codes),
        "weight": str(round(fake.random.uniform(0.5, 3.0), 4)),
        "alos": str(round(fake.random.uniform(1.0, 10.0), 1)),
        "glos": str(round(fake.random.uniform(1.0, 8.0), 1)),
        "soi": "",
        "rom": "",
        "mdc": "",
        "totalReimbursementAmount": str(round(fake.random.uniform(3000.0, 15000.0), 2))
    }


def generate_dx_codes(count: int = 2) -> List[Dict[str, Any]]:
    """
    Generate diagnosis codes.
    
    ### FIX 3: NO DUPLICATE DIAGNOSIS CODES ###
    Rule: diagnosisCode values must be UNIQUE within a list
    Rule: codeSequence must be sequential starting from 1
    """
    # Common ICD-10 codes (expanded list to ensure uniqueness)
    dx_codes_list = ["I10", "E7209", "I50.9", "E11.9", "J44.1", "N18.6", "I25.10", "M79.3", 
                     "I20.9", "E78.5", "N39.0", "K59.00", "M25.561", "G93.1", "R50.9"]
    
    # Ensure we don't request more codes than available
    if count > len(dx_codes_list):
        count = len(dx_codes_list)
    
    # Select unique codes (no duplicates)
    selected_codes = random.sample(dx_codes_list, count)
    
    dx_codes = []
    for i, code in enumerate(selected_codes):
        dx_codes.append({
            "diagnosisCode": code,
            "codeSequence": str(i + 1),  # Sequential starting from 1
            "affectrom": False,
            "affectsoi": False,
            "poa": False,
            "affectdrg": False,
            "ishac": False,
            "ppccategory": ""
        })
    
    return dx_codes


def generate_px_codes(count: int = 2, codeset_date: datetime = None) -> List[Dict[str, Any]]:
    """
    Generate procedure codes.
    
    ### FIX 3: NO DUPLICATE PROCEDURE CODES ###
    Rule: procedureCode values must be UNIQUE within a list
    Rule: codeSequence must be sequential starting from 1
    
    Args:
        count: Number of procedure codes to generate
        codeset_date: Date to use for procedureCodeDate (if None, generates random)
    """
    px_codes_list = ["0SRD0J9", "0CTPXZZ", "0DBB0ZZ", "0W993ZZ", "0W9B3ZZ", 
                     "0DBB0ZX", "0W993ZX", "0SRD0JZ", "0CTPXZX", "0DBB0ZY"]
    
    # Ensure we don't request more codes than available
    if count > len(px_codes_list):
        count = len(px_codes_list)
    
    # Select unique codes (no duplicates)
    selected_codes = random.sample(px_codes_list, count)
    
    # Use provided codeset_date or generate one
    if codeset_date is None:
        codeset_date = datetime.now() - timedelta(days=fake.random_int(min=1, max=365))
    
    px_codes = []
    for i, code in enumerate(selected_codes):
        px_codes.append({
            "procedureCode": code,
            "procedureCodeDate": codeset_date.strftime("%Y-%m-%dT%H:%M:%S.000"),
            "codeSequence": str(i + 1),  # Sequential starting from 1
            "affectDrg": False,
            "affectRom": False,
            "affectSoi": False
        })
    
    return px_codes


def generate_codes_object(discharge_date: date) -> Dict[str, Any]:
    """
    Generate autocodes/cdicodes/codercodes/finalcodes object.
    
    ### FIX 4: CODESET DATE TEMPORAL RULE ###
    Rule: codesetDate MUST be ≤ dischargeDate + 7 days
    Rule: codesetDate MUST NOT be months after discharge
    This ensures codes are assigned within a reasonable time after discharge.
    
    Args:
        discharge_date: The encounter discharge date (date object)
    """
    # Calculate maximum codeset date: discharge date + 7 days
    max_codeset_date = discharge_date + timedelta(days=7)
    
    # Ensure max_codeset_date is not in the future
    today = date.today()
    if max_codeset_date > today:
        max_codeset_date = today
    
    # Generate codeset date between discharge date and max_codeset_date
    # This ensures codesetDate is within 7 days of discharge
    days_after_discharge = fake.random_int(min=0, max=min(7, (max_codeset_date - discharge_date).days))
    codeset_date_obj = discharge_date + timedelta(days=days_after_discharge)
    
    # Convert to datetime for formatting
    codeset_datetime = datetime.combine(codeset_date_obj, datetime.min.time())
    
    return {
        "codesetDate": codeset_datetime.strftime("%Y-%m-%dT%H:%M:%S.000"),
        "drg": [generate_drg()],
        "dxCodes": generate_dx_codes(count=fake.random_int(min=1, max=5)),
        "pxCodes": generate_px_codes(count=fake.random_int(min=1, max=4), codeset_date=codeset_datetime)
    }


def generate_nlp_queries() -> List[Dict[str, Any]]:
    """Generate NLP queries array."""
    queries = [
        "Diabetes Mellitus",
        "Acute Coronary Syndrome",
        "Hypertension",
        "Chronic Kidney Disease",
        "Heart Failure",
        "Pneumonia",
        "Sepsis",
        "Stroke"
    ]
    
    query_definitions = {
        "Diabetes Mellitus": "Diabetes Mellitus",
        "Acute Coronary Syndrome": "Myocardial Ischemia/Infarction",
        "Hypertension": "Hypertension",
        "Chronic Kidney Disease": "Chronic Kidney Disease",
        "Heart Failure": "Heart Failure"
    }
    
    statuses = ["Unreviewed", "Withdrawn", "Reviewed", "Pending"]
    query_types = ["Concurrent", "Retrospective", "Prospective"]
    
    num_queries = fake.random_int(min=1, max=4)
    nlp_queries = []
    
    for _ in range(num_queries):
        query_text = fake.random_element(elements=queries)
        nlp_queries.append({
            "query": query_text,
            "queryDefinitionDescription": query_definitions.get(query_text, query_text),
            "queryStatus": fake.random_element(elements=statuses),
            "queryCategoryKey": str(fake.random_int(min=1, max=10)),
            "queryType": fake.random_element(elements=query_types),
            "dateCreated": generate_date_time_string(days_ago=fake.random_int(min=1, max=365)),
            "isReviewed": False
        })
    
    return nlp_queries


def generate_payer() -> List[Dict[str, str]]:
    """Generate payer array."""
    payer_names = ["Medicare", "Medicaid", "Blue Cross", "Aetna", "UnitedHealth", "Cigna"]
    return [
        {
            "payerName": fake.random_element(elements=payer_names),
            "payerIdentificationNumber": str(fake.random_int(min=1000, max=9999))
        }
    ]


def generate_quality() -> List[Dict[str, Any]]:
    """Generate quality array."""
    measures = ["PSI", "HAC", "HQI", "MORT"]
    indicators = [
        "PSI 8 In Hospital Fall with Hip Fracture Rate",
        "PSI 12 Perioperative Pulmonary Embolism",
        "HAC 1 Central Line Associated Bloodstream Infection",
        "HQI 1 Mortality Rate"
    ]
    statuses = ["Not Reviewed", "Reviewed", "Pending", "Resolved"]
    
    num_quality = fake.random_int(min=0, max=2)
    quality_items = []
    
    for _ in range(num_quality):
        quality_items.append({
            "dateCreated": generate_date_time_string(days_ago=fake.random_int(min=1, max=365)),
            "wasAvoidedDate": generate_date_time_string(days_ago=fake.random_int(min=1, max=200)),
            "measureDescription": fake.random_element(elements=measures),
            "qualityMeasureReviewStatusDesc": fake.random_element(elements=statuses),
            "indicatorDescription": fake.random_element(elements=indicators)
        })
    
    return quality_items


def generate_reviews() -> List[Dict[str, Any]]:
    """Generate reviews array."""
    user_roles = ["CDI", "Coder", "Physician", "Nurse", "Quality"]
    review_types = ["Initial Review", "Follow-up Review", "Final Review", "Peer Review"]
    
    num_reviews = fake.random_int(min=1, max=3)
    reviews = []
    
    for _ in range(num_reviews):
        review_date = generate_date_time_string(days_ago=fake.random_int(min=1, max=365))
        reviews.append({
            "startTimeDate": review_date,
            "endTimeDate": review_date,
            "userRole": fake.random_element(elements=user_roles),
            "reviewTypeKeyDesc": fake.random_element(elements=review_types)
        })
    
    return reviews


def generate_query_info() -> List[Dict[str, Any]]:
    """Generate queryInfo array."""
    templates = [
        "Asthma Specificity",
        "Epilepsy and Recurrent Seizures Specificity",
        "Diabetes Specificity",
        "Hypertension Specificity",
        "Heart Failure Specificity"
    ]
    response_types = ["Agreed", "Disagreed", "Pending", "Clarified"]
    comm_types = ["3M Provider Communication", "Physician Query", "Clinical Validation"]
    
    num_queries = fake.random_int(min=1, max=3)
    query_infos = []
    
    for _ in range(num_queries):
        comm_date = generate_date_time_string(days_ago=fake.random_int(min=1, max=365))
        query_infos.append({
            "communicationDate": comm_date,
            "responseDate": comm_date,
            "documentTemplateShortDescription": fake.random_element(elements=templates),
            "responsetype": fake.random_element(elements=response_types),
            "isClinicalValidation": fake.boolean(),
            "communicationTypeQueryDescription": fake.random_element(elements=comm_types),
            "createdFromAutosuggest": False
        })
    
    return query_infos


### FINAL NORMALIZATION STEP ###

def parse_datetime_string(dt_str: str) -> datetime:
    """Parse datetime string to datetime object."""
    # Handle various formats
    formats = [
        "%Y-%m-%dT%H:%M:%S.000000+00:00",
        "%Y-%m-%dT%H:%M:%S.000",
        "%Y-%m-%dT%H:%M:%S.095454195+00:00",
        "%Y-%m-%dT%H:%M"
    ]
    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    # Fallback: try to parse as date
    try:
        return datetime.strptime(dt_str[:10], "%Y-%m-%d")
    except:
        return datetime.now()


def normalize_date_in_range(date_str: str, min_date: datetime, max_date: datetime) -> str:
    """
    Normalize a date string to be within [min_date, max_date] range.
    
    Rule: All secondary dates must be >= admitDate and <= dischargeDate + 30 days
    """
    dt = parse_datetime_string(date_str)
    
    # Enforce lower bound: must be >= admitDate
    if dt < min_date:
        dt = min_date
    
    # Enforce upper bound: must be <= dischargeDate + 30 days
    if dt > max_date:
        dt = max_date
    
    # Return in original format (try to preserve format)
    if ".000000+00:00" in date_str or ".095454195+00:00" in date_str:
        return dt.strftime("%Y-%m-%dT%H:%M:%S.000000+00:00")
    elif ".000" in date_str:
        return dt.strftime("%Y-%m-%dT%H:%M:%S.000")
    else:
        return dt.strftime("%Y-%m-%dT%H:%M")


### FINAL ABSOLUTE LOGIC LOCK ###

def normalize_encounter(encounter: Dict[str, Any]) -> Dict[str, Any]:
    """
    Final normalization step that enforces ALL business rules.
    
    This function is the FINAL LOGIC LOCK - it ensures no invalid data can be returned.
    All rules are enforced with explicit if/else logic and override incorrect values.
    """
    # Extract source of truth dates
    admit_date_str = encounter["encounter"]["admitDate"]
    discharge_date_str = encounter["encounter"]["dischargeDate"]
    
    admit_dt = parse_datetime_string(admit_date_str)
    discharge_dt = parse_datetime_string(discharge_date_str)
    max_date = discharge_dt + timedelta(days=30)  # Upper bound: discharge + 30 days
    
    # Extract patient age from patient object
    patient_age = encounter["patient"].get("age")
    if patient_age is None:
        # Calculate age from dateOfBirth if missing
        dob_str = encounter["patient"]["dateOfBirth"]
        dob_dt = datetime.strptime(dob_str, "%Y-%m-%d")
        patient_age = calculate_age(dob_dt)
        encounter["patient"]["age"] = patient_age
    
    ### RULE 1 — PEDIATRICS SERVICE (STRICT) ###
    # Rule: age < 18 → PEDIATRICS, age >= 18 → NOT PEDIATRICS
    # No exceptions. No randomness.
    if patient_age < 18:
        # Pediatric patient: MUST have PEDIATRICS service
        encounter["encounter"]["admitService"] = "PEDIATRICS"
        encounter["encounter"]["dischargeService"] = "PEDIATRICS"
    else:
        # Adult patient: MUST NOT have PEDIATRICS service
        if encounter["encounter"]["admitService"] == "PEDIATRICS":
            # Force correct to non-pediatric service
            adult_services = ["SURGERY", "CARDIOLOGY", "NEUROLOGY", "ONCOLOGY", "ORTHOPEDICS"]
            encounter["encounter"]["admitService"] = fake.random_element(elements=adult_services)
        if encounter["encounter"]["dischargeService"] == "PEDIATRICS":
            adult_services = ["SURGERY", "CARDIOLOGY", "NEUROLOGY", "ONCOLOGY", "ORTHOPEDICS"]
            encounter["encounter"]["dischargeService"] = fake.random_element(elements=adult_services)
    
    ### RULE 2 — VISIT TYPE ↔ PATIENT TYPE (NO FALLBACKS) ###
    # Rule: Enforce allowed mappings only, force-correct invalid combinations
    visit_type = encounter["encounter"]["visitTypeDescription"]
    patient_type = encounter["encounter"]["patientTypeDescription"]
    
    # Define allowed mappings explicitly
    if visit_type == "Emergency":
        if patient_type not in ["Emergency", "Observation"]:
            encounter["encounter"]["patientTypeDescription"] = fake.random_element(elements=["Emergency", "Observation"])
    elif visit_type == "Inpatient":
        ### RULE 3 — INPATIENT STRICTNESS ###
        # Rule: If visitTypeDescription == "Inpatient", patientTypeDescription MUST be "Inpatient"
        # NEVER Observation - force-correct if invalid
        encounter["encounter"]["patientTypeDescription"] = "Inpatient"
    elif visit_type == "Observation":
        encounter["encounter"]["patientTypeDescription"] = "Observation"
    elif visit_type == "Ambulatory":
        encounter["encounter"]["patientTypeDescription"] = "Outpatient"
    elif visit_type == "Outpatient":
        encounter["encounter"]["patientTypeDescription"] = "Outpatient"
    else:
        # Unknown visit type: set to safe default
        encounter["encounter"]["visitTypeDescription"] = "Inpatient"
        encounter["encounter"]["patientTypeDescription"] = "Inpatient"
    
    ### RULE 4 — SERVICE CHANGE CONTROL ###
    # Rule: If admitService != dischargeService, length of stay MUST be >= 3 days
    # Otherwise set dischargeService = admitService
    admit_service = encounter["encounter"]["admitService"]
    discharge_service = encounter["encounter"]["dischargeService"]
    visit_type = encounter["encounter"]["visitTypeDescription"]
    
    ### RULE 2 — SERVICE CHANGE STRICTNESS ###
    # Rule: If visitTypeDescription IN ["Outpatient", "Ambulatory", "Observation"]:
    # - enforce admitService == dischargeService
    # Only Inpatient encounters may change service
    if visit_type in ["Outpatient", "Ambulatory", "Observation"]:
        # Non-inpatient encounters cannot change service
        encounter["encounter"]["dischargeService"] = admit_service
    elif admit_service != discharge_service:
        # For Inpatient: If services differ, length of stay MUST be >= 3 days
        length_of_stay = (discharge_dt - admit_dt).days
        
        # If length of stay < 3 days, services cannot change
        if length_of_stay < 3:
            encounter["encounter"]["dischargeService"] = admit_service
    
    ### RULE 3 — SECONDARY DATES (TIMELINE SAFETY) ###
    # Rule: All secondary dates must be >= admitDate and <= dischargeDate + 30 days
    # NO date may be generated independently - all derived from admit/discharge
    
    ### RULE 1 — DOCUMENT DATE BOUNDARY ###
    # Rule: For every document:
    # - importDate MUST be >= encounter.admitDate
    # - importDate MUST be <= encounter.dischargeDate (not dischargeDate + 30 days)
    # - dateOfService MUST be within admitDate and dischargeDate
    # Force-correct violations
    for doc in encounter.get("docs", []):
        if "importDate" in doc:
            doc_dt = parse_datetime_string(doc["importDate"])
            # Clamp to range: [admitDate, dischargeDate] (strict boundary)
            if doc_dt < admit_dt:
                doc_dt = admit_dt
            elif doc_dt > discharge_dt:
                doc_dt = discharge_dt  # Must be <= dischargeDate
            doc["importDate"] = doc_dt.strftime("%Y-%m-%dT%H:%M:%S.095454195+00:00")
        
        if "dateOfService" in doc:
            doc_dt = parse_datetime_string(doc["dateOfService"])
            # Clamp to range: [admitDate, dischargeDate] (strict boundary)
            if doc_dt < admit_dt:
                doc_dt = admit_dt
            elif doc_dt > discharge_dt:
                doc_dt = discharge_dt  # Must be <= dischargeDate
            doc["dateOfService"] = doc_dt.strftime("%Y-%m-%dT%H:%M:%S.095454195+00:00")
    
    # Normalize codingStatus dates
    for status in encounter.get("codingStatus", []):
        if "statusDate" in status:
            status["statusDate"] = normalize_date_in_range(status["statusDate"], admit_dt, max_date)
    
    # Normalize reviews dates
    for review in encounter.get("reviews", []):
        if "startTimeDate" in review:
            review["startTimeDate"] = normalize_date_in_range(review["startTimeDate"], admit_dt, max_date)
        if "endTimeDate" in review:
            review["endTimeDate"] = normalize_date_in_range(review["endTimeDate"], admit_dt, max_date)
    
    # Normalize queryInfo dates
    for query in encounter.get("queryInfo", []):
        if "communicationDate" in query:
            query["communicationDate"] = normalize_date_in_range(query["communicationDate"], admit_dt, max_date)
        if "responseDate" in query:
            query["responseDate"] = normalize_date_in_range(query["responseDate"], admit_dt, max_date)
    
    # Normalize nlpQueries dates
    for nlp_query in encounter.get("nlpQueries", []):
        if "dateCreated" in nlp_query:
            nlp_query["dateCreated"] = normalize_date_in_range(nlp_query["dateCreated"], admit_dt, max_date)
    
    ### RULE 3 — NLP QUERY DEDUPLICATION ###
    # Rule: Same queryDefinitionDescription may appear ONLY ONCE in nlpQueries
    # If duplicates exist, keep ONE using status priority:
    # Reviewed > Pending > Unreviewed > Withdrawn
    # Remove the rest
    if "nlpQueries" in encounter and len(encounter["nlpQueries"]) > 0:
        query_status_priority = {
            "Reviewed": 4,
            "Pending": 3,
            "Unreviewed": 2,
            "Withdrawn": 1
        }
        
        # Group queries by queryDefinitionDescription (not query text)
        query_map = {}
        for nlp_query in encounter["nlpQueries"]:
            query_def = nlp_query.get("queryDefinitionDescription", "")
            if query_def not in query_map:
                query_map[query_def] = []
            query_map[query_def].append(nlp_query)
        
        # For each queryDefinitionDescription, keep only the one with highest priority status
        deduplicated_queries = []
        for query_def, queries in query_map.items():
            # Sort by status priority (highest first)
            queries.sort(key=lambda q: query_status_priority.get(q.get("queryStatus", "Unreviewed"), 0), reverse=True)
            # Keep only the first (highest priority)
            deduplicated_queries.append(queries[0])
        
        encounter["nlpQueries"] = deduplicated_queries
    
    # Normalize codeset dates (autocodes, cdicodes, codercodes, finalcodes)
    for code_type in ["autocodes", "cdicodes", "codercodes", "finalcodes"]:
        if code_type in encounter and "codesetDate" in encounter[code_type]:
            encounter[code_type]["codesetDate"] = normalize_date_in_range(
                encounter[code_type]["codesetDate"], 
                admit_dt, 
                max_date
            )
    
    ### RULE 2 — CODES WORKFLOW ORDER (MANDATORY) ###
    # Rule: Enforce strict ordering:
    # autocodes.codesetDate <= cdicodes.codesetDate <= codercodes.codesetDate <= finalcodes.codesetDate
    # If violated, shift later stages forward in time while preserving relative gaps
    code_types_ordered = ["autocodes", "cdicodes", "codercodes", "finalcodes"]
    code_dates = []
    
    # Extract all codeset dates
    for code_type in code_types_ordered:
        if code_type in encounter and "codesetDate" in encounter[code_type]:
            code_dt = parse_datetime_string(encounter[code_type]["codesetDate"])
            code_dates.append((code_type, code_dt))
        else:
            code_dates.append((code_type, None))
    
    # Enforce ordering: each date must be >= previous date
    for i in range(1, len(code_dates)):
        prev_type, prev_dt = code_dates[i - 1]
        curr_type, curr_dt = code_dates[i]
        
        if prev_dt is not None and curr_dt is not None:
            if curr_dt < prev_dt:
                # Violation: shift current date forward
                # Preserve relative gap: if gap was negative, make it at least 1 day
                gap = (curr_dt - prev_dt).days
                if gap < 0:
                    # Shift forward to maintain at least 1 day gap
                    curr_dt = prev_dt + timedelta(days=1)
                    # Update the encounter
                    encounter[curr_type]["codesetDate"] = curr_dt.strftime("%Y-%m-%dT%H:%M:%S.000")
                    code_dates[i] = (curr_type, curr_dt)
    
    ### RULE 1 — QUALITY DATE CAUSALITY (HARD STOP) ###
    # Rule: For every quality record, wasAvoidedDate MUST be >= dateCreated
    # If violated: wasAvoidedDate = dateCreated + random(7-180 days)
    for quality_item in encounter.get("quality", []):
        if "dateCreated" in quality_item and "wasAvoidedDate" in quality_item:
            date_created_dt = parse_datetime_string(quality_item["dateCreated"])
            was_avoided_dt = parse_datetime_string(quality_item["wasAvoidedDate"])
            
            # If wasAvoidedDate < dateCreated, fix it
            if was_avoided_dt < date_created_dt:
                # Set wasAvoidedDate = dateCreated + random(7-180 days)
                days_offset = fake.random_int(min=7, max=180)
                was_avoided_dt = date_created_dt + timedelta(days=days_offset)
                # Ensure it doesn't exceed max_date
                if was_avoided_dt > max_date:
                    was_avoided_dt = max_date
                quality_item["wasAvoidedDate"] = was_avoided_dt.strftime("%Y-%m-%dT%H:%M:%S.000")
    
    ### RULE 2 — CODING STATUS TIMELINE ###
    # Rule: For codingStatus array:
    # - Sort by statusDate ascending
    # - Remove duplicate statuses
    # - Enforce logical order: Pending → In Progress → Hold (optional) → Coded/Complete
    if "codingStatus" in encounter and len(encounter["codingStatus"]) > 0:
        # Sort by statusDate ascending
        coding_statuses = encounter["codingStatus"]
        coding_statuses.sort(key=lambda s: parse_datetime_string(s.get("statusDate", "")))
        
        # Remove duplicates (same statusDate and codingStatus)
        seen = set()
        deduplicated_statuses = []
        for status in coding_statuses:
            key = (status.get("statusDate"), status.get("codingStatus"))
            if key not in seen:
                seen.add(key)
                deduplicated_statuses.append(status)
        
        # Enforce logical order: Pending → In Progress → Hold → Coded/Complete
        status_order = {
            "Pending": 1,
            "In Progress": 2,
            "Hold": 3,
            "Coded": 4,
            "Complete": 4
        }
        
        # Sort by status order priority
        deduplicated_statuses.sort(key=lambda s: status_order.get(s.get("codingStatus", "Pending"), 5))
        
        encounter["codingStatus"] = deduplicated_statuses
    
    ### RULE 3 — PEDIATRIC DIAGNOSIS FILTER ###
    # Rule: If patient.age < 18, REMOVE dxCodes containing:
    # [I20.*, I25.*, I50.*, E78.*, N18.*]
    # Replace with pediatric-appropriate codes: [R50.9, J06.9, K59.00, Z00.129]
    if patient_age < 18:
        adult_code_prefixes = ["I20", "I25", "I50", "E78", "N18"]
        pediatric_codes = ["R50.9", "J06.9", "K59.00", "Z00.129"]
        
        # Filter dxCodes in all code types
        for code_type in ["autocodes", "cdicodes", "codercodes", "finalcodes"]:
            if code_type in encounter and "dxCodes" in encounter[code_type]:
                filtered_dx_codes = []
                for dx_code in encounter[code_type]["dxCodes"]:
                    diagnosis_code = dx_code.get("diagnosisCode", "")
                    # Check if code starts with any adult prefix
                    is_adult_code = any(diagnosis_code.startswith(prefix) for prefix in adult_code_prefixes)
                    
                    if not is_adult_code:
                        # Keep non-adult codes
                        filtered_dx_codes.append(dx_code)
                
                # If we removed codes, add pediatric replacements
                removed_count = len(encounter[code_type]["dxCodes"]) - len(filtered_dx_codes)
                if removed_count > 0:
                    # Add pediatric codes to replace removed adult codes
                    for i in range(min(removed_count, len(pediatric_codes))):
                        filtered_dx_codes.append({
                            "diagnosisCode": pediatric_codes[i % len(pediatric_codes)],
                            "codeSequence": str(len(filtered_dx_codes) + 1),
                            "affectrom": False,
                            "affectsoi": False,
                            "poa": False,
                            "affectdrg": False,
                            "ishac": False,
                            "ppccategory": ""
                        })
                
                # Update codeSequence to be sequential
                for i, code in enumerate(filtered_dx_codes):
                    code["codeSequence"] = str(i + 1)
                
                encounter[code_type]["dxCodes"] = filtered_dx_codes
    
    ### RULE 4 — REVIEW ROLE UNIQUENESS ###
    # Rule: Within reviews, combination of (userRole + reviewTypeKeyDesc) must be unique
    # Remove duplicates keeping the earliest startTimeDate
    if "reviews" in encounter and len(encounter["reviews"]) > 0:
        review_map = {}
        
        # Group reviews by (userRole + reviewTypeKeyDesc)
        for review in encounter["reviews"]:
            user_role = review.get("userRole", "")
            review_type = review.get("reviewTypeKeyDesc", "")
            key = f"{user_role}|{review_type}"
            
            if key not in review_map:
                review_map[key] = []
            review_map[key].append(review)
        
        # For each unique combination, keep only the one with earliest startTimeDate
        deduplicated_reviews = []
        for key, reviews in review_map.items():
            # Sort by startTimeDate (earliest first)
            reviews.sort(key=lambda r: parse_datetime_string(r.get("startTimeDate", "")))
            # Keep only the first (earliest)
            deduplicated_reviews.append(reviews[0])
        
        encounter["reviews"] = deduplicated_reviews
    
    ### RULE 5 — AMBULATORY COMPLEXITY LIMIT ###
    # Rule: If visitTypeDescription IN ["Outpatient", "Ambulatory"]:
    # - pxCodes max length = 2
    # - drg list max length = 1
    # Trim extras deterministically
    if visit_type in ["Outpatient", "Ambulatory"]:
        # Limit pxCodes to max 2 for all code types
        for code_type in ["autocodes", "cdicodes", "codercodes", "finalcodes"]:
            if code_type in encounter and "pxCodes" in encounter[code_type]:
                px_codes = encounter[code_type]["pxCodes"]
                if len(px_codes) > 2:
                    # Trim to first 2 (deterministic)
                    encounter[code_type]["pxCodes"] = px_codes[:2]
                    # Update codeSequence to be sequential
                    for i, code in enumerate(encounter[code_type]["pxCodes"]):
                        code["codeSequence"] = str(i + 1)
            
            # Limit drg to max 1 for all code types
            if code_type in encounter and "drg" in encounter[code_type]:
                drg_list = encounter[code_type]["drg"]
                if len(drg_list) > 1:
                    # Trim to first 1 (deterministic)
                    encounter[code_type]["drg"] = drg_list[:1]
    
    ### RULE 4 — PEDIATRIC FINANCIAL CLASS ###
    # Rule: If patient.age < 18, financialClassDescription MUST NOT contain:
    # ["Medicare", "Part A", "Part B"]
    # Replace with: Medicaid or Commercial
    if patient_age < 18:
        financial_class = encounter["encounter"].get("financialClassDescription", "")
        # Check if contains Medicare-related terms
        if any(term in financial_class for term in ["Medicare", "Part A", "Part B"]):
            # Replace with pediatric-appropriate financial class
            pediatric_classes = ["Medicaid", "Commercial"]
            encounter["encounter"]["financialClassDescription"] = fake.random_element(elements=pediatric_classes)
    
    ### RULE 5 — QUERY TEMPLATE UNIQUENESS ###
    # Rule: Within queryInfo, documentTemplateShortDescription must be UNIQUE
    # If duplicates exist, keep ONE using priority:
    # Agreed > Clarified > Pending > Disagreed
    # Remove the rest
    if "queryInfo" in encounter and len(encounter["queryInfo"]) > 0:
        response_priority = {
            "Agreed": 4,
            "Clarified": 3,
            "Pending": 2,
            "Disagreed": 1
        }
        
        # Group by documentTemplateShortDescription
        template_map = {}
        for query_info in encounter["queryInfo"]:
            template = query_info.get("documentTemplateShortDescription", "")
            if template not in template_map:
                template_map[template] = []
            template_map[template].append(query_info)
        
        # For each template, keep only the one with highest priority response type
        deduplicated_queries = []
        for template, queries in template_map.items():
            # Sort by response type priority (highest first)
            queries.sort(key=lambda q: response_priority.get(q.get("responsetype", "Pending"), 0), reverse=True)
            # Keep only the first (highest priority)
            deduplicated_queries.append(queries[0])
        
        encounter["queryInfo"] = deduplicated_queries
    
    ### RULE 4 — VISIT TYPE LOS LIMIT ###
    # Rule: If visitTypeDescription IN ["Outpatient", "Ambulatory"]:
    # - dischargeDate MUST = admitDate OR admitDate + 1 day
    # If Emergency: dischargeDate ≤ admitDate + 2 days
    # Force-correct violations
    if visit_type in ["Outpatient", "Ambulatory"]:
        length_of_stay = (discharge_dt - admit_dt).days
        if length_of_stay > 1:
            # Force correct: set dischargeDate = admitDate + 1 day (or same day)
            corrected_discharge_dt = admit_dt + timedelta(days=fake.random_int(min=0, max=1))
            # Ensure it doesn't exceed today
            today = date.today()
            if corrected_discharge_dt.date() > today:
                corrected_discharge_dt = datetime.combine(today, datetime.min.time())
            encounter["encounter"]["dischargeDate"] = corrected_discharge_dt.strftime("%Y-%m-%dT%H:%M")
            # Update discharge_dt for any subsequent checks
            discharge_dt = corrected_discharge_dt
    elif visit_type == "Emergency":
        length_of_stay = (discharge_dt - admit_dt).days
        if length_of_stay > 2:
            # Force correct: set dischargeDate = admitDate + 2 days
            corrected_discharge_dt = admit_dt + timedelta(days=2)
            # Ensure it doesn't exceed today
            today = date.today()
            if corrected_discharge_dt.date() > today:
                corrected_discharge_dt = datetime.combine(today, datetime.min.time())
            encounter["encounter"]["dischargeDate"] = corrected_discharge_dt.strftime("%Y-%m-%dT%H:%M")
            # Update discharge_dt for any subsequent checks
            discharge_dt = corrected_discharge_dt
    elif visit_type == "Observation":
        length_of_stay = (discharge_dt - admit_dt).days
        if length_of_stay > 3:
            # Force correct: set dischargeDate = admitDate + 3 days
            corrected_discharge_dt = admit_dt + timedelta(days=3)
            # Ensure it doesn't exceed today
            today = date.today()
            if corrected_discharge_dt.date() > today:
                corrected_discharge_dt = datetime.combine(today, datetime.min.time())
            encounter["encounter"]["dischargeDate"] = corrected_discharge_dt.strftime("%Y-%m-%dT%H:%M")
            # Update discharge_dt for any subsequent checks
            discharge_dt = corrected_discharge_dt
    
    ### RULE 5 — REVIEW FINALITY ###
    # Rule: Within reviews, allow ONLY ONE "Final Review"
    # Priority: Coder > Physician > CDI > Nurse
    # Remove extra Final Reviews
    if "reviews" in encounter and len(encounter["reviews"]) > 0:
        final_reviews = []
        other_reviews = []
        
        # Separate Final Reviews from other reviews
        for review in encounter["reviews"]:
            if review.get("reviewTypeKeyDesc", "") == "Final Review":
                final_reviews.append(review)
            else:
                other_reviews.append(review)
        
        # If there are Final Reviews, keep only one with highest priority
        if len(final_reviews) > 0:
            role_priority = {
                "Coder": 4,
                "Physician": 3,
                "CDI": 2,
                "Nurse": 1
            }
            
            # Sort by role priority (highest first)
            final_reviews.sort(key=lambda r: role_priority.get(r.get("userRole", ""), 0), reverse=True)
            # Keep only the first (highest priority)
            other_reviews.append(final_reviews[0])
        
        encounter["reviews"] = other_reviews
    
    ### RULE 4 — AGE FIELD (FINAL CHECK) ###
    # Rule: Age MUST exist and MUST be derived from dateOfBirth
    # This is already enforced above, but double-check
    if "age" not in encounter["patient"] or encounter["patient"]["age"] is None:
        dob_str = encounter["patient"]["dateOfBirth"]
        dob_dt = datetime.strptime(dob_str, "%Y-%m-%d")
        encounter["patient"]["age"] = calculate_age(dob_dt)
    
    # Apply comprehensive clinical validation
    encounter = validate_and_correct_clinical_data(encounter)
    
    return encounter


def validate_and_correct_clinical_data(encounter: Dict[str, Any]) -> Dict[str, Any]:
    """
    Comprehensive validation and correction function for clinical data consistency.
    Enforces all temporal, logical, and clinical rules.
    """
    admit_dt = parse_datetime_string(encounter["encounter"]["admitDate"])
    discharge_dt = parse_datetime_string(encounter["encounter"]["dischargeDate"])
    patient_age = encounter["patient"].get("age", 0)
    visit_type = encounter["encounter"]["visitTypeDescription"]
    
    # 1. DATE & TIME CAUSALITY (MANDATORY)
    # Ensure admitDate <= dischargeDate
    if discharge_dt < admit_dt:
        discharge_dt = admit_dt + timedelta(days=1)
        encounter["encounter"]["dischargeDate"] = discharge_dt.strftime("%Y-%m-%dT%H:%M")
    
    # Fix document dates
    for doc in encounter.get("docs", []):
        if "dateOfService" in doc:
            doc_service_dt = parse_datetime_string(doc["dateOfService"])
            if doc_service_dt < admit_dt:
                doc_service_dt = admit_dt
            if doc_service_dt > discharge_dt:
                doc_service_dt = discharge_dt
            doc["dateOfService"] = doc_service_dt.strftime("%Y-%m-%dT%H:%M:%S.095454195+00:00")
        
        if "importDate" in doc:
            doc_import_dt = parse_datetime_string(doc["importDate"])
            doc_service_dt = parse_datetime_string(doc.get("dateOfService", doc["importDate"]))
            if doc_import_dt < doc_service_dt:
                doc_import_dt = doc_service_dt + timedelta(days=fake.random_int(min=0, max=7))
            if doc_import_dt > discharge_dt + timedelta(days=30):
                doc_import_dt = discharge_dt + timedelta(days=30)
            doc["importDate"] = doc_import_dt.strftime("%Y-%m-%dT%H:%M:%S.095454195+00:00")
    
    # Fix codingStatus dates - must be strictly increasing
    if "codingStatus" in encounter and len(encounter["codingStatus"]) > 0:
        coding_statuses = encounter["codingStatus"]
        coding_statuses.sort(key=lambda s: parse_datetime_string(s.get("statusDate", "")))
        
        # Ensure strictly increasing
        prev_date = admit_dt
        for status in coding_statuses:
            status_dt = parse_datetime_string(status["statusDate"])
            if status_dt <= prev_date:
                status_dt = prev_date + timedelta(hours=1)
            status["statusDate"] = status_dt.strftime("%Y-%m-%dT%H:%M")
            prev_date = status_dt
    
    # Fix codesetDate order
    code_types_ordered = ["autocodes", "cdicodes", "codercodes", "finalcodes"]
    prev_codeset_dt = admit_dt
    for code_type in code_types_ordered:
        if code_type in encounter and "codesetDate" in encounter[code_type]:
            codeset_dt = parse_datetime_string(encounter[code_type]["codesetDate"])
            if codeset_dt <= prev_codeset_dt:
                codeset_dt = prev_codeset_dt + timedelta(days=1)
            encounter[code_type]["codesetDate"] = codeset_dt.strftime("%Y-%m-%dT%H:%M:%S.000")
            prev_codeset_dt = codeset_dt
    
    # Fix quality dates
    for quality_item in encounter.get("quality", []):
        if "dateCreated" in quality_item and "wasAvoidedDate" in quality_item:
            date_created_dt = parse_datetime_string(quality_item["dateCreated"])
            was_avoided_dt = parse_datetime_string(quality_item["wasAvoidedDate"])
            if was_avoided_dt < date_created_dt:
                was_avoided_dt = date_created_dt + timedelta(days=fake.random_int(min=7, max=180))
            if was_avoided_dt < discharge_dt:
                was_avoided_dt = discharge_dt + timedelta(days=fake.random_int(min=1, max=30))
            quality_item["wasAvoidedDate"] = was_avoided_dt.strftime("%Y-%m-%dT%H:%M:%S.000")
    
    # Fix review dates
    for review in encounter.get("reviews", []):
        if "startTimeDate" in review and "endTimeDate" in review:
            start_dt = parse_datetime_string(review["startTimeDate"])
            end_dt = parse_datetime_string(review["endTimeDate"])
            if end_dt < start_dt:
                end_dt = start_dt + timedelta(hours=fake.random_int(min=1, max=8))
            review["endTimeDate"] = end_dt.strftime("%Y-%m-%dT%H:%M:%S.000")
    
    # 2. CODING STATUS STATE MACHINE (CRITICAL)
    if "codingStatus" in encounter and len(encounter["codingStatus"]) > 0:
        status_order = {"Pending": 1, "In Progress": 2, "Hold": 3, "Coded": 4, "Complete": 5}
        coding_statuses = encounter["codingStatus"]
        
        # Sort by date first
        coding_statuses.sort(key=lambda s: parse_datetime_string(s.get("statusDate", "")))
        
        # Enforce state machine
        valid_statuses = []
        prev_status_priority = 0
        for status in coding_statuses:
            status_name = status.get("codingStatus", "")
            status_priority = status_order.get(status_name, 99)
            
            if status_priority >= prev_status_priority:
                valid_statuses.append(status)
                prev_status_priority = status_priority
            else:
                # Skip regressions
                continue
        
        # Ensure Complete is final if present
        if valid_statuses and valid_statuses[-1].get("codingStatus") != "Complete":
            # Check if Complete exists elsewhere
            complete_exists = any(s.get("codingStatus") == "Complete" for s in valid_statuses)
            if not complete_exists and len(valid_statuses) > 0:
                # Add Complete as final status
                last_status = valid_statuses[-1]
                last_date = parse_datetime_string(last_status["statusDate"])
                valid_statuses.append({
                    "statusDate": (last_date + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
                    "codingStatus": "Complete"
                })
        
        encounter["codingStatus"] = valid_statuses
    
    # 3. REVIEW LOGIC (NON-NEGOTIABLE)
    if "reviews" in encounter and len(encounter["reviews"]) > 0:
        final_reviews = []
        other_reviews = []
        
        for review in encounter["reviews"]:
            if review.get("reviewTypeKeyDesc", "") == "Final Review":
                final_reviews.append(review)
            else:
                other_reviews.append(review)
        
        if len(final_reviews) > 0:
            role_priority = {"Coder": 5, "Physician": 4, "CDI": 3, "Quality": 2, "Nurse": 1}
            final_reviews.sort(key=lambda r: role_priority.get(r.get("userRole", ""), 0), reverse=True)
            
            # Keep highest priority, convert others
            for i, final_review in enumerate(final_reviews):
                if i == 0:
                    other_reviews.append(final_review)
                else:
                    final_review["reviewTypeKeyDesc"] = "Follow-up Review"
                    other_reviews.append(final_review)
        
        encounter["reviews"] = other_reviews
    
    # 4. QUALITY MEASURE LOGIC
    for quality_item in encounter.get("quality", []):
        if "dateCreated" in quality_item:
            date_created_dt = parse_datetime_string(quality_item["dateCreated"])
            if date_created_dt < discharge_dt:
                quality_item["dateCreated"] = (discharge_dt + timedelta(days=fake.random_int(min=1, max=30))).strftime("%Y-%m-%dT%H:%M:%S.000")
    
    # 5. ENCOUNTER TYPE REALISM
    length_of_stay = (discharge_dt - admit_dt).days
    
    if visit_type == "Inpatient":
        if length_of_stay < 2:
            discharge_dt = admit_dt + timedelta(days=2)
            encounter["encounter"]["dischargeDate"] = discharge_dt.strftime("%Y-%m-%dT%H:%M")
    elif visit_type == "Observation":
        if length_of_stay > 3:
            discharge_dt = admit_dt + timedelta(days=3)
            encounter["encounter"]["dischargeDate"] = discharge_dt.strftime("%Y-%m-%dT%H:%M")
        # Limit reviews
        if len(encounter.get("reviews", [])) > 2:
            encounter["reviews"] = encounter["reviews"][:2]
    elif visit_type in ["Outpatient", "Ambulatory"]:
        if length_of_stay > 1:
            discharge_dt = admit_dt + timedelta(days=fake.random_int(min=0, max=1))
            encounter["encounter"]["dischargeDate"] = discharge_dt.strftime("%Y-%m-%dT%H:%M")
        # Limit reviews
        if len(encounter.get("reviews", [])) > 1:
            encounter["reviews"] = encounter["reviews"][:1]
        # Limit coding transitions
        if len(encounter.get("codingStatus", [])) > 2:
            encounter["codingStatus"] = encounter["codingStatus"][:2]
    
    # 6. AGE-BASED CLINICAL VALIDATION
    adult_diagnosis_prefixes = ["I20", "I25", "I50", "N18.6"]
    pediatric_codes = ["R50.9", "J06.9", "K59.00", "Z00.129", "E11.9", "J44.1"]
    
    if patient_age < 18:
        for code_type in ["autocodes", "cdicodes", "codercodes", "finalcodes"]:
            if code_type in encounter and "dxCodes" in encounter[code_type]:
                filtered_codes = []
                for dx_code in encounter[code_type]["dxCodes"]:
                    diag_code = dx_code.get("diagnosisCode", "")
                    if not any(diag_code.startswith(prefix) for prefix in adult_diagnosis_prefixes):
                        filtered_codes.append(dx_code)
                
                # Replace removed codes with pediatric codes
                removed = len(encounter[code_type]["dxCodes"]) - len(filtered_codes)
                for i in range(removed):
                    filtered_codes.append({
                        "diagnosisCode": pediatric_codes[i % len(pediatric_codes)],
                        "codeSequence": str(len(filtered_codes) + 1),
                        "affectrom": False,
                        "affectsoi": False,
                        "poa": False,
                        "affectdrg": False,
                        "ishac": False,
                        "ppccategory": ""
                    })
                
                for i, code in enumerate(filtered_codes):
                    code["codeSequence"] = str(i + 1)
                
                encounter[code_type]["dxCodes"] = filtered_codes
    
    # 7. FINANCIAL CLASS VALIDATION
    financial_class = encounter["encounter"].get("financialClassDescription", "")
    
    if patient_age < 18:
        if any(term in financial_class for term in ["Medicare", "Part A", "Part B"]):
            encounter["encounter"]["financialClassDescription"] = fake.random_element(elements=["Medicaid", "Commercial"])
    elif patient_age >= 65:
        if "Medicare" not in financial_class and "Part" not in financial_class:
            encounter["encounter"]["financialClassDescription"] = fake.random_element(elements=["Part A Medicare", "Part B Medicare"])
    elif visit_type in ["Observation", "Outpatient", "Ambulatory"]:
        if "Part A" in financial_class:
            encounter["encounter"]["financialClassDescription"] = "Part B Medicare"
    
    # 8. FINAL DATA INTEGRITY CHECK
    # Ensure arrays are not empty unless logically allowed
    if "codingStatus" in encounter and len(encounter["codingStatus"]) == 0:
        encounter["codingStatus"] = [{
            "statusDate": admit_dt.strftime("%Y-%m-%dT%H:%M"),
            "codingStatus": "Pending"
        }]
    
    return encounter


def generate_single_encounter() -> Dict[str, Any]:
    """
    Generate ONE complete encounter record in the exact format specified.
    
    Returns:
        A dictionary representing one encounter with all nested structures
    """
    # Generate dates first (for consistency) - THESE ARE THE SOURCE OF TRUTH
    today_date = date.today()
    days_ago_admit = fake.random_int(min=1, max=730)
    admit_date = today_date - timedelta(days=days_ago_admit)
    stay_duration = fake.random_int(min=1, max=14)
    discharge_date = admit_date + timedelta(days=stay_duration)
    if discharge_date > today_date:
        discharge_date = today_date
    if discharge_date <= admit_date:
        discharge_date = admit_date + timedelta(days=1)
        if discharge_date > today_date:
            discharge_date = today_date
    
    admit_date_str = generate_date_time_string(days_ago_admit, include_time=True)
    discharge_date_str = generate_date_time_string(days_ago_admit - stay_duration, include_time=True)
    
    # Generate patient first (needed for age-based service selection)
    patient_dict, patient_age = generate_patient()
    
    # Generate encounter with age-aware service selection
    encounter_obj = generate_encounter(patient_age, admit_date_str, discharge_date_str)
    
    encounter = {
        "visitKey": str(fake.random_int(min=100000, max=999999)),
        "patient": patient_dict,
        "account": generate_account(),
        "encounter": encounter_obj,
        "codingStatus": generate_coding_status(admit_date_str, discharge_date_str),
        "docs": generate_docs(admit_date_str),
        "autocodes": generate_codes_object(discharge_date),
        "cdicodes": generate_codes_object(discharge_date),
        "codercodes": generate_codes_object(discharge_date),
        "finalcodes": generate_codes_object(discharge_date),
        "nlpQueries": generate_nlp_queries(),
        "payer": generate_payer(),
        "quality": generate_quality(),
        "reviews": generate_reviews(),
        "queryInfo": generate_query_info()
    }
    
    # Apply final normalization step - ENFORCES ALL BUSINESS RULES
    encounter = normalize_encounter(encounter)
    
    return encounter


def generate_records(count: int = 1000) -> Dict[str, List[Dict[str, Any]]]:
    """
    Generate multiple encounter records.
    
    This function generates the exact format: {"encounters": [...]}
    
    Args:
        count: How many encounter records to generate (default is 1000)
        
    Returns:
        Dictionary with "encounters" key containing list of encounter records
    """
    encounters = []
    
    # Generate 'count' number of encounters
    for i in range(count):
        encounter = generate_single_encounter()
        encounters.append(encounter)
    
    # Return in the exact format: {"encounters": [...]}
    return {"encounters": encounters}
