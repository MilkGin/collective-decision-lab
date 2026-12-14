#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum -c design.sha256
g++ -std=c++17 -O3 -march=native check4.cpp -o check4
python prep.py
python census.py
python symmetries.py
python certificates.py
python continuous.py
python validate.py | tee validation.log
