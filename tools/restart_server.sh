#!/bin/bash

echo "========================================"
echo "Restarting Subscription SaaS Server"
echo "========================================"
echo ""

echo "Stopping any existing server on port 8008..."

# Find and kill process on port 8008
PID=$(lsof -ti:8008 2>/dev/null)

if [ -z "$PID" ]; then
    echo "No process found on port 8008"
else
    echo "Killing process $PID"
    kill -9 $PID 2>/dev/null
    echo "Process killed"
fi

echo ""
echo "Waiting 2 seconds..."
sleep 2
echo ""

echo "Starting server on 0.0.0.0:8008 (Network Access)..."
echo ""
echo "Server will be accessible from:"
echo "  - Local: http://127.0.0.1:8008"
echo "  - Network: http://$(hostname -I | awk '{print $1}'):8008"
echo ""

# Get the directory where the script is located and change to project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/.."

echo ""
echo "========================================"
echo "IMPORTANT: Check the output below"
echo "========================================"
echo ""
echo "You should see: 'Uvicorn running on http://0.0.0.0:8008'"
echo "NOT: 'Uvicorn running on http://127.0.0.1:8008'"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
    echo ""
fi

# Check for python3 or python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "ERROR: Python not found! Please install Python 3.8+"
    exit 1
fi

echo "Using Python: $PYTHON_CMD"
echo "Python version: $($PYTHON_CMD --version)"
echo ""

# Start server with hot reload
$PYTHON_CMD -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

