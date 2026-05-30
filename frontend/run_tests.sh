#!/bin/bash
# composer-generated for project (port N/A)
set -e
cd "$(dirname "$0")"
pip install pytest pytest-cov pytest-asyncio httpx -q 2>/dev/null || true
python -m pytest tests/ --tb=short -q \
  --cov=. --cov-report=term-missing \
  --cov-report=json:coverage/coverage.json \
  --no-header
