# Quick Reference Guide - Healthcare Synthetic Data Generator

## 🚀 Quick Start (30 seconds)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Run
uvicorn app:app --reload

# 3. Generate
# Visit: http://localhost:8000/generate?count=100
```

---

## 📊 Complete Workflow (Visual)

```
┌─────────────────┐
│  Upload Data    │  POST /ingest
│  (CSV/JSON)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Profile Data   │  POST /profile/{id}
│  (Learn Schema)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Generate Data  │  POST /generate
│  (1000 records) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Validate      │  POST /validate
│  (Check Rules)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Quality Check  │  POST /quality
│  (Compare)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     Export      │  GET /export/{id}
│  (Download)     │
└─────────────────┘
```

---

## 🎯 Two Ways to Use

### Option 1: Simple (No Upload)
```bash
GET /generate?count=1000
```
✅ Ready immediately  
✅ Pre-built healthcare schema  
✅ No setup needed

### Option 2: Advanced (With Upload)
```bash
1. POST /ingest          # Upload your data
2. POST /profile/{id}    # Analyze it
3. POST /generate        # Generate matching data
```
✅ Uses your data structure  
✅ Learns your patterns  
✅ More realistic

---

## 🔑 Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/generate` | GET/POST | Generate synthetic data |
| `/ingest` | POST | Upload CSV/JSON |
| `/profile/{id}` | POST | Analyze uploaded data |
| `/validate` | POST | Check data quality |
| `/quality` | POST | Compare to original |
| `/export/{id}` | GET | Download data |
| `/docs` | GET | Interactive API docs |

---

## 📋 What Gets Generated

Each encounter record includes:

- **Patient Info**: Name, age, birth date, identifiers
- **Encounter**: Admit/discharge dates, visit type, services
- **Medical Codes**: Diagnosis (dxCodes), Procedure (pxCodes), DRG
- **Workflows**: Coding status progression
- **Reviews**: Clinical reviews with role priorities
- **Quality**: Quality measures and indicators
- **Documents**: Clinical documents with dates
- **Queries**: NLP queries and provider communications

---

## ✅ Validation Rules (Summary)

### Date Rules
- ✅ All dates flow forward
- ✅ Discharge ≥ Admit
- ✅ Documents within encounter dates
- ✅ Coding dates progress sequentially

### Clinical Rules
- ✅ Age matches birth date
- ✅ Pediatric patients: PEDIATRICS service only
- ✅ Adult patients: No PEDIATRICS service
- ✅ Age-appropriate diagnoses
- ✅ Age-appropriate insurance

### Workflow Rules
- ✅ Coding: Pending → In Progress → Coded → Complete
- ✅ Only one Final Review
- ✅ Quality measures after discharge
- ✅ Service changes require 3+ day stay

### Type Rules
- ✅ Inpatient → Inpatient patient type
- ✅ Emergency → Emergency/Observation
- ✅ Outpatient → 1 day max stay
- ✅ Observation → 3 days max stay

---

## 💡 Common Use Cases

### Testing
```python
# Generate test data
response = requests.get('http://localhost:8000/generate?count=100')
test_data = response.json()['data']
```

### Training ML Models
```python
# Generate large dataset
response = requests.get('http://localhost:8000/generate?count=10000')
training_data = response.json()['data']
```

### Development
```python
# Use in development environment
# No need for production data access
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| Port in use | Use `--port 8001` |
| Module errors | Run `pip install -r requirements.txt` |
| Upload fails | Check file is CSV/JSON |
| Blueprint missing | Run `/profile` first |

---

## 📚 Documentation Files

- **PROJECT_DOCUMENTATION.md** - Complete detailed documentation
- **README.md** - Installation and setup guide
- **QUICK_REFERENCE.md** - This file (quick lookup)

---

## 🎓 For Beginners

**What is this?**
- Tool that creates fake but realistic healthcare data
- Safe to use (no real patient info)
- Perfect for testing and development

**Why use it?**
- Test applications without real data
- Train models without privacy concerns
- Develop features safely

**How does it work?**
1. You ask for data (e.g., 1000 records)
2. System generates realistic records
3. System validates everything is correct
4. You get clean, valid data

---

## 👥 For Your Team

**What we built:**
- Complete synthetic data generation pipeline
- 50+ validation rules for data integrity
- Two generation modes (simple + advanced)
- Production-ready with comprehensive validation

**Key features:**
- ✅ Rule-based (no ML, fully explainable)
- ✅ Clinical realism (age-appropriate, workflow-compliant)
- ✅ Data integrity (automatic validation and correction)
- ✅ Quality metrics (compare to original data)

**Architecture:**
- FastAPI REST API
- Modular design (each step separate)
- Comprehensive validation layers
- Beginner-friendly code

---

**Need help?** Check `/docs` for interactive API documentation!

