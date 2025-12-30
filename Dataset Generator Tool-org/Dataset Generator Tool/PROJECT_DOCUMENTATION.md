# Complete Healthcare Synthetic Data Generator - Project Documentation

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [What We Built](#what-we-built)
3. [Complete Workflow](#complete-workflow)
4. [Key Features](#key-features)
5. [Data Validation Rules](#data-validation-rules)
6. [Project Structure](#project-structure)
7. [How to Use](#how-to-use)
8. [Technical Architecture](#technical-architecture)
9. [API Endpoints](#api-endpoints)
10. [Examples](#examples)

---

## 🎯 Project Overview

### What is This Project?

This is a **synthetic healthcare data generator** that creates realistic, logically consistent patient encounter records. It's designed to generate test data that looks and behaves like real healthcare data, but without any actual patient information.

### Why Did We Build This?

- **Testing**: Need realistic data to test healthcare applications
- **Training**: Train machine learning models without using real patient data
- **Development**: Build and test features without accessing production data
- **Privacy**: Generate data that follows healthcare patterns but contains no real information

### What Makes This Special?

Unlike simple random data generators, this tool:
- ✅ Enforces **clinical logic** (e.g., pediatric patients can't have Medicare)
- ✅ Maintains **temporal consistency** (dates flow logically forward)
- ✅ Follows **workflow rules** (coding status progression, review processes)
- ✅ Validates **data integrity** (no impossible combinations)
- ✅ Generates **realistic relationships** (age-appropriate diagnoses, service types)

---

## 🏗️ What We Built

### The Complete Pipeline

We built a **6-step synthetic data generation pipeline**:

```
1. Data Ingestion    → Upload real data (CSV/JSON)
2. Profiling         → Analyze structure and patterns
3. Generation        → Create synthetic records
4. Validation        → Check data quality
5. Quality Report    → Compare with original
6. Export            → Download with full lineage
```

### Two Generation Modes

**Mode 1: Schema-Based Generation** (Advanced)
- Upload your own data
- System learns the structure
- Generates matching synthetic data

**Mode 2: Hardcoded Generator** (Simple)
- Pre-built healthcare encounter schema
- Ready to use immediately
- No upload needed

---

## 🔄 Complete Workflow

### Step-by-Step Process

#### **Step 1: Data Ingestion** 📥

**What Happens:**
- User uploads a CSV or JSON file
- System reads and normalizes the data
- Flattens nested JSON structures
- Stores both raw and processed versions

**Why:**
- Real data shows us what structure to generate
- Normalization makes analysis easier
- We keep original for reference

**Example:**
```bash
POST /ingest?dataset_name=patients
# Upload: patients.csv
# Returns: dataset_version = "patients_20240101_120000"
```

---

#### **Step 2: Profiling** 🔍

**What Happens:**
- System analyzes the uploaded data
- Detects data types (UUID, date, number, text)
- Finds patterns (missing values, distributions)
- Identifies relationships (date pairs, correlations)
- Creates a "blueprint" (schema + rules)

**Why:**
- Need to understand data structure before generating
- Detect constraints (e.g., discharge > admit)
- Learn value distributions for realism

**What We Detect:**
- **Schema**: Column names, types, formats
- **Types**: UUID, date, integer, float, categorical, string
- **Missingness**: Which fields are often empty
- **Marginals**: How values are distributed
- **Relationships**: Which fields relate to each other

**Example:**
```bash
POST /profile/patients_20240101_120000
# Returns: Complete blueprint with schema, types, patterns
```

---

#### **Step 3: Generation** 🎲

**What Happens:**
- System uses the blueprint to generate synthetic records
- Creates realistic values matching the original structure
- Applies business rules and constraints
- Ensures data integrity

**Two Ways to Generate:**

**A. Using Blueprint (Schema-Based):**
```bash
POST /generate?dataset_version=patients_20240101_120000&count=1000&use_blueprint=true
```
- Uses learned schema from uploaded data
- Matches original structure exactly
- Applies detected constraints

**B. Using Hardcoded Schema:**
```bash
GET /generate?count=1000&use_blueprint=false
```
- Uses pre-built healthcare encounter schema
- No upload needed
- Ready immediately

**What Gets Generated:**
- Patient information (name, age, birth date)
- Encounter details (admit/discharge dates, services)
- Medical codes (diagnosis, procedure, DRG)
- Clinical workflows (coding status, reviews, quality measures)
- Documentation (docs, queries, NLP results)

---

#### **Step 4: Validation** ✅

**What Happens:**
- System checks generated data against rules
- Validates schema compliance
- Checks constraint satisfaction
- Reports any errors

**What We Validate:**
- **Schema**: Types match, formats correct
- **Constraints**: Dates in order, ages match birth dates
- **Business Rules**: Services match age, visit types match patient types
- **Data Integrity**: No nulls where required, arrays properly formatted

**Example:**
```bash
POST /validate?generation_id=gen_20240101_120500&dataset_version=patients_20240101_120000
# Returns: Validation report with error counts and details
```

---

#### **Step 5: Quality Report** 📊

**What Happens:**
- Compares synthetic data to original data
- Checks if distributions match
- Analyzes relationships
- Calculates quality score

**What We Compare:**
- **Column Shapes**: Value distributions
- **Column Pair Trends**: How fields relate to each other
- **Statistical Measures**: Means, medians, correlations

**Example:**
```bash
POST /quality?generation_id=gen_20240101_120500&dataset_version=patients_20240101_120000
# Returns: Quality score and detailed comparison
```

---

#### **Step 6: Export** 💾

**What Happens:**
- Returns generated data
- Includes lineage (how it was created)
- Supports JSON and CSV formats
- Includes metadata

**Example:**
```bash
GET /export/gen_20240101_120500?format=json
# Returns: Complete data + lineage information
```

---

## ✨ Key Features

### 1. **Intelligent Schema Inference**

The system automatically learns:
- What fields exist
- What types they are
- How they're distributed
- How they relate to each other

**Example:**
- Detects that `discharge_date` should be after `admit_date`
- Learns that `age` should match `date_of_birth`
- Identifies categorical fields (like diagnosis codes)

---

### 2. **Rule-Based Generation**

We enforce **50+ business rules** to ensure data makes sense:

**Clinical Rules:**
- Pediatric patients (< 18) can't have Medicare
- Pediatric patients must have PEDIATRICS service
- Adult patients can't have PEDIATRICS service

**Temporal Rules:**
- Discharge date must be after admit date
- Document dates must be within encounter dates
- Coding workflow dates must progress forward

**Workflow Rules:**
- Coding status: Pending → In Progress → Coded → Complete
- Only one Final Review per encounter
- Quality measures occur after discharge

**Type Rules:**
- Visit type "Inpatient" → Patient type "Inpatient"
- Visit type "Emergency" → Patient type "Emergency" or "Observation"
- Outpatient visits: max 1 day stay

---

### 3. **Data Integrity Enforcement**

**What We Ensure:**
- ✅ No future dates
- ✅ No impossible combinations
- ✅ No duplicate codes in lists
- ✅ No regressions in workflows
- ✅ Age matches birth date
- ✅ Services match patient age
- ✅ Financial class matches age

**How We Fix:**
- Automatically corrects violations
- Shifts dates forward (never backward)
- Replaces invalid values with valid ones
- Removes duplicates intelligently

---

### 4. **Realistic Data Patterns**

**Distribution-Aware:**
- Uses original data distributions when available
- Maintains realistic value ranges
- Preserves categorical frequencies

**Relationship Preservation:**
- Maintains correlations between fields
- Preserves date relationships
- Keeps logical groupings

---

## 🛡️ Data Validation Rules

### Category 1: Date & Time Causality

**Rule:** All dates must move forward logically.

**Enforced:**
- `admitDate <= dischargeDate`
- `document.dateOfService` within encounter dates
- `document.importDate >= document.dateOfService`
- `codingStatus.statusDate` strictly increasing
- `autocodes.codesetDate < cdicodes.codesetDate < codercodes.codesetDate < finalcodes.codesetDate`
- `quality.wasAvoidedDate >= quality.dateCreated`
- `review.endTimeDate >= review.startTimeDate`

**How We Fix:**
- Shift dates forward (never backward)
- Maintain minimum gaps between related dates
- Ensure all dates respect encounter boundaries

---

### Category 2: Coding Status State Machine

**Rule:** Coding status must follow logical progression.

**Allowed Order:**
```
Pending → In Progress → Hold (optional) → Coded → Complete
```

**Enforced:**
- Statuses cannot regress
- "Complete" must be final status
- Invalid sequences are reordered or removed
- Multiple statuses on same day preserve logical order

---

### Category 3: Review Logic

**Rule:** Each encounter has specific review constraints.

**Enforced:**
- Only ONE "Final Review" per encounter
- Final Review role priority: Coder > Physician > CDI > Quality > Nurse
- Multiple Final Reviews → keep highest priority, convert others
- Reviews occur after coding completion

---

### Category 4: Quality Measure Logic

**Rule:** Quality measures follow temporal constraints.

**Enforced:**
- `quality.dateCreated <= quality.wasAvoidedDate`
- Quality indicators occur AFTER encounter discharge
- If violated, shift dates forward appropriately

---

### Category 5: Encounter Type Realism

**Rule:** Different visit types have different behaviors.

**Inpatient:**
- Length of stay >= 2 days
- Multi-phase coding allowed
- Multiple reviews allowed

**Observation:**
- Length of stay <= 3 days
- Limited reviews (max 2)
- Limited coding transitions

**Outpatient/Ambulatory:**
- Length of stay = same day OR 1 day max
- Max 1-2 coding transitions
- Max 1 review
- No complex DRG evolution

**Emergency:**
- Length of stay <= 2 days

---

### Category 6: Age-Based Clinical Validation

**Rule:** Diagnoses and services must match patient age.

**Pediatric (< 18):**
- NO Medicare insurance
- NO adult-only diagnoses (I20.*, I25.*, I50.*, N18.6)
- MUST have PEDIATRICS service
- Replaced with pediatric-appropriate codes

**Adult (18-64):**
- Can have any service except PEDIATRICS
- Standard diagnosis codes

**Senior (65+):**
- Higher probability of Medicare
- More chronic conditions

---

### Category 7: Financial Class Validation

**Rule:** Insurance must match patient demographics.

**Enforced:**
- Pediatrics: Medicaid or Commercial ONLY
- Medicare ONLY if age >= 65
- Observation/Outpatient Medicare must be Part B

---

### Category 8: Service Change Control

**Rule:** Service changes require minimum stay duration.

**Enforced:**
- If `admitService != dischargeService`, length of stay >= 3 days
- Non-inpatient visits: services cannot change
- If violated, set `dischargeService = admitService`

---

## 📁 Project Structure

```
Dataset Generator Tool/
│
├── app.py                    # FastAPI application (main API)
├── generator.py              # Encounter data generator (hardcoded schema)
├── schema_generator.py       # Schema-based generator (uses blueprints)
├── ingestion.py              # Data upload and normalization
├── profiler.py               # Schema inference and analysis
├── validator.py              # Data validation logic
├── quality.py                # Quality reporting and comparison
├── requirements.txt          # Python dependencies
├── README.md                 # Quick start guide
├── PROJECT_DOCUMENTATION.md  # This file (complete documentation)
│
├── blueprints/               # Stored profiled schemas
├── data_storage/             # Uploaded data storage
│   ├── raw/                 # Original uploaded files
│   └── canonical/           # Normalized/flattened data
└── generated/                # Generated synthetic datasets
```

---

## 🚀 How to Use

### Quick Start (Simple Mode)

**1. Install Dependencies:**
```bash
pip install -r requirements.txt
```

**2. Start Server:**
```bash
uvicorn app:app --reload
```

**3. Generate Data:**
```bash
# In browser or using curl:
http://localhost:8000/generate?count=100
```

**That's it!** You'll get 100 healthcare encounter records.

---

### Complete Workflow (Advanced Mode)

**1. Upload Your Data:**
```bash
curl -X POST "http://localhost:8000/ingest?dataset_name=my_data" \
  -F "file=@your_data.csv"
```

**2. Profile the Data:**
```bash
curl -X POST "http://localhost:8000/profile/my_data_20240101_120000"
```

**3. Generate Synthetic Data:**
```bash
curl -X POST "http://localhost:8000/generate?dataset_version=my_data_20240101_120000&count=1000&use_blueprint=true"
```

**4. Validate:**
```bash
curl -X POST "http://localhost:8000/validate?generation_id=gen_20240101_120500&dataset_version=my_data_20240101_120000"
```

**5. Quality Check:**
```bash
curl -X POST "http://localhost:8000/quality?generation_id=gen_20240101_120500&dataset_version=my_data_20240101_120000"
```

**6. Export:**
```bash
curl "http://localhost:8000/export/gen_20240101_120500?format=json" -o output.json
```

---

## 🏛️ Technical Architecture

### Technology Stack

- **FastAPI**: Modern Python web framework for APIs
- **Faker**: Library for generating realistic fake data
- **Pandas**: Data manipulation and analysis
- **Python-dateutil**: Advanced date handling
- **Uvicorn**: ASGI server for running FastAPI

### Design Principles

**1. Modularity**
- Each step is a separate module
- Easy to understand and maintain
- Can be used independently

**2. Rule-Based (No AI/ML)**
- Explicit business rules
- Deterministic behavior
- Fully explainable

**3. Data Integrity First**
- Multiple validation layers
- Automatic correction
- Never returns invalid data

**4. Beginner-Friendly**
- Extensive comments
- Clear function names
- Step-by-step logic

---

## 🔌 API Endpoints

### Data Ingestion
- `POST /ingest` - Upload CSV/JSON file
- `GET /ingest/info/{dataset_version}` - Get dataset information

### Profiling
- `POST /profile/{dataset_version}` - Profile uploaded dataset
- `GET /profile/{dataset_version}/blueprint` - Get blueprint

### Generation
- `GET /generate` - Generate data (simple mode)
- `POST /generate` - Generate data (with options)

### Validation
- `POST /validate` - Validate generated data

### Quality
- `POST /quality` - Generate quality report

### Export
- `GET /export/{generation_id}` - Export data with lineage

### Utility
- `GET /` - API overview
- `GET /health` - Health check
- `GET /list/datasets` - List all datasets
- `GET /list/blueprints` - List all blueprints
- `GET /list/generations` - List all generations

---

## 📝 Examples

### Example 1: Simple Generation

**Request:**
```bash
GET http://localhost:8000/generate?count=5
```

**Response:**
```json
{
  "status": "success",
  "generation_id": "gen_20240101_120500",
  "count": 5,
  "data": {
    "encounters": [
      {
        "visitKey": "123456",
        "patient": {
          "id": "uuid-here",
          "lastKnownPatientFirstname": "John",
          "lastKnownPatientLastname": "Smith",
          "dateOfBirth": "1985-03-15",
          "age": 38
        },
        "encounter": {
          "admitDate": "2024-01-01T10:00",
          "dischargeDate": "2024-01-05T10:00",
          "visitTypeDescription": "Inpatient",
          "admitService": "SURGERY"
        },
        ...
      }
    ]
  }
}
```

---

### Example 2: Complete Workflow

**Step 1: Upload**
```python
import requests

with open('patients.csv', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/ingest',
        params={'dataset_name': 'patients'},
        files={'file': f}
    )
dataset_version = response.json()['dataset_version']
```

**Step 2: Profile**
```python
response = requests.post(f'http://localhost:8000/profile/{dataset_version}')
blueprint = response.json()['blueprint']
print(f"Found {blueprint['column_count']} columns")
```

**Step 3: Generate**
```python
response = requests.post(
    'http://localhost:8000/generate',
    params={
        'dataset_version': dataset_version,
        'count': 1000,
        'use_blueprint': True
    }
)
generation_id = response.json()['generation_id']
```

**Step 4: Validate**
```python
response = requests.post(
    'http://localhost:8000/validate',
    params={
        'generation_id': generation_id,
        'dataset_version': dataset_version
    }
)
report = response.json()['validation_report']
print(f"Validity: {report['validity_rate']}%")
```

**Step 5: Quality**
```python
response = requests.post(
    'http://localhost:8000/quality',
    params={
        'generation_id': generation_id,
        'dataset_version': dataset_version
    }
)
quality_score = response.json()['quality_report']['quality_score']
print(f"Quality Score: {quality_score}")
```

**Step 6: Export**
```python
response = requests.get(
    f'http://localhost:8000/export/{generation_id}',
    params={'format': 'json'}
)
data = response.json()
# Save to file
with open('synthetic_data.json', 'w') as f:
    json.dump(data['data'], f, indent=2)
```

---

## 🎓 For Beginners

### What is Synthetic Data?

**Real Data:**
- Contains actual patient information
- Privacy concerns
- Can't share freely
- Limited for testing

**Synthetic Data:**
- Looks like real data
- No real patient information
- Safe to share
- Perfect for testing

**Example:**
- Real: "John Smith, DOB: 1985-03-15, SSN: 123-45-6789"
- Synthetic: "Michael Johnson, DOB: 1987-11-22, ID: uuid-abc123"

Both have the same structure and patterns, but synthetic has no real information.

---

### Key Concepts

**1. Schema**
- The "shape" of your data
- What fields exist
- What types they are
- Like a blueprint for a house

**2. Profiling**
- Analyzing data to understand it
- Like examining a sample to learn patterns
- Creates a "blueprint" for generation

**3. Generation**
- Creating new data based on patterns
- Like using a blueprint to build similar houses
- Follows rules to ensure realism

**4. Validation**
- Checking if data is correct
- Like quality control in manufacturing
- Ensures everything makes sense

**5. Quality Report**
- Comparing synthetic to original
- Like checking if a copy matches the original
- Measures how realistic the data is

---

### Common Questions

**Q: Why do we need so many validation rules?**
A: Healthcare data has complex relationships. A simple random generator would create impossible combinations (like a 5-year-old with Medicare). Rules ensure data is clinically realistic.

**Q: Can I use this for production?**
A: This generates test data. It's designed for development, testing, and training. Always validate with your domain experts.

**Q: How accurate is the synthetic data?**
A: It matches the structure and patterns of your original data. The quality score tells you how well it matches. Higher score = more realistic.

**Q: What if I don't have original data?**
A: Use the hardcoded generator mode. It has a pre-built healthcare encounter schema ready to use.

**Q: Can I customize the rules?**
A: Yes! The rules are in `generator.py` in the `normalize_encounter()` function. You can add or modify rules as needed.

---

## 👥 For Your Team

### What This Project Does

**High-Level:**
- Generates realistic healthcare test data
- Enforces clinical and business rules
- Validates data quality
- Provides quality metrics

**Technical:**
- FastAPI REST API
- Rule-based generation (no ML)
- Multi-step pipeline (ingest → profile → generate → validate → quality → export)
- Comprehensive validation (50+ rules)

### Key Achievements

1. **Complete Pipeline**: Full workflow from upload to export
2. **Data Integrity**: 50+ validation rules ensure logical consistency
3. **Clinical Realism**: Age-appropriate diagnoses, services, insurance
4. **Temporal Consistency**: All dates flow logically forward
5. **Workflow Compliance**: Coding status, reviews, quality measures follow rules
6. **Production-Ready**: Comprehensive validation ensures no invalid data

### Architecture Decisions

**Why Rule-Based (Not ML)?**
- Explicit and explainable
- No training data needed
- Deterministic results
- Easy to debug and modify

**Why FastAPI?**
- Modern Python framework
- Automatic API documentation
- Type hints for safety
- Easy to extend

**Why Modular Design?**
- Each step is independent
- Easy to test
- Easy to understand
- Easy to maintain

### Code Quality

- **Comprehensive Comments**: Every important line explained
- **Type Hints**: Python type annotations for clarity
- **Error Handling**: Graceful failure with clear messages
- **Validation**: Multiple layers of data integrity checks

---

## 🔧 Troubleshooting

### Common Issues

**Problem: Port 8000 already in use**
```bash
# Solution: Use different port
uvicorn app:app --reload --port 8001
```

**Problem: Module not found errors**
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Problem: File upload fails**
```bash
# Solution: Ensure file is CSV or JSON
# Check file format and encoding
```

**Problem: Blueprint not found**
```bash
# Solution: Run /profile/{dataset_version} first
# Check that dataset was ingested successfully
```

---

## 📚 Additional Resources

### API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation with:
- All endpoints
- Request/response examples
- Try-it-out functionality

### Code Structure

- **app.py**: API endpoints and routing
- **generator.py**: Hardcoded encounter generator + validation
- **schema_generator.py**: Blueprint-based generator
- **ingestion.py**: File upload and normalization
- **profiler.py**: Schema inference and analysis
- **validator.py**: Data validation logic
- **quality.py**: Quality reporting

---

## 🎯 Summary

### What We Built

A **complete synthetic healthcare data generation system** that:
- Accepts real data and learns its structure
- Generates realistic synthetic data
- Enforces 50+ clinical and business rules
- Validates data quality
- Provides quality metrics
- Exports with full lineage

### Key Features

- ✅ **Two Generation Modes**: Schema-based and hardcoded
- ✅ **Complete Pipeline**: 6-step workflow
- ✅ **Data Integrity**: Comprehensive validation
- ✅ **Clinical Realism**: Age-appropriate, workflow-compliant
- ✅ **Production-Ready**: No invalid data returned
- ✅ **Beginner-Friendly**: Well-commented, clear structure

### Use Cases

- **Testing**: Generate test data for healthcare applications
- **Training**: Create datasets for ML model training
- **Development**: Build features without production data access
- **Demonstrations**: Show functionality with realistic data
- **Research**: Create datasets for analysis without privacy concerns

---

## 📞 Support

For questions or issues:
1. Check the API docs at `/docs`
2. Review error messages in responses
3. Check that all dependencies are installed
4. Verify file formats (CSV/JSON)

---

**Version**: 2.0.0  
**Last Updated**: 2024  
**Status**: Production-Ready

