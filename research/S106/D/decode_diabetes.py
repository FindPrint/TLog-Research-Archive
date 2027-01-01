"""Strict GE-71 active sit-to-stand WFDB fmt16 reader (single interleaved file).
No event interpretation. Header-declared units are observations, not a proof of calibration. Radi xm/s
is preserved as written (unqualified) and no force channels are interpreted.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import math
import re
import csv
import numpy as np

EXPECTED = {
    'marker':'NU', 'ecg':'mV', 'abp':'mmHg', 'mcar':'cm/s', 'mcal':'cm/s',
    'Radi':'xm/s', 'thermst':'NU', 'flow_rate':'NU', 'o2':'mmHg', 'co2':'mmHg',
    'fx':'mm','fy':'mm','fz':'mm','px':'mm','py':'mm'
}
GAIN_RE = re.compile(r'([0-9]+(?:\.[0-9]*)?(?:[eE][+-]?\d+)?)\((-?\d+)\)/([^\s]+)')

@dataclass(frozen=True)
class Signal:
    name: str
    unit: str
    gain: float
    baseline: int
    init: int
    checksum: int

@dataclass(frozen=True)
class Record:
    file: Path
    name: str
    fs: int
    n: int
    signals: tuple[Signal, ...]

def parse_header(header: Path) -> Record:
    """Refuse undeclared layouts/units, duplicate names, unsupported formats."""
    lines = [x.strip() for x in header.read_text(encoding='ascii').splitlines()
             if x.strip() and not x.lstrip().startswith('#')]
    first = lines[0].split() if lines else []
    if len(first) != 4 or not re.fullmatch(r'[A-Za-z0-9_-]+',first[0]):
        raise ValueError('HEADER_LAYOUT_UNSUPPORTED')
    name,n_sig,fs,n = first
    if name != header.stem or int(n_sig) != 15 or fs != '1000' or int(n) <= 0 or len(lines) != 16:
        raise ValueError('CLOCK_OR_HEADER_LAYOUT_UNSUPPORTED')
    signals=[]
    for line in lines[1:]:
        x=line.split()
        if len(x)!=9 or x[0]!=name+'.dat' or x[1]!='16' or x[3]!='16' or x[8] not in EXPECTED:
            raise ValueError('SIGNAL_LAYOUT_UNSUPPORTED')
        # Format 16 is one sample per frame, no explicit offset or skew.
        m=GAIN_RE.fullmatch(x[2]); signal=x[8]
        if not m or m.group(3) != EXPECTED[signal]:
            raise ValueError('UNIT_OR_CALIBRATION_DECLARATION_UNSUPPORTED')
        gain=float(m.group(1)); baseline=int(m.group(2))
        if not math.isfinite(gain) or gain<=0 or not math.isfinite((32768+abs(baseline))/gain):
            raise ValueError('GAIN_NONFINITE_OR_NONPOSITIVE')
        init,checksum=int(x[5]),int(x[6])
        if not -32768<=init<=32767 or not -32768<=checksum<=65535:
            raise ValueError('ADC_INITIAL_OR_CHECKSUM_INVALID')
        if int(x[4])!=0 or int(x[7])!=0:
            raise ValueError('ADC_ZERO_OR_BLOCK_LAYOUT_UNSUPPORTED')
        signals.append(Signal(signal,m.group(3),gain,baseline,init,checksum))
    if {s.name for s in signals}!=set(EXPECTED) or len({s.name for s in signals}) != len(signals):
        raise ValueError('DUPLICATE_OR_MISSING_CHANNEL')
    return Record(header.parent/(name+'.dat'),name,int(fs),int(n),tuple(signals))

def read(record: Record) -> np.ndarray:
    """Return validated interleaved signed ADC samples. Do not compact missing."""
    if record.file.stat().st_size != 2*record.n*len(record.signals):
        raise ValueError('DATA_LENGTH_INCONSISTENT')
    a=np.memmap(record.file,mode='r',dtype='<i2',shape=(record.n,len(record.signals)))
    check=np.sum(a,axis=0,dtype=np.int64) & 65535
    if not np.array_equal(check,[s.checksum & 65535 for s in record.signals]):
        raise ValueError('CHECKSUM_INCONSISTENT')
    if not np.array_equal(a[0],[s.init for s in record.signals]):
        raise ValueError('INITIAL_ADC_INCONSISTENT')
    return a

def write_csv(header: Path, dest: Path) -> None:
    """One export-clock record; no event inference or physical calibration certification."""
    r=parse_header(header)
    if dest.resolve() in (header.resolve(),r.file.resolve()) or dest.exists() or dest.is_symlink():
        raise ValueError('OUTPUT_MUST_BE_NEW')
    a=read(r)
    col={s.name:i for i,s in enumerate(r.signals)}
    mi=col['marker']
    with dest.open('x',encoding='utf-8',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(['sample_index','declared_elapsed_seconds','marker_adc','marker_NU_UNINTERPRETED']+
                   [s.name+'_declared_'+s.unit.replace('/','_per_') for s in r.signals if s.name!='marker'])
        for start in range(0,r.n,8192):
            raw=np.asarray(a[start:min(start+8192,r.n)])
            physical=(raw.astype(np.float64)-np.asarray([s.baseline for s in r.signals]))/np.asarray([s.gain for s in r.signals])
            for offset,row in enumerate(raw):
                i=start+offset
                decoded=['' if value==-32768 else format(float(physical[offset,j]),'.17g')
                         for j,value in enumerate(row)]
                # Raw signed ADC sentinel is retained, physical missing is blank.
                w.writerow([i,format(i//r.fs+(i%r.fs)/r.fs,'.3f'),int(row[mi]),decoded[mi]]+
                           [decoded[j] for j in range(len(row)) if j!=mi])
