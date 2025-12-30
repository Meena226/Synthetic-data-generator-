# Complete Workflow Diagram - Healthcare Synthetic Data Generator

## 🎯 High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    SYNTHETIC DATA GENERATOR                      │
│                                                                   │
│  Input: Real Data (CSV/JSON) OR Hardcoded Schema                │
│  Output: Validated, Realistic Synthetic Healthcare Data         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📋 Complete Pipeline Flow

### Mode 1: Schema-Based Generation (Advanced)

```
┌──────────────┐
│  User Upload │
│  CSV/JSON    │
└──────┬───────┘
       │
       ▼
┌─────────────────────────────────────┐
│  STEP 1: DATA INGESTION              │
│  - Read file                         │
│  - Normalize structure               │
│  - Flatten nested JSON               │
│  - Store raw + canonical versions    │
└──────┬──────────────────────────────┘
       │
       │ Returns: dataset_version
       │
       ▼
┌─────────────────────────────────────┐
│  STEP 2: PROFILING                   │
│  - Infer schema (structure)          │
│  - Detect types (UUID, date, etc.)   │
│  - Analyze missingness patterns      │
│  - Calculate distributions           │
│  - Identify relationships            │
└──────┬──────────────────────────────┘
       │
       │ Returns: Blueprint
       │
       ▼
┌─────────────────────────────────────┐
│  STEP 3: GENERATION                  │
│  - Use blueprint to generate        │
│  - Apply business rules              │
│  - Enforce constraints               │
│  - Create N records                  │
└──────┬──────────────────────────────┘
       │
       │ Returns: generation_id
       │
       ▼
┌─────────────────────────────────────┐
│  STEP 4: VALIDATION                  │
│  - Check schema compliance           │
│  - Validate constraints              │
│  - Report errors                     │
└──────┬──────────────────────────────┘
       │
       │ Returns: Validation report
       │
       ▼
┌─────────────────────────────────────┐
│  STEP 5: QUALITY REPORT              │
│  - Compare to original               │
│  - Analyze distributions             │
│  - Calculate quality score           │
└──────┬──────────────────────────────┘
       │
       │ Returns: Quality report
       │
       ▼
┌─────────────────────────────────────┐
│  STEP 6: EXPORT                       │
│  - Return JSON/CSV                   │
│  - Include lineage                   │
│  - Download ready                    │
└─────────────────────────────────────┘
```

---

### Mode 2: Hardcoded Generator (Simple)

```
┌─────────────────────────────────────┐
│  STEP 3: GENERATION (Direct)         │
│  - Use pre-built schema              │
│  - Healthcare encounter format       │
│  - Apply all validation rules        │
│  - Create N records                  │
└──────┬──────────────────────────────┘
       │
       │ Returns: generation_id + data
       │
       ▼
┌─────────────────────────────────────┐
│  (Optional) VALIDATION               │
│  - Check against rules               │
│  - Report any issues                 │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│  EXPORT                              │
│  - Return JSON/CSV                   │
│  - Ready to use                      │
└─────────────────────────────────────┘
```

---

## 🔄 Data Flow Diagram

```
┌─────────────┐
│  Raw Data   │  (User uploads)
│  CSV/JSON   │
└──────┬──────┘
       │
       ▼ Normalize
┌─────────────┐
│  Canonical  │  (Flattened structure)
│  Data       │
└──────┬──────┘
       │
       ▼ Profile
┌─────────────┐
│  Blueprint  │  (Schema + Rules)
│  (JSON)     │
└──────┬──────┘
       │
       ▼ Generate
┌─────────────┐
│  Synthetic  │  (Generated records)
│  Data       │
└──────┬──────┘
       │
       ▼ Validate
┌─────────────┐
│  Validated  │  (Corrected records)
│  Data       │
└──────┬──────┘
       │
       ▼ Export
┌─────────────┐
│  Final      │  (Production-ready)
│  Output     │
└─────────────┘
```

---

## 🛡️ Validation Layers

```
Generated Data
     │
     ▼
┌─────────────────────┐
│  Layer 1: Schema    │  Check types, formats
│  Validation         │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Layer 2: Business  │  Check rules (dates, age, etc.)
│  Rules               │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Layer 3: Clinical  │  Check clinical logic
│  Logic              │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Layer 4: Temporal  │  Check date causality
│  Consistency        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Layer 5: Workflow  │  Check state machines
│  Compliance         │
└──────────┬──────────┘
           │
           ▼
    Valid Data ✅
```

---

## 📊 Data Structure (Generated Encounter)

