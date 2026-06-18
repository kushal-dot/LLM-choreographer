@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting LLM Choreographer...
python app.py
