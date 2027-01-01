"""Local-only CSV conversion of an already downloaded CVES head-up-tilt .hea/.dat pair.
The raw marker is not an independently validated event label; no event file is generated.
Never include generated personal recordings in GitHub or in a public archive.
"""
from pathlib import Path
import argparse
from decode_cves import write_csv
if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--header',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args()
    write_csv(a.header,a.output)
