# Real-time Intelligent Inpatient Bed Scheduling System

A multi-objective optimization system based on Google OR-Tools that provides bed allocation recommendations for head nurses.

## Core Features

- **Bed Status Data Model**: Three core data classes - Bed, Patient, Department
- **Constraint Solving Engine**: OR-Tools-based MIP solver supporting hard constraints (emergency priority, gender separation, department quotas) and soft constraints (minimize wait time, ward load balancing)
- **CLI Recommendation Tool**: Get bed allocation plans via command line
- **Web Visualization Dashboard**: Bed heatmaps, waiting queue timeline, recommended plans
- **REST API**: Optimization service wrapped with FastAPI

## Tech Stack

- Python 3.11+ (OR-Tools, pandas, FastAPI, Pydantic)
- HTML/CSS/JS (visualization frontend, no external dependencies)
- Docker (optional deployment)

## Project Structure

```
bed-optimizer/
├── bed_optimizer/          # Core modules
│   ├── models/             # Data models
│   ├── solver/             # Constraint solving engine
│   ├── rules/              # Constraint rules
│   ├── cli/                # Command line tool
│   ├── api/                # FastAPI service
│   ├── tools/              # Utility tools
│   └── web/                # Web frontend
├── config/                 # Configuration files
├── data/                   # Data directory
└── requirements.txt
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Generate simulated data
python -m bed_optimizer.data_simulator --output data/hospital_layout.json

# Run optimization (dry-run)
python -m bed_optimizer.cli run --dry-run

# Start API service
python run_api.py
```

## Core Module Descriptions

### Data Models (models/)

- `Bed`: bed_id, ward, dept, status, patient_id, gender, emergency_level, admitted_at, locked_reason
- `Patient`: patient_id, name, gender, age, dept, emergency_level, wait_time_hours, diagnosis
- `Department`: dept_id, name, quota, occupied, emergency_beds

### Constraint Rules (rules/)

- Hard constraints: emergency priority, department quotas, gender separation
- Soft constraints: minimize wait time, ward load balancing

### Solver (solver/)

OR-Tools MCP-based multi-objective optimization solver. Takes bed status + patient list + constraint config as input, outputs optimal allocation plan.

## API Endpoints

- `POST /optimize` - Get optimized allocation plan
- `GET /beds/{ward_id}` - Query ward bed status
- `PUT /beds/{bed_id}` - Update bed status
- `GET /waiting-list` - Get waiting queue
- `POST /emergency-insert` - Emergency patient fast-track insertion

## CLI Commands

```bash
# Optimize allocation
python -m bed_optimizer.cli run --dry-run
python -m bed_optimizer.cli run --apply

# Detect constraint conflicts
python -m bed_optimizer.cli detect-conflicts

# Emergency insertion
python -m bed_optimizer.cli emergency-insert <patient_id>
```