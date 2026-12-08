# tests

`test_scoring.py`: 14 unit tests for the extraction rules, the statistics and the runner's refusal to overwrite or run on a broken seal.

Run from the package folder: `uv sync --project environment && PYTHONPATH=../../toolkit environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`.
