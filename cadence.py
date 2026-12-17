from pathlib import Path
import subprocess,json,sys, numpy as np
from continuity import digest
def validate(root,skip=0):
    d=json.loads((root/'metrics.json').read_text())
    for v in d['clips'][skip:]:
     a=next(f for f in d['files'] if f['id']==v['id'])
     path=Path(a['path'])
     if digest(path)!=a['sha256']:raise ValueError('Source changed')
     cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-filter_threads','4','-i',str(path),'-map','0:v:0','-an','-vf','signalstats,metadata=mode=print:key=lavfi.signalstats.YDIF:file=-','-fps_mode','passthrough','-f','null','-']
     values=[float(l.split('=')[-1]) for l in subprocess.check_output(cmd,timeout=900).decode().splitlines() if 'YDIF=' in l]
     if len(values)!=len(v['pts']):raise ValueError('Frame count mismatch')
     selected=[i for i in range(1,len(values)-1) if i not in v['dark'] and i not in v['exact'] and i not in v['cuts'] and i+1 not in v['cuts'] and values[i]<1.8 and values[i]<.28*min(values[i-1],values[i+1]) and min(values[i-1],values[i+1])>1.5]
     print(v['id'],len(values),len(selected),selected[:15],flush=True)
     (root/v['id']/'native.json').write_text(json.dumps(dict(cmd=cmd,ydif=values,near=selected)))
