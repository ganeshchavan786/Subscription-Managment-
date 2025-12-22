#!/bin/bash
# Change to project root directory (parent of tools folder)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/.."

echo "Starting Subscription SaaS Application..."
echo ""
echo "Make sure you have activated your virtual environment!"
echo ""

# Check for python3 or python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "ERROR: Python not found! Please install Python 3.8+"
    exit 1
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
    echo ""
fi

$PYTHON_CMD -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8008

