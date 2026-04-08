#!/bin/sh
set -e
cd /app
# Keep node_modules volume in sync when package.json / lockfile changes (bind mount hides image deps)
npm install
exec npm run dev -- --host 0.0.0.0 --port 5173
