#!/bin/bash
# Run in WSL from this folder, one job at a time, 2 threads (task rule 4). Not run on 26 Nov:
# CalculiX is not installed.
set -e
CCX=${CCX:-~/mamba/envs/fea/bin/ccx}
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F0_k7500 > v213_S70_F0_k7500.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F35_k7500 > v213_S70_F35_k7500.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F0_k15000 > v213_S70_F0_k15000.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F35_k15000 > v213_S70_F35_k15000.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F0_k30000 > v213_S70_F0_k30000.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F35_k30000 > v213_S70_F35_k30000.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F0_rigid > v213_S70_F0_rigid.log 2>&1
OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 $CCX -i v213_S70_F35_rigid > v213_S70_F35_rigid.log 2>&1
python3 post_decks.py || echo 'run post_decks.py with Windows python: python -P -E -B post_decks.py'
