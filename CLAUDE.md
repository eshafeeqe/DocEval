# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

DocEval is a privacy-first document evaluation system that uses Docling for PDF parsing and Ollama (Llama 3) for quality assessment. All processing happens locally in a single Python process.

## Architecture

DocEval is a single-process Python application with direct library integration:

1. **Streamlit UI** (port 8501): Web interface and orchestration
   - `app/main.py`: Streamlit UI with two tabs (Evaluator, History)
   - `app/parser.py`: Direct Docling integration for PDF parsing (replaces old HTTP client/worker architecture)
   - `app/evaluator.py`: LLM-based quality evaluation using litellm
   - `app/database.py`: SQLAlchemy models and session management for SQLite

2. **Data Flow**:
   - User uploads PDF via Streamlit → parser.py calls Docling in-process → markdown returned
   - User requests evaluation → evaluator.py sends markdown to Ollama (via litellm) → score/reasoning returned
   - Results saved to SQLite database in `./data/doceval.db`

3. **Dependencies**:
   - UI: streamlit
   - Parsing: docling (includes CV/NLP models for table/image extraction)
   - Evaluation: litellm (Ollama client)
   - Database: sqlalchemy
   - All managed via uv and root-level `pyproject.toml`

## Development Commands

### Setup (One-time)

Install uv and setup environment:
```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Setup the environment
./setup_uv_env.sh
```

### Running the Application

Start the app (includes environment activation):
```bash
./run_app.sh
```

Manual run (after activating .venv):
```bash
source .venv/bin/activate
export OLLAMA_BASE_URL=http://localhost:11434
streamlit run app/main.py
```

Access the UI at http://localhost:8501 after startup.

### Prerequisites

Must have Ollama running locally:
```bash
ollama serve
ollama pull llama3
```

System libraries (Linux only):
```bash
sudo apt-get install -y libgl1 libglib2.0-0
```

### Testing

Run all unit tests:
```bash
python -m unittest discover -s tests -p "test_*.py"
```

Run specific test file:
```bash
python -m unittest tests.test_evaluator
python -m unittest tests.test_parser
```

Tests require app modules in path (handled via `sys.path.append` in test files).

### Database

SQLite database is stored at `./data/doceval.db`.

To inspect the database:
```bash
sqlite3 ./data/doceval.db
.tables
SELECT * FROM evaluations;
```

## Key Configuration

Environment variables:
- `OLLAMA_BASE_URL`: URL for Ollama API (default: `http://localhost:11434`)

No configuration needed for Docling - it runs in-process as a library.

## Important Implementation Notes

### Document Parsing
- Docling runs in-process as a direct library import (no HTTP service)
- Temporary files stored in `./data/temp/` during parsing with UUID prefixes
- DocumentConverter initialized as module singleton in `parser.py` for efficiency
- Returns standardized JSON format compatible with old HTTP API:
  ```python
  {
      "parser_id": "docling_v1",
      "processing_time_sec": float,
      "status": "success" | "error",
      "content": {
          "full_markdown": str,
          "tables": [],
          "images": []
      }
  }
  ```

### Data Persistence
- SQLite database stored in `./data/doceval.db` (relative to project root)
- Temp files for parsing stored in `./data/temp/`
- Data directory created automatically on first run

### LLM Evaluation
- Uses litellm library for model abstraction (supports multiple providers)
- Truncates markdown to 4000 characters before sending to LLM to reduce tokens
- Expects JSON response format: `{"score": 1-5, "reasoning": "..."}`
- Falls back to score 0 with error message if JSON parsing fails

### Testing Strategy
- Unit tests mock Docling's DocumentConverter class to avoid loading actual models
- Tests use `sys.path.append` to import app modules
- Run from root: `python -m unittest discover -s tests -p "test_*.py"`
- No integration tests (everything runs in same process)

## File Structure

```
DocEval/
├── app/
│   ├── main.py         # Streamlit UI
│   ├── parser.py       # Docling integration (direct in-process calls)
│   ├── evaluator.py    # LLM evaluation client
│   └── database.py     # SQLAlchemy models
├── tests/
│   ├── test_parser.py      # Tests for Docling integration
│   └── test_evaluator.py   # Tests for LLM evaluation
├── data/                   # Runtime data (SQLite DB, temp files)
├── pyproject.toml          # Project dependencies (root level)
├── setup_uv_env.sh         # One-time environment setup
└── run_app.sh              # Convenience script to start the app
```

## Migration Notes

This project was migrated from a Docker-based two-container architecture (judge-app + docling-worker) to a single-process design:

**What Changed:**
- Removed Docker completely (docker-compose.yml, all Dockerfiles)
- Removed HTTP service layer (FastAPI worker, HTTP client)
- Merged app and worker dependencies into single root `pyproject.toml`
- Created `app/parser.py` with direct Docling library calls (replaced `app/client.py` HTTP wrapper)
- Simplified scripts to run from root directory

**Benefits:**
- Simpler: One process, no container overhead
- Faster: Direct function calls vs HTTP serialization
- Easier debugging: Standard Python debugging tools work
- Easier maintenance: Single dependency file, unified codebase
