"""Verify public archive, including sealed S52 checkpoints: standard library only."""
from pathlib import Path
from reproduce.reproduce import verify
verify(Path(__file__).resolve().parent)
