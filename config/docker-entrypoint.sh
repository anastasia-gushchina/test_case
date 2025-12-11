#!/bin/bash
set -e  # Exit on first fail

export PYTHONUNBUFFERED=0
source /app/venv/bin/activate

case "$1" in
    web)
        exec uvicorn main:app --host 0.0.0.0 --port 8000 --loop=asyncio
    ;;
    web_dev)
        exec uvicorn main:app --host 0.0.0.0 --port 8000 --loop=asyncio --reload
    ;;
    test)
        flake8 --max-line-length 120 --max-cognitive-complexity=30 src
        pytest -sv --cov-report term --cov=src/ tests/
    ;;   
    *)
        $@
    ;;
esac
