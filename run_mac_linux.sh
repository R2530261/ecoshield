#!/bin/sh
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m ml.train
printf "Choose an admin password: "; read -r ADMIN_PASSWORD; export ADMIN_PASSWORD
echo "Open http://127.0.0.1:5000"
python app.py
