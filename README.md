# DocEval

Privacy-first Document Evaluation with [Docling](https://github.com/DS4SD/docling).

This application allows you to upload PDF documents, parse them locally using Docling, and evaluate the quality of the extraction using a local LLM (via Ollama).

## Features
- **Privacy-First**: All processing happens locally on your machine.
- **Single Process**: Simple Python application with no containers or microservices.
- **AI Judge**: Uses Llama 3 (via Ollama) to score the extraction quality.
- **History**: Keeps a local SQLite database of past evaluations.

## Prerequisites
- **Python 3.10+** with uv (recommended) or pip
- **Ollama** installed locally
  - Pull the model: `ollama pull llama3`
- **System Libraries** (Linux only):
  ```bash
  sudo apt-get install -y libgl1 libglib2.0-0
  ```

## Quick Start

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Setup environment**:
   ```bash
   ./setup_uv_env.sh
   ```

3. **Start Ollama** (if not running):
   ```bash
   ollama serve
   ```

4. **Run the application**:
   ```bash
   ./run_app.sh
   ```

5. **Access the app**:
   Open [http://localhost:8501](http://localhost:8501) in your browser.

## Architecture

DocEval is a single-process Python application that:
- Uses **Streamlit** for the web UI (port 8501)
- Parses PDFs with **Docling** (direct library integration via `app/parser.py`)
- Evaluates quality with **Ollama** (Llama 3 via litellm)
- Stores history in **SQLite** (`./data/doceval.db`)

All processing happens locally on your machine - no external services or containers required.

## Project Structure

```
DocEval/
├── app/
│   ├── main.py         # Streamlit UI
│   ├── parser.py       # Docling integration
│   ├── evaluator.py    # LLM evaluation client
│   └── database.py     # SQLAlchemy models
├── tests/              # Unit tests
├── data/               # SQLite DB and temp files (created at runtime)
├── pyproject.toml      # Project dependencies
├── setup_uv_env.sh     # One-time environment setup
└── run_app.sh          # Convenience script to start the app
```

## Development

### Running Tests
```bash
python -m unittest discover -s tests -p "test_*.py"
```

### Running Specific Tests
```bash
python -m unittest tests.test_parser
python -m unittest tests.test_evaluator
```

### Manual Run (after activating .venv)
```bash
source .venv/bin/activate
export OLLAMA_BASE_URL=http://localhost:11434
streamlit run app/main.py
```

## Configuration
- `OLLAMA_BASE_URL`: URL for Ollama API (default: `http://localhost:11434`)

No additional configuration needed - Docling runs in-process as a library.

## Troubleshooting

**Issue**: Import errors when running app
**Solution**: Ensure you ran `./setup_uv_env.sh` to install all dependencies

**Issue**: Docling fails with library errors (Linux)
**Solution**: Install system dependencies:
```bash
sudo apt-get install -y libgl1 libglib2.0-0
```

**Issue**: Ollama connection failed
**Solution**: Ensure Ollama is running:
```bash
ollama serve
ollama pull llama3
```

**Issue**: "Command not found: uv"
**Solution**: Install uv:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
