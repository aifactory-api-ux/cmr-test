#!/bin/bash
set -e
cd "$(dirname "$0")"
VENV_DIR="$(pwd)/../venv"
VENV_PIP="$VENV_DIR/bin/pip"
VENV_PYTHON="$VENV_DIR/bin/python"
VENV_PYTEST="$VENV_DIR/bin/pytest"
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Virtual environment not found at $VENV_DIR"
    exit 1
fi
$VENV_PYTHON -m pip install pytest pytest-cov pytest-asyncio httpx sqlalchemy python-dotenv pydantic pydantic-settings bcrypt passlib "python-jose[cryptography]" -q 2>/dev/null || true
$VENV_PYTEST tests/ --tb=short -q \
  --cov=. --cov-report=term-missing \
  --cov-report=json:coverage/coverage.json
