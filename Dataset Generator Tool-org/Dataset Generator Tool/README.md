# Complete Synthetic Data Generator - Full Pipeline

A comprehensive Python tool that implements the complete synthetic data generation pipeline from data ingestion to quality reporting and export.

## Complete Flow Overview

This tool implements the full workflow:

```
1. Data Ingestion → Upload CSV/JSON
2. Profiling → Schema inference, type detection, pattern analysis
3. Generation → Schema-based synthetic data generation
4. Validation → Schema + constraint validation
5. Quality Report → Compare synthetic vs original
6. Export → Download with lineage information
```

## Project Structure

```
Dataset Generator Tool/
├── app.py                  # FastAPI application (all endpoints)
├── ingestion.py           # Data ingestion & normalization
├── profiler.py            # Schema inference & profiling
├── schema_generator.py    # Schema-based generator
├── generator.py           # Original hardcoded generator (backward compatible)
├── validator.py           # Data validation
├── quality.py             # Quality reporting
├── requirements.txt       # Dependencies
└── README.md             # This file

Generated Directories:
├── data_storage/
│   ├── raw/              # Original uploaded files
│   └── canonical/        # Flattened/normalized data
├── blueprints/           # Profiled schemas
└── generated/           # Generated synthetic datasets
```

## Installation

### Step 1: Install Python 3.7+

```bash
python --version
```

### Step 2: Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **FastAPI**: Web API framework
- **Uvicorn**: ASGI server
- **Faker**: Fake data generation
- **pandas**: Data manipulation
- **python-dateutil**: Date handling
- **python-multipart**: File uploads

### Step 4: Run the Server

```bash
uvicorn app:app --reload
```

Visit: http://localhost:8000/docs for interactive API documentation

## Complete Workflow - Step by Step

### Step 1: Ingest Data

Upload your CSV or JSON file to start the pipeline.

**Using curl:**
```bash
curl -X POST "http://localhost:8000/ingest?dataset_name=patients" \
  -F "file=@your_data.csv"
```

**Using Python:**
```python
import requests

with open('your_data.csv', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/ingest',
        params={'dataset_name': 'patients'},
        files={'file': f}
    )
print(response.json())
```

**Response:**
```json
{
  "status": "success",
  "dataset_version": "patients_20240101_120000",
  "record_count": 100,
  "next_step": "/profile/patients_20240101_120000"
}
```

### Step 2: Profile Dataset

Analyze the uploaded data to infer schema, detect types, and identify patterns.

**Request:**
```bash
curl -X POST "http://localhost:8000/profile/patients_20240101_120000"
```

**Response:**
```json
{
  "status": "success",
  "blueprint": {
    "schema": {
      "patient_id": {"type": "uuid", "nullable": false},
      "first_name": {"type": "string", "nullable": false},
      "age": {"type": "integer", "min": 18, "max": 90},
      "admit_date": {"type": "date", "nullable": false}
    },
    "missingness_patterns": {...},
    "marginals": {...},
    "relationships": {
      "date_pairs": [
        {"earlier": "admit_date", "later": "discharge_date"}
      ]
    }
  }
}
```

### Step 3: Generate Synthetic Data

Generate synthetic records based on the profiled schema.

**Request:**
```bash
curl -X POST "http://localhost:8000/generate?dataset_version=patients_20240101_120000&count=1000&use_blueprint=true"
```

**Response:**
```json
{
  "status": "success",
  "generation_id": "gen_20240101_120500",
  "count": 1000,
  "records": [...],
  "next_step": "/validate?generation_id=gen_20240101_120500&dataset_version=patients_20240101_120000"
}
```

### Step 4: Validate Generated Data

Validate the synthetic data against schema and constraints.

**Request:**
```bash
curl -X POST "http://localhost:8000/validate?generation_id=gen_20240101_120500&dataset_version=patients_20240101_120000"
```

**Response:**
```json
{
  "status": "success",
  "validation_report": {
    "total_records": 1000,
    "valid_records": 998,
    "validity_rate": 99.8,
    "schema_errors": [],
    "constraint_errors": [...],
    "is_valid": true
  }
}
```

### Step 5: Quality Report

Compare synthetic data quality against original data.

**Request:**
```bash
curl -X POST "http://localhost:8000/quality?generation_id=gen_20240101_120500&dataset_version=patients_20240101_120000"
```

**Response:**
```json
{
  "status": "success",
  "quality_report": {
    "quality_score": 85.5,
    "column_shapes": {
      "age": {
        "original_mean": 45.2,
        "synthetic_mean": 44.8,
        "mean_difference_pct": 0.88
      }
    },
    "column_pair_trends": {...},
    "summary": {
      "overall_assessment": "good"
    }
  }
}
```

### Step 6: Export Data

Download the generated data with lineage information.

**Request:**
```bash
curl "http://localhost:8000/export/gen_20240101_120500?format=json"
```

**Response:** JSON file with data + lineage

Or CSV:
```bash
curl "http://localhost:8000/export/gen_20240101_120500?format=csv" -o output.csv
```

## Quick Start - Simple Mode

