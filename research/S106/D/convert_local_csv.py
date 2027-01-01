"""Local-only CSV conversion of a previously downloaded GE-71 15-channel active record.
Does not certify units/physical sampling rate, synchronize sensors or derive event labels.
Do not publish generated individual data. A layout unlike the sampled headers is refused.
"""
from pathlib import Path
import argparse
from decode_diabetes import write_csv

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--header',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    a = p.parse_args()
    write_csv(a.header,a.output)
