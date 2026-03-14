#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

# Database migrations
export FLASK_APP=app.py
flask db upgrade
