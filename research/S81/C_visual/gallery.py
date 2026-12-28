"""Human-readable post hoc visual panels; never used as model input."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
R=ROOT/'result'
out=ROOT/'gallery';out.mkdir(exist_ok=True)
labels=['mean','sd','range','abs diff','diff²','2nd diff²','low PSD','high PSD']
for role in ('DEV','HELD'):
    O=np.load(R/f'{role}_observations.npz');A=np.load(R/f'{role}_features.npz')
    for i in (0,1): # fixed index independent of performance
        x=O['raw'][i]; a=A['derived'][i].reshape(3,8,8)
        fig,ax=plt.subplots(2,3,figsize=(14,8),layout='constrained')
        ax[0,0].plot(np.arange(256)/64,x,color='#385d80',lw=.9);ax[0,0].axvspan(3,4,alpha=.18,color='#b96d34');ax[0,0].set(title='Temporal sensor: 256 samples',xlabel='time (s)',ylabel='numeric amplitude')
        h=ax[0,1].imshow(a[0],cmap='magma');fig.colorbar(h,ax=ax[0,1]);ax[0,1].set(title='Micro: block pair distances',xlabel='block',ylabel='block')
        h=ax[0,2].imshow(a[1].T,cmap='viridis',aspect='auto',origin='lower');fig.colorbar(h,ax=ax[0,2]);ax[0,2].set(title='Meso: windowed spectrum',xlabel='time block',ylabel='frequency bin')
        z=a[2];span=np.ptp(z,axis=0);z=(z-np.min(z,axis=0))/np.where(span>0,span,1)
        h=ax[1,0].imshow(z,cmap='cividis',aspect='auto');fig.colorbar(h,ax=ax[1,0]);ax[1,0].set(title='Macro profile (column display scale)',yticks=range(8),yticklabels=[32,48,64,80,112,144,192,256],ylabel='window n',xticks=range(8),xticklabels=labels);ax[1,0].tick_params(axis='x',rotation=45)
        v=A['numeric_tlog'][i,A['numeric'].shape[1]:].reshape(3,30);lo=np.min(np.where(np.isfinite(v),v,np.inf),axis=0);hi=np.max(np.where(np.isfinite(v),v,-np.inf),axis=0);good=np.isfinite(lo)&np.isfinite(hi);W=np.full_like(v,np.nan);W[:,good]=(v[:,good]-lo[good])/np.where(hi[good]>lo[good],hi[good]-lo[good],1)
        h=ax[1,1].imshow(W,cmap='plasma',aspect='auto');fig.colorbar(h,ax=ax[1,1]);ax[1,1].set(title='Typed F3 fields (per column display scale)',xlabel='separate field; two category bits',ylabel='window',yticks=range(3),yticklabels=[64,128,256])
        h=ax[1,2].imshow(O['camera'][i],cmap='gray',aspect='equal',vmin=-1.5,vmax=1.5);fig.colorbar(h,ax=ax[1,2]);ax[1,2].set(title='SIMULATED camera (128 px)',xlabel='pixel x',ylabel='pixel y')
        fig.suptitle(f'S81-C | {role} fixed example {i} | descriptive, NOT model input')
        fig.savefig(out/f'{role}_example_{i}.png',dpi=110);plt.close(fig)
