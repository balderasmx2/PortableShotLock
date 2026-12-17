"""Local continuity desk. Decode each unique video once, keep per-frame evidence."""
import json,subprocess,hashlib,sys,tempfile,time,csv
from pathlib import Path
from fractions import Fraction
import cv2 as cv
import numpy as np

def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()

def run(root,paths):
    root.mkdir(exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='continuity-',dir=root))
    print(folder,flush=True)
    report={'clearance':False,'files':[],'clips':[],'errors':[],'commands':[]}
    def save():
        (folder/'trace.json').write_text(json.dumps(report,indent=2))
    def call(*args):
        cmd=list(map(str,args));report['commands'].append(cmd)
        return subprocess.run(cmd,capture_output=True,check=True,timeout=1200).stdout
    known={}
    for p in paths:
        p=p.resolve(strict=True)
        if not p.is_file() or p.suffix.lower() not in ('.mp4','.mkv','.mov'):raise ValueError('Local video required')
        sha=digest(p)
        code=known.setdefault(sha,f'V{len(known)+1:02d}')
        report['files'].append(dict(id=code,path=str(p),sha256=sha))
        print(code,sha[:9],p.name,flush=True)
        save()
    for code in known.values():
        source=next(f for f in report['files'] if f['id']==code)
        path=Path(source['path'])
        sub=folder/code
        sub.mkdir()
        try:
            probe=json.loads(call('ffprobe','-v','error','-protocol_whitelist','file','-format_whitelist','mov,matroska','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,avg_frame_rate,duration,codec_name','-of','json',path))['streams'][0]
            if int(probe.get('nb_frames',0))>24000 or float(probe.get('duration',0))>600:
                raise ValueError('Limit 10 minutes / 24000 frames per file')
            call('ffmpeg','-nostdin','-v','error','-xerror','-threads','6','-filter_threads','3','-protocol_whitelist','file','-format_whitelist','mov,matroska','-i',path,
                 '-map','0:v:0','-an','-fps_mode','passthrough','-enc_time_base','-1','-c:v','rawvideo','-threads','2','-f','framehash','-hash','sha256',sub/'hashes.txt',
                 '-map','0:v:0','-an','-vf','scale=640:-2:flags=area','-fps_mode','passthrough','-threads','2','-q:v','3','-start_number','0',sub/'%05d.jpg')
            if digest(path)!=source['sha256']:raise ValueError('File changed')
            lines=(sub/'hashes.txt').read_text().splitlines()
            tb=float(Fraction(next(l.split(':')[1].strip() for l in lines if l.startswith('#tb '))))
            rows=[l.split(',') for l in lines if not l.startswith('#')]
            if len(rows)!=int(probe.get('nb_frames',len(rows))) or len(list(sub.glob('*.jpg')))!=len(rows):raise ValueError('Frame count mismatch')
            pts=[round(int(r[2])*tb,6) for r in rows]
            duplicates=[i for i in range(1,len(rows)) if rows[i][-1]==rows[i-1][-1]]
            clip=dict(id=code,name=path.name,meta=probe,pts=pts,exact=duplicates)
            report['clips'].append(clip)
            print(code,len(rows),len(duplicates),'exact',flush=True)
        except Exception as e:
            report['errors'].append(dict(id=code,error=str(e),stderr=getattr(e,'stderr',b'').decode(errors='replace')[-320:]))
        save()
    return folder


def desk(paths):
    from measure import measure
    from cadence import validate
    from evidence import assemble
    root=Path(__file__).resolve().parent/'runs'
    folder=run(root,paths)
    t=json.loads((folder/'trace.json').read_text())
    if not t['clips']:
        raise RuntimeError('No readable clips. See trace.json')
    measure(folder)
    validate(folder)
    assemble(folder)
    print('Private desk',folder/'index.html')
    return 1 if t['errors'] else 0

if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit('Supply local video paths')
    raise SystemExit(desk([Path(f) for f in sys.argv[1:]]))
