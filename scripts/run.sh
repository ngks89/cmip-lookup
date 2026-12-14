#!/bin/bash
#SBATCH --time=10
#SBATCH --mem=4G

## Submit from scripts/. Needs network access to github.com.
python3 build_index.py "$@"
