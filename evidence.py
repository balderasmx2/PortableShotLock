"""Local frame-level cadence evidence and supervised visual continuity review."""
import json,sys
from pathlib import Path
import cv2 as cv
import numpy as np

def score(im,ref,box):
    x,y,w,h=box
    pad=max(w,h)//2
    l,t=max(0,x-pad),max(0,y-pad)
    if ref.std()<5: return None
    search=im[t:y+h+pad,l:x+w+pad]
    if search.shape[0]<h or search.shape[1]<w:return None
    _,quality,_,(a,b)=cv.minMaxLoc(cv.matchTemplate(search,ref,cv.TM_CCOEFF_NORMED))
    return dict(x=int(a+l),y=int(b+t),corr=round(quality,3),visible=bool(quality>=.7))

def track(folder,clip,seed,start,end,box):
    paths=folder/clip
    def read(k):
        return cv.imread(str(paths/f'{k:05d}.jpg'),0)
    x,y,w,h=box
    if not (0<=start<=seed<=end and x>=0 and y>=0 and min(w,h)>=12):raise ValueError('Invalid tracking request')
    ref=read(seed)[y:y+h,x:x+w]
    if ref.shape!=(h,w):raise ValueError('Patch outside frame')
    return [score(read(i),ref,box) for i in range(start,end+1)]

def assemble(folder):
    t=json.loads((folder/'metrics.json').read_text())
    cards=folder/'cards.json'
    notes=json.loads(cards.read_text()) if cards.exists() else []
    clips={r['id']:r for r in t['clips']}
    for v in clips.values():
        f=folder/v['id']/'native.json'
        v['near']=json.loads(f.read_text())['near'] if f.is_file() else None
        v['blackExact']=sorted(set(v['dark']).intersection(v['exact']))
        for k in ('mad','small','holds','dark'):v.pop(k,None)
        v['copies']=sum(z['id']==v['id'] for z in t['files'])
    for card in notes:
        for point in card['points']:
            c,k=point[:2]
            if c not in clips or not 0<=k<len(clips[c]['pts']):raise ValueError('Bad evidence index')
        if 'track' in card:
            c,k,start,end,box=card['track']
            card['scores']=track(folder,c,k,start,end,box)
    data=dict(id=folder.name,clips=clips,notes=notes,clearance=False,errors=t['errors'])
    if notes and (folder/'exercise.flag').exists():
        from swatches import measure_colors
        data['swatches']=measure_colors(folder,data)
    (folder/'review.json').write_text(json.dumps(data,indent=2))
    if not (folder/'feed.js').exists():
        (folder/'feed.js').write_text('window.receive([]);')
    html=Path(__file__).with_name('continuity.html').read_text()
    (folder/'index.html').write_text(html.replace('__DATA__',json.dumps(data).replace('<',r'\u003c')))
    for q in notes:
        if 'scores' in q:print(q['title'],[q['track'][2]+i for i,a in enumerate(q['scores']) if a and a['visible']][:8],sum(bool(a and a['visible']) for a in q['scores']))
if __name__=='__main__':assemble(Path(sys.argv[1]))
