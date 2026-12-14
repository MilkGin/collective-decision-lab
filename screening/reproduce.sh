#!/usr/bin/env bash
# Run from the extracted folder. Use a new destination; the source artifacts are never overwritten.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-recomputed}"
if [[ ! -f "$here/letters.csv" ]]; then
  echo "Missing letters.csv. See docs/data.md for offline setup." >&2
  exit 1
fi
mkdir "$dest"
cp "$here"/{report,README}.md "$dest/"
cp "$here"/*.py "$here"/*.cpp "$here"/{sources,letters}.csv "$dest/"
cp -r "$here/extras" "$dest/"
cd "$dest"
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}"
python screen.py
python pilot.py
python other.py >other.log
python puzzles.py >puzzles.log
python diagnostic.py >diagnostic.log
python worlds.py >worlds.log
python panels.py >panels.log
python build_large.py
for name in rings simulate large graph low;do
 g++ -O3 -std=c++17 -fno-math-errno -fopenmp "$name.cpp" -o "$name"
done
./rings > orbits.csv
python larger.py
python graphs.py
./simulate 16 512 0 4147001 <orbits.csv >batches.csv
./simulate 4 512 1 8329001 <orbits.csv >reply.csv
./large 8 512 0 9482721 <large.csv >batches81.csv
./graph 12 512 0 11842721 <graphs.txt >graphs.csv
./low 8 512 0 43282155 <orbits.csv >low.csv
python check13.py >check13.log
python transfer.py >transfer.log
python graph_test.py >graph_test.log
python limits.py >limits.log
python review_build.py
python verify.py
