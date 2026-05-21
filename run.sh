#!/usr/bin/env bash
# Run the Stock Prediction Flask app
# Ensure virtual environment is activated
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
fi
# Export default environment variables if not set
export FLASK_APP=app.py
export FLASK_ENV=development
# Run the app (host 0.0.0.0 to be reachable externally)
flask run --host=0.0.0.0 --port=${PORT:-5001}
