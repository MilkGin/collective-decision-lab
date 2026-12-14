#!/bin/bash
set -eu
cd "$(dirname "$0")"
sha256sum --check PLAN.sha256
python generate.py
g++ -O3 -std=c++17 -fno-math-errno -fopenmp graph.cpp -o simulator
OMP_NUM_THREADS=2 ./simulator 8 256 0 760183991 < layouts.txt > batches.csv
