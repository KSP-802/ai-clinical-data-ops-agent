# AI Clinical Data Ops Agent (CrewAI)

**Goal:** An agentic system that runs **CDISC-like quality checks** on **SDTM** datasets, autonomously executes Python to validate data,
and produces a **compliance report** and **fixed outputs**.

- **Orchestrator:** CrewAI (with a **simulation mode** that runs without API keys)
- **Agents:** Planner → Executor → Reporter
- **Tools:** Pandas-based SDTM validators, sandbox Python runner, simple SQL store (optional)
- **Input:** CSV SDTM-like domains (DM, AE, LB, VS)
- **Output:** `outputs/quality_report.csv`, `outputs/findings.md`, and optional `outputs/fixed/` datasets

> This repo runs out-of-the-box in **simulation mode**. To enable real LLM agents, set `OPENAI_API_KEY` (or other supported providers) and toggle `USE_LLM=true`.

---

## 🧱 Project Structure

```
ai_clinical_data_ops_agent/
├── data/                 # sample SDTM-like CSVs
├── src/
│   ├── agents/           # Planner, Executor, Reporter
│   ├── tools/            # Validators, sandbox runner
│   ├── crew.py           # Crew assembly (CrewAI) + simulation fallback
│   └── main.py           # CLI entrypoint
├── outputs/              # generated reports
├── tests/                # smoke tests
├── requirements.txt
├── Dockerfile
├── Makefile
└── README.md
```

---

## 🚀 Quickstart

**Local (simulation mode, no API keys needed)**
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/main.py --data ./data --use-llm false
```

**Use CrewAI with an LLM (requires key)**
```bash
export OPENAI_API_KEY=sk-...   # or supported provider via LiteLLM
python src/main.py --data ./data --use-llm true
```

**Docker**
```bash
docker build -t ai-cdm-agent .
docker run --rm -e USE_LLM=false ai-cdm-agent
```

**Make**
```bash
make all      # lint + test
make run      # run in simulation mode
make docker   # build & run image
```

---

## 🧪 What it does

1. **Planner Agent** reads present SDTM domains and selects relevant CDISC-like checks.
2. **Executor Agent** runs Python validators (autonomous code execution) against the CSVs.
3. **Reporter Agent** renders `outputs/quality_report.csv` and `outputs/findings.md`, highlighting failing checks and suggested fixes.

**Checks included (examples):**
- `USUBJID_NOT_NULL`: ID cannot be null across domains
- `AGE_RANGE`: DM.AGE ∈ [18, 90]
- `SEX_ALLOWED`: DM.SEX ∈ {M, F}
- `AE_DATES`: AE.AEENDT ≥ AE.AESTDT
- `LB_ABNORMAL_VALUE_PRESENT`: LB.LBSTAT == 'ABNORMAL' ⇒ LBORRES not null

Extend validators in `src/tools/validators.py`.

---

## 🧠 Architecture

- **CrewAI (optional):** uses LLMs for plan decomposition and explanation.
- **Simulation:** default mode runs deterministic plan and validators so you can demo without external keys.
- **Sandbox Runner:** executor only permits safe, whitelisted operations — `pandas`, `numpy`, and local file I/O within `data/` and `outputs/`.
  (See `src/tools/sandbox.py`.)

---

## 📦 Outputs

- `outputs/quality_report.csv` — rows of `[Domain, Check, Status, Detail, Count]`
- `outputs/findings.md` — human-readable summary with failing checks and suggestions
- `outputs/fixed/` — (optional) corrected datasets

---

## ✅ Sample Run

```bash
python src/main.py --data ./data --use-llm false
cat outputs/findings.md
```

---

## 🔒 Notes

- This repo is for **education/demo**. For production, integrate **Great Expectations**, **Pandera**, or regulatory-grade validation suites.
- SAS execution is not included; integrate via APIs or export SDTM to SAS as needed.


---

## ✨ New Features

- **Autofixers (opt-in):**
  - Clamp `DM.AGE` to [18, 90] with `FIX_AGE_RANGE` flag
  - Swap `AE.AESTDT/AEENDT` when end < start with `FIX_AE_DATES` flag
  - Fill `LB.LBORRES` placeholder when `LBSTAT='ABNORMAL'` and missing with `FIX_LB_ABN` flag

- **SQLite Audit Log:** `outputs/audit.db` with tables `runs`, `findings`, `fixes`.

- **Streamlit UI:**  
  ```bash
  streamlit run src/app.py
  ```

- **dbt Skeleton:** under `dbt/` with `raw_dm.sql` and `sdtm_dm.sql` models.

### CLI Examples
```bash
# Validate only
python src/main.py --data ./data

# Validate + apply fixes + write fixed datasets
python src/main.py --data ./data --apply-fixes

# Run the Streamlit UI
streamlit run src/app.py
```
