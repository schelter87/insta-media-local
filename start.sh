#!/bin/sh
cd "$(dirname "$0")"
python3 -m pip install --upgrade -r requirements.txt
python3 server.py
