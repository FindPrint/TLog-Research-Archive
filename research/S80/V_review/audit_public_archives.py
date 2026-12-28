"""Validate outer evidence archives (manifest exact closure/CRC)."""
from pathlib import Path
import argparse,json
from common_audit import audit_zip
p=argparse.ArgumentParser();p.add_argument('archives',nargs='+',type=Path);a=p.parse_args()
print(json.dumps([audit_zip(x) for x in a.archives],indent=2))
