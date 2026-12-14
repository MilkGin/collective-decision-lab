#!/bin/bash
set -eu
cd "$(dirname "$0")"
python figures.py
python typeset.py
python pdf_output.py
