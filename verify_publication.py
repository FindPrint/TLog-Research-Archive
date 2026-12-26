"""Strict public verifier for historical and S52/S53 detached archives."""
from pathlib import Path
from reproduce.reproduce import verify
verify(Path(__file__).resolve().parent)
