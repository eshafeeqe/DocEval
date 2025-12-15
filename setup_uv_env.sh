#!/bin/bash
# One-time setup for uv environment

set -e

echo "📦 Setting up uv environment for DocEval app"

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed."
    echo ""
    echo "Install uv with one of these methods:"
    echo "  • curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "  • pip install uv"
    echo "  • brew install uv  (macOS)"
    exit 1
fi

# Navigate to script directory (root)
cd "$(dirname "$0")"

# Remove old venv if exists
if [ -d ".venv" ]; then
    echo "🧹 Removing existing .venv..."
    rm -rf .venv
fi

# Create virtual environment
echo "🔨 Creating virtual environment..."
uv venv

# Install dependencies from pyproject.toml
echo "📥 Installing dependencies from pyproject.toml..."
uv pip install -e .

echo ""
echo "✅ Setup complete!"
echo ""

# Check for system dependencies (Linux)
if command -v apt-get &> /dev/null; then
    echo "📋 Note: Docling requires system libraries on Linux"
    echo "   If you encounter errors, install with:"
    echo "   sudo apt-get install -y libgl1 libglib2.0-0"
    echo ""
fi

echo "To activate the environment manually:"
echo "  source .venv/bin/activate"
echo ""
echo "To run the app:"
echo "  ./run_app.sh"
