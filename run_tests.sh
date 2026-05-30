#!/bin/bash
set -e
cd "$(dirname "$0")"
./venv/bin/python -m pytest backend/tests/ --tb=short -q \
  --cov=backend --cov-report=term-missing \
  --cov-report=json:coverage.json \
  --no-header
