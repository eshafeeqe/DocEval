#!/bin/bash
# Setup and run the DocEval app using uv

set -e

echo "🚀 DocEval - Local Document Evaluation"

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Install it with:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Warning: Ollama doesn't seem to be running on localhost:11434"
    echo "   Start it with: ollama serve"
    echo "   And ensure llama3 is pulled: ollama pull llama3"
fi

# Navigate to script directory (root)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Create virtual environment and install dependencies if needed
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment and installing dependencies..."
    uv venv
    uv pip install -e .
else
    echo "✅ Virtual environment already exists"
fi

# Set environment variables
export OLLAMA_BASE_URL=http://localhost:11434

echo ""
echo "🎯 Starting Streamlit app..."
echo "   OLLAMA_BASE_URL: $OLLAMA_BASE_URL"
echo ""

# Run Streamlit using uv from root directory
uv run streamlit run app/main.py