```
encounter
├── visitKey
├── patient
│   ├── id (UUID)
│   ├── identifier
│   ├── lastKnownPatientFirstname
│   ├── lastKnownPatientLastname
│   ├── dateOfBirth
│   └── age
├── account
│   ├── id (UUID)
│   └── identifier
├── encounter
│   ├── id (UUID)
│   ├── identifier
│   ├── admitDate
│   ├── dischargeDate
│   ├── visitTypeDescription
│   ├── patientTypeDescription
│   ├── admitService
│   ├── dischargeService
│   ├── financialClassDescription
│   └── totalCharges
├── codingStatus[] (State machine)
│   ├── statusDate
│   └── codingStatus
├── docs[]
│   ├── id
│   ├── importDate
│   ├── dateOfService
│   ├── authors[]
│   └── type[]
├── autocodes (Workflow stage 1)
│   ├── codesetDate
│   ├── drg[]
│   ├── dxCodes[]
│   └── pxCodes[]
├── cdicodes (Workflow stage 2)
├── codercodes (Workflow stage 3)
├── finalcodes (Workflow stage 4)
├── nlpQueries[]
├── payer[]
├── quality[]
├── reviews[]
└── queryInfo[]
```

---

## 🔐 Validation Rules (Categories)

### 1. Temporal Rules
```
admitDate ≤ dischargeDate
document.dateOfService ∈ [admitDate, dischargeDate]
document.importDate ≥ document.dateOfService
codingStatus.statusDate: strictly increasing
codesetDate: autocodes < cdicodes < codercodes < finalcodes
quality.wasAvoidedDate ≥ quality.dateCreated
review.endTimeDate ≥ review.startTimeDate
```

### 2. Clinical Rules
```
age < 18  →  PEDIATRICS service, NO Medicare
age ≥ 18  →  NO PEDIATRICS service
age < 18  →  NO adult-only diagnoses
age ≥ 65  →  Medicare likely
```

### 3. Workflow Rules
```
Coding: Pending → In Progress → Hold → Coded → Complete
Reviews: Only ONE Final Review (role priority)
Quality: After discharge date
Service Change: Requires 3+ day stay
```

### 4. Type Rules
```
Inpatient → Inpatient patient type
Emergency → Emergency/Observation
Outpatient → 1 day max stay
Observation → 3 days max stay
```

---

## 🎯 Decision Points

### When to Use Which Mode?

```
Do you have real data?
│
├─ YES → Use Schema-Based Mode
│        │
│        └─ Upload → Profile → Generate
│
└─ NO  → Use Hardcoded Mode
         │
         └─ Generate directly
```

### What Gets Validated?

```
Every generated record goes through:
│
├─ Schema Check (types, formats)
├─ Business Rules (dates, age, services)
├─ Clinical Logic (diagnoses, insurance)
├─ Temporal Consistency (date ordering)
└─ Workflow Compliance (state machines)
```

---

## 📈 Quality Metrics

### What We Measure

1. **Column Shapes**: Value distributions match original
2. **Column Pair Trends**: Relationships preserved
3. **Quality Score**: Overall similarity (0-100)

### Quality Levels

- **80-100**: Excellent match
- **60-79**: Good match
- **< 60**: Needs improvement

---

## 🔧 Component Responsibilities

| Component | Responsibility |
|-----------|--------------|
| `app.py` | API endpoints, routing |
| `generator.py` | Hardcoded generator + validation |
| `schema_generator.py` | Blueprint-based generation |
| `ingestion.py` | File upload, normalization |
| `profiler.py` | Schema inference, analysis |
| `validator.py` | Data validation logic |
| `quality.py` | Quality reporting |

---

## 🎓 Learning Path

### For Beginners

1. **Start Simple**: Use hardcoded generator
   ```
   GET /generate?count=10
   ```

2. **Understand Structure**: Look at generated data
   ```
   See what fields exist, what they contain
   ```

3. **Try Validation**: Check the data
   ```
   POST /validate
   ```

4. **Explore Advanced**: Try schema-based mode
   ```
   Upload your own data and see it learn
   ```

### For Developers

1. **Read Code**: Start with `generator.py`
2. **Understand Rules**: See `normalize_encounter()`
3. **Extend**: Add your own validation rules
4. **Customize**: Modify generation logic

---

## 📝 Key Takeaways

✅ **Complete Pipeline**: 6-step workflow from upload to export  
✅ **Two Modes**: Simple (hardcoded) and Advanced (schema-based)  
✅ **50+ Rules**: Comprehensive validation ensures data integrity  
✅ **Production-Ready**: No invalid data returned  
✅ **Beginner-Friendly**: Well-documented, clear structure  
✅ **Team-Ready**: Modular, maintainable, extensible  

---

**For detailed documentation, see `PROJECT_DOCUMENTATION.md`**

