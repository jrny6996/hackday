#!/bin/sh
set -e
cd /app
# Bind mount hides image site-packages updates when requirements.txt changes
pip install --no-cache-dir -r requirements.txt
exec uvicorn server:app --host 0.0.0.0 --port 8000 --reload
