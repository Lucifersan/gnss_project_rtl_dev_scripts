#!/bin/bash
python3.14 -m venv .venv
source .venv/bin/activate
pip3 install --upgrade pip
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
fi
echo "Virtual environment ready. Run 'source .venv/bin/activate' to start."
