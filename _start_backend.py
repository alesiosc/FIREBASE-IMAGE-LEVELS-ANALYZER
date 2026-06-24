"""Minimal backend launcher - uses venv python"""
import sys
import os

# Chdir to analysis-service so DB/relative paths work
os.chdir(os.path.join(os.path.dirname(__file__), 'packages', 'analysis-service'))
sys.path.insert(0, os.getcwd())

import uvicorn
from main import app

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000, log_level='info')
