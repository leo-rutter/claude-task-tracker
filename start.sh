#!/bin/bash
# Leo's Task Tracker — start script
# Usage: bash start.sh

cd "$(dirname "$0")"

# Open browser after server has a moment to start
(sleep 0.8 && open "http://localhost:7842" 2>/dev/null || xdg-open "http://localhost:7842" 2>/dev/null) &

python3 server.py
