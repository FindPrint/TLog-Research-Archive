"""Supplemental post-gel whole-HELD byte-exact replay, no overwrites of HELD."""
import importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('s95b_frozen_full',HERE/'run.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
mod.verify_preheld()
fresh=mod.js(mod.generate('held'))
assert fresh==(HERE/'held.json').read_text()
mod.write('full_replay.json',dict(held_worlds=96,batteries=480,all_held_acquisitions_fields_and_scores_exact=True,held_SHA256=mod.sha(HERE/'held.json')))
