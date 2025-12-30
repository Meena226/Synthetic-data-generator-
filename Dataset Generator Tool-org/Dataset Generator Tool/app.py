"""
FastAPI Application - Complete Synthetic Data Generator Pipeline

This API implements the complete flow from the flowchart:
1. Data Ingestion (upload CSV/JSON)
2. Profiling (schema inference, type detection)
3. Schema-based Generation
4. Validation
5. Quality Reports
6. Export with Lineage
"""

from fastapi import FastAPI, Query, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional, List, Dict, Any
import json
import os
from pathlib import Path
from datetime import datetime
import ingestion
import profiler
import schema_generator
import validator
import quality

# Create the FastAPI application
app = FastAPI(
    title="Complete Synthetic Data Generator",
    description="Full pipeline: Ingestion → Profiling → Generation → Validation → Quality → Export",
    version="2.0.0"
)

# Storage for blueprints and generated datasets
BLUEPRINTS_DIR = Path("blueprints")
BLUEPRINTS_DIR.mkdir(exist_ok=True)

GENERATED_DIR = Path("generated")
GENERATED_DIR.mkdir(exist_ok=True)


@app.get("/")
def read_root():
    """Root endpoint with API overview."""
    return {
        "message": "Complete Synthetic Data Generator API",
        "version": "2.0.0",
        "flow": [
            "1. Upload data (CSV/JSON) → /ingest",
            "2. Profile data → /profile/{dataset_version}",
            "3. Generate synthetic data → /generate",
            "4. Validate data → /validate",
            "5. Quality report → /quality",
            "6. Export data → /export/{generation_id}"
        ],
        "endpoints": {
            "ingest": "/ingest",
            "profile": "/profile/{dataset_version}",
            "generate": "/generate",
            "validate": "/validate",
            "quality": "/quality",
            "export": "/export/{generation_id}",
            "docs": "/docs"
        }
    }


# ==================== STEP 1: DATA INGESTION ====================

@app.post("/ingest")
async def ingest_data(
    file: UploadFile = File(...),
    dataset_name: str = Query(default="dataset", description="Name for this dataset")
):
    """
    Step 1: Ingest uploaded data (CSV or JSON).
    
    This endpoint:
    - Accepts CSV or JSON file uploads
    - Normalizes and canonicalizes the data
    - Stores raw and canonical versions
    - Returns dataset version ID
    
    Returns:
        Ingestion result with dataset version ID
    """
    try:
        # Read file content
        content = await file.read()
        file_content = content.decode('utf-8')
        
        # Determine file type and ingest
        if file.filename.endswith('.json'):
            result = ingestion.ingest_json(file_content, dataset_name)
        elif file.filename.endswith('.csv'):
            result = ingestion.ingest_csv(file_content, dataset_name)
        else:
            raise HTTPException(status_code=400, detail="File must be CSV or JSON")
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return {
            "status": "success",
            "message": "Data ingested successfully",
            "dataset_version": result["dataset_version"],
            "record_count": result["record_count"],
            "next_step": f"/profile/{result['dataset_version']}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ingest/info/{dataset_version}")
def get_dataset_info(dataset_version: str):
    """Get information about an ingested dataset."""
    info = ingestion.get_dataset_info(dataset_version)
    if "status" in info and info["status"] == "error":
        raise HTTPException(status_code=404, detail=info.get("message"))
    return info


# ==================== STEP 2: PROFILING ====================

@app.post("/profile/{dataset_version}")
def profile_dataset_endpoint(dataset_version: str):
    """
    Step 2: Profile the ingested dataset.
    
    This endpoint:
    - Infers schema (structure and types)
    - Detects data types
    - Analyzes missingness patterns
    - Calculates marginals (distributions)
    - Identifies relationships between columns
    
    Returns:
        Complete blueprint with all profiling information
    """
    try:
        blueprint = profiler.profile_dataset(dataset_version)
        
        # Save blueprint for later use
        blueprint_path = BLUEPRINTS_DIR / f"{dataset_version}_blueprint.json"
        with open(blueprint_path, 'w') as f:
            json.dump(blueprint, f, indent=2)
        
        return {
            "status": "success",
            "message": "Dataset profiled successfully",
            "blueprint": blueprint,
            "blueprint_saved": str(blueprint_path),
            "next_step": f"/generate?dataset_version={dataset_version}&count=1000"
        }
    
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Dataset {dataset_version} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/profile/{dataset_version}/blueprint")
def get_blueprint(dataset_version: str):
    """Get the blueprint for a profiled dataset."""
    blueprint_path = BLUEPRINTS_DIR / f"{dataset_version}_blueprint.json"
    if not blueprint_path.exists():
        raise HTTPException(status_code=404, detail="Blueprint not found. Run /profile first.")
    
    with open(blueprint_path, 'r') as f:
        blueprint = json.load(f)
    
    return blueprint


