@echo off

if not exist venv (
    echo [1/4] Creating virtual environment...
    python -m venv venv
) else (
    echo [1/4] Virtual enviroment already exists.
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate

echo [3/4] Installing requirements...
pip install --upgrade pip
pip install -r requirements.txt

echo [4/4] Starting main.py...
python main.py

pause