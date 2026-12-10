#!/usr/bin/env bash
python3 capstone/data-science/prepare_data.py &&
  "$HOME/data-science-venv/bin/python" capstone/data-science/analyze.py