If you just want to generate data without uploading (uses hardcoded patient schema):

```bash
curl "http://localhost:8000/generate?count=100&use_blueprint=false"
```

This uses the original hardcoded generator (backward compatible).

## API Endpoints Summary

### Data Ingestion
- `POST /ingest` - Upload CSV/JSON file
- `GET /ingest/info/{dataset_version}` - Get dataset information

### Profiling
- `POST /profile/{dataset_version}` - Profile uploaded dataset
- `GET /profile/{dataset_version}/blueprint` - Get blueprint

### Generation
- `POST /generate` - Generate synthetic data (blueprint or hardcoded)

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

## Features

### ✅ Complete Pipeline
- Data ingestion (CSV/JSON)
- Automatic schema inference
- Type detection (UUID, date, numeric, categorical, string)
- Missingness pattern analysis
- Marginal distribution calculation
- Relationship detection (date pairs, correlations)

### ✅ Smart Generation
- Schema-based generation (works with any data structure)
- Rule-based constraints (date ordering, age-birth consistency)
- Distribution-aware (uses original data distributions)
- Backward compatible (original hardcoded generator still works)

### ✅ Quality Assurance
- Schema validation
- Constraint validation
- Column shape comparison
- Column pair trend analysis
- Quality scoring

### ✅ Data Integrity
- Unique UUID enforcement
- Logical date constraints
- Age-birth date consistency
- Phone number format consistency

## Example: Complete Workflow

```python
import requests

# 1. Upload data
with open('patients.csv', 'rb') as f:
    ingest_response = requests.post(
        'http://localhost:8000/ingest',
        params={'dataset_name': 'patients'},
        files={'file': f}
    )
dataset_version = ingest_response.json()['dataset_version']

# 2. Profile
profile_response = requests.post(f'http://localhost:8000/profile/{dataset_version}')
blueprint = profile_response.json()['blueprint']

# 3. Generate
generate_response = requests.post(
    'http://localhost:8000/generate',
    params={
        'dataset_version': dataset_version,
        'count': 1000,
        'use_blueprint': True
    }
)
generation_id = generate_response.json()['generation_id']

# 4. Validate
validate_response = requests.post(
    'http://localhost:8000/validate',
    params={
        'generation_id': generation_id,
        'dataset_version': dataset_version
    }
)
print(f"Validity: {validate_response.json()['validation_report']['validity_rate']}%")

# 5. Quality Report
quality_response = requests.post(
    'http://localhost:8000/quality',
    params={
        'generation_id': generation_id,
        'dataset_version': dataset_version
    }
)
print(f"Quality Score: {quality_response.json()['quality_report']['quality_score']}")

# 6. Export
export_response = requests.get(
    f'http://localhost:8000/export/{generation_id}',
    params={'format': 'json'}
)
data = export_response.json()
```

## How It Works

### 1. Ingestion
- Accepts CSV or JSON files
- Normalizes nested JSON (flattens structure)
- Stores raw and canonical versions
- Creates rehydration mapping for nested JSON

### 2. Profiling
- **Schema Inference**: Automatically detects column types
- **Type Detection**: UUID, date, integer, float, boolean, categorical, string
- **Missingness Analysis**: Identifies patterns of missing values
- **Marginals**: Calculates distributions for each column
- **Relationships**: Finds date pairs, correlations, dependencies

### 3. Generation
- Uses inferred schema to generate matching data types
- Applies rule-based constraints automatically
- Uses original distributions for better realism
- Ensures data integrity (unique IDs, logical dates, etc.)

### 4. Validation
- Checks schema compliance (types, formats, ranges)
- Validates rule-based constraints
- Reports all errors with record indices

### 5. Quality
- Compares column distributions (shapes)
- Analyzes column pair relationships (trends)
- Calculates overall quality score
- Provides detailed comparison metrics

### 6. Export
- Returns data in JSON or CSV format
- Includes lineage (blueprint, rules, quality report)
- Maintains traceability

## Troubleshooting

**Problem**: `ModuleNotFoundError: No module named 'pandas'`
- **Solution**: Run `pip install -r requirements.txt`

**Problem**: Port 8000 already in use
- **Solution**: Use different port: `uvicorn app:app --reload --port 8001`

**Problem**: File upload fails
- **Solution**: Make sure file is CSV or JSON format

**Problem**: Blueprint not found
- **Solution**: Run `/profile/{dataset_version}` first

## Next Steps

Once you understand the complete flow, you could:
- Add custom constraint definitions
- Enhance relationship detection
- Add more export formats
- Implement data versioning
- Add authentication/authorization
- Scale with database storage

## Architecture Notes

- **Modular Design**: Each step is a separate module
- **Backward Compatible**: Original generator still works
- **Extensible**: Easy to add new generators or validators
- **Rule-Based**: No AI/ML required (as requested)
- **Data Integrity**: Multiple validation layers

## Support

For issues or questions:
1. Check the API docs at `/docs`
2. Review error messages in responses
3. Check that all dependencies are installed
4. Verify file formats (CSV/JSON)

---

**Version**: 2.0.0 - Complete Pipeline Implementation
