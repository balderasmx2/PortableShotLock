from pathlib import Path
import json,numpy as np,cv2 as cv,sys

def measure(folder):
 t=json.loads((folder/'trace.json').read_text())
 for v in t['clips']:
  ref=folder/v['id']
  x=np.array([cv.resize(cv.imread(str(p),cv.IMREAD_GRAYSCALE),(128,72),interpolation=cv.INTER_AREA) for p in sorted(ref.glob('*.jpg'))],dtype=np.int16)
  if len(x)!=len(v['pts']): raise ValueError(v['id'])
  a=np.abs(np.diff(x,axis=0)).mean(axis=(1,2))
  offsets=np.diff(v['pts'])
  v['dark']=np.where(x.max(axis=(1,2))<=12)[0].tolist()
  v['cuts']=[i+1 for i,y in enumerate(a) if y>17 and y>3.5*np.median(a[max(0,i-6):i+7])]
  v['small']=[i+1 for i,y in enumerate(a) if y<.35 and i+1 not in v['exact']]
  v['holds']=[i+1 for i,y in enumerate(a) if 0<i<len(a)-1 and y<.55 and min(a[i-1],a[i+1])>1.2 and i+1 not in v['exact']]
  v['mad']=[round(float(y),3) for y in a]
  v['gaps']=(np.where(offsets>1.5*np.median(offsets))[0]+1).tolist()
  v['pts0']=v['pts'][0]
  print(v['id'],len(x),'pts',v['pts0'],'gap',v['gaps'][:10],'exact',v['exact'][:8],v['exact'][-3:],'dark',len(v['dark']),'low',len(v['small']),'hold',len(v['holds']),'cuts',v['cuts'],'dif',np.round(np.percentile(a,[2,10,50,95]),2),flush=True)
 (folder/'metrics.json').write_text(json.dumps(t))
if __name__=='__main__':measure(Path(sys.argv[1]))
