#!/bin/bash
# Script to start the backend server

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Starting the backend server on port 8000..."
cd ..
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload