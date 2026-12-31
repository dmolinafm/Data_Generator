# Synthetic CRM Data Generator

Modular, deterministic Python pipeline for generating synthetic B2B CRM datasets (org_chart, accounts, opportunities, activities, and tasks) with refeential integrity. Built as a reproducible data source for SQL, Excel/Power Query, and BI portforlio projects.

Built with AI agent assistance for refactoring, test runs, and documentations; architecture, data-integrity validation, and Git commits were reviewed and finalized manually.

## Architecture

**`config/generator.yaml`**: Single source of truth for simulation parameters, volumes, data, ranges, and random seed.  
**`src/generator/pipeline.py`**: Orchestrator that coordinantes the builders and writes outputs.  
**`src/generator/`**: Dedicated builders (`org_chart`, `accounts`, `opportunities`, `activities`,`tasks`), shared seeded `SimContext`, and date utilities.  
**`tests/`**: Automated unit tests verifying generation and data invariants.  
**`legacy/`**: Archived initial scripts kept for reference.  

## Quickstart

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/dmolinafm/Data_Generator
cd Data_Generator
python -m venv venv
```

Activate the environment:  
**Linux / macOS:** ```source venv/bin/activate```  
**Windows (PowerShell):** ```.\venv\Scripts\Activate.ps1```  

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the pipeline
Always runs as a module from the repository root so relative imports resolve correctly:

```bash
python -m src.generator.pipeline
```

### 4. Run tests

```bash
python -m unittest discover -s tests -v
```

### Outputs

The pipeline generates related tables in **Parquet** format:

org_chart  
accounts  
opportunities  
activities  
tasks