# ==================== STEP 3: GENERATION ====================

@app.get("/generate")
@app.post("/generate")
def generate_synthetic_data(
    dataset_version: Optional[str] = Query(None, description="Dataset version to use (if using blueprint)"),
    count: int = Query(1000, ge=1, le=10000, description="Number of records to generate"),
    use_blueprint: bool = Query(False, description="Use profiled blueprint (True) or hardcoded schema (False)"),
    constraints: Optional[str] = Query(None, description="Additional constraints as JSON string")
):
    """
    Step 3: Generate synthetic data.
    
    This endpoint can work in two modes:
    1. Blueprint mode: Uses profiled schema from uploaded data
    2. Hardcoded mode: Uses the original hardcoded patient schema
    
    Args:
        dataset_version: Version ID of profiled dataset (required if use_blueprint=True)
        count: Number of records to generate
        use_blueprint: Whether to use profiled blueprint
        constraints: Optional additional constraints (JSON string)
    
    Returns:
        Generated synthetic records
    """
    try:
        if use_blueprint:
            if not dataset_version:
                raise HTTPException(status_code=400, detail="dataset_version required when use_blueprint=True")
            
            # Load blueprint
            blueprint_path = BLUEPRINTS_DIR / f"{dataset_version}_blueprint.json"
            if not blueprint_path.exists():
                raise HTTPException(status_code=404, detail="Blueprint not found. Run /profile first.")
            
            with open(blueprint_path, 'r') as f:
                blueprint = json.load(f)
            
            # Parse constraints if provided
            parsed_constraints = []
            if constraints:
                try:
                    parsed_constraints = json.loads(constraints)
                    if not isinstance(parsed_constraints, list):
                        parsed_constraints = [parsed_constraints]
                except json.JSONDecodeError:
                    raise HTTPException(status_code=400, detail="Invalid constraints JSON")
            
            # Generate using schema-based generator
            records = schema_generator.generate_from_blueprint(
                blueprint, 
                count=count,
                constraints=parsed_constraints
            )
        
        else:
            # Use encounter generator (generates in exact format: {"encounters": [...]})
            import generator
            result = generator.generate_records(count=count)
            # result is now {"encounters": [...]}
            records = result
        
        # Save generated data
        from datetime import datetime
        generation_id = f"gen_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        generated_path = GENERATED_DIR / f"{generation_id}.json"
        
        with open(generated_path, 'w') as f:
            json.dump(records, f, indent=2)
        
        # Extract count from encounters array
        encounter_count = len(records.get("encounters", [])) if isinstance(records, dict) else len(records)
        
        return {
            "status": "success",
            "generation_id": generation_id,
            "count": encounter_count,
            "data": records,  # Return full structure with "encounters" key
            "saved_path": str(generated_path),
            "next_step": f"/validate?generation_id={generation_id}&dataset_version={dataset_version if use_blueprint else 'hardcoded'}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== STEP 4: VALIDATION ====================

@app.post("/validate")
def validate_synthetic_data(
    generation_id: str = Query(..., description="Generation ID to validate"),
    dataset_version: Optional[str] = Query(None, description="Original dataset version (for blueprint)")
):
    """
    Step 4: Validate generated synthetic data.
    
    This endpoint:
    - Validates schema compliance
    - Checks rule-based constraints
    - Returns validation report
    
    Returns:
        Validation report with errors and statistics
    """
    try:
        # Load generated data
        generated_path = GENERATED_DIR / f"{generation_id}.json"
        if not generated_path.exists():
            raise HTTPException(status_code=404, detail="Generated data not found")
        
        with open(generated_path, 'r') as f:
            records = json.load(f)
        
        # Load blueprint if available
        schema = {}
        constraints = []
        
        if dataset_version:
            blueprint_path = BLUEPRINTS_DIR / f"{dataset_version}_blueprint.json"
            if blueprint_path.exists():
                with open(blueprint_path, 'r') as f:
                    blueprint = json.load(f)
                schema = blueprint.get("schema", {})
                
                # Extract constraints from relationships
                relationships = blueprint.get("relationships", {})
                for date_pair in relationships.get("date_pairs", []):
                    constraints.append({
                        "type": "date_ordering",
                        "earlier_column": date_pair.get("earlier"),
                        "later_column": date_pair.get("later")
                    })
        
        # Run validation
        validation_report = validator.validate_dataset(records, schema, constraints)
        
        return {
            "status": "success",
            "generation_id": generation_id,
            "validation_report": validation_report,
            "next_step": f"/quality?generation_id={generation_id}&dataset_version={dataset_version}" if dataset_version else None
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== STEP 5: QUALITY REPORT ====================

@app.post("/quality")
def generate_quality_report(
    generation_id: str = Query(..., description="Generation ID to analyze"),
    dataset_version: str = Query(..., description="Original dataset version for comparison")
):
    """
    Step 5: Generate quality report.
    
    This endpoint:
    - Compares column shapes (distributions)
    - Analyzes column pair trends (relationships)
    - Calculates quality score
    
    Returns:
        Complete quality report
    """
    try:
        # Load generated data
        generated_path = GENERATED_DIR / f"{generation_id}.json"
        if not generated_path.exists():
            raise HTTPException(status_code=404, detail="Generated data not found")
        
        with open(generated_path, 'r') as f:
            records = json.load(f)
        
        # Generate quality report
        quality_report = quality.generate_quality_report(dataset_version, records)
        
        # Save quality report
        quality_path = GENERATED_DIR / f"{generation_id}_quality.json"
        with open(quality_path, 'w') as f:
            json.dump(quality_report, f, indent=2)
        
        return {
            "status": "success",
            "generation_id": generation_id,
            "quality_report": quality_report,
            "quality_report_saved": str(quality_path),
            "next_step": f"/export/{generation_id}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== STEP 6: EXPORT ====================

@app.get("/export/{generation_id}")
def export_data(
    generation_id: str,
    format: str = Query("json", description="Export format: json or csv")
):
    """
    Step 6: Export generated data with lineage.
    
    This endpoint:
    - Returns generated synthetic data
    - Includes lineage information (blueprint, rules, constraints)
    - Supports JSON and CSV formats
    
    Returns:
        File download or JSON response with data + lineage
    """
    try:
        # Load generated data
        generated_path = GENERATED_DIR / f"{generation_id}.json"
        if not generated_path.exists():
            raise HTTPException(status_code=404, detail="Generated data not found")
        
        with open(generated_path, 'r') as f:
            records = json.load(f)
        
        # Try to find associated blueprint and quality report
        # Handle both formats: {"encounters": [...]} or list
        if isinstance(records, dict) and "encounters" in records:
            record_count = len(records["encounters"])
        else:
            record_count = len(records) if isinstance(records, list) else 1
        
        lineage = {
            "generation_id": generation_id,
            "record_count": record_count,
            "exported_at": datetime.now().isoformat()
        }
        
        # Look for blueprint (search in all blueprint files)
        for blueprint_file in BLUEPRINTS_DIR.glob("*_blueprint.json"):
            # Try to match generation to dataset version
            # This is simplified - in production you'd store this mapping
            pass
        
        # Load quality report if exists
        quality_path = GENERATED_DIR / f"{generation_id}_quality.json"
        if quality_path.exists():
            with open(quality_path, 'r') as f:
                lineage["quality_report"] = json.load(f)
        
        if format.lower() == "csv":
            # Convert to CSV (flatten encounters if needed)
            import pandas as pd
            if isinstance(records, dict) and "encounters" in records:
                # Flatten encounters array for CSV
                df = pd.json_normalize(records["encounters"])
            else:
                df = pd.DataFrame(records)
            csv_path = GENERATED_DIR / f"{generation_id}.csv"
            df.to_csv(csv_path, index=False)
            return FileResponse(
                csv_path,
                filename=f"{generation_id}.csv",
                media_type="text/csv"
            )
        else:
            # Return JSON with lineage (in exact format: {"encounters": [...]})
            return {
                "status": "success",
                "data": records,  # Already in correct format {"encounters": [...]}
                "lineage": lineage
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== UTILITY ENDPOINTS ====================

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "synthetic-data-generator",
        "version": "2.0.0"
    }


@app.get("/list/datasets")
def list_datasets():
    """List all ingested datasets."""
    datasets = []
    for raw_file in ingestion.RAW_DIR.glob("*"):
        if raw_file.is_file():
            datasets.append({
                "name": raw_file.stem,
                "path": str(raw_file)
            })
    return {"datasets": datasets}


@app.get("/list/blueprints")
def list_blueprints():
    """List all profiled blueprints."""
    blueprints = []
    for blueprint_file in BLUEPRINTS_DIR.glob("*_blueprint.json"):
        with open(blueprint_file, 'r') as f:
            blueprint = json.load(f)
            blueprints.append({
                "dataset_version": blueprint.get("dataset_version"),
                "profiled_at": blueprint.get("profiled_at"),
                "column_count": blueprint.get("column_count")
            })
    return {"blueprints": blueprints}


@app.get("/list/generations")
def list_generations():
    """List all generated datasets."""
    generations = []
    for gen_file in GENERATED_DIR.glob("gen_*.json"):
        with open(gen_file, 'r') as f:
            data = json.load(f)
            generations.append({
                "generation_id": gen_file.stem,
                "record_count": len(data) if isinstance(data, list) else 1
            })
    return {"generations": generations}
