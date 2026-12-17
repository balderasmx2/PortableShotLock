"""Desktop entry. Local input selection, progress and saved cases."""
import subprocess, sys, webbrowser
from pathlib import Path
from tempfile import NamedTemporaryFile
ROOT=Path(__file__).resolve().parent
RUNS=ROOT/'runs'

def choose(*args):
    proc=subprocess.run(['zenity','--title=Portable ShotLock',*args],capture_output=True,text=True)
    if proc.returncode:raise SystemExit(proc.returncode!=1)
    return proc.stdout.rstrip('\n')

def start(paths):
    RUNS.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=RUNS,prefix='ingest-',suffix='.log',mode='w+') as log:
        progress=subprocess.Popen(['zenity','--progress','--title=Portable ShotLock','--text=Preparing frames and checking timing…','--pulsate','--auto-close','--no-cancel'],stdin=subprocess.PIPE)
        try:
            proc=subprocess.run([str(ROOT/'.venv/bin/python'),'-B',str(ROOT/'demo.py'),*paths],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        finally:
            progress.stdin.close()
            progress.wait()
        log.seek(0)
        lines=log.read().splitlines()
        if proc.returncode or not lines or not lines[-1].startswith('file:'):
            error=Path(log.name+'.failed')
            error.write_text('\n'.join(lines))
            choose('--error','--no-markup','--text=Could not prepare the selected media. Check '+str(error))
            raise SystemExit(1)
        return lines[-1]

def main():
    if sys.argv[1:]==['--install']:
        apps=Path.home()/'.local/share/applications'
        apps.mkdir(parents=True,exist_ok=True)
        target=apps/'portable-shotlock.desktop'
        if target.exists() and 'X-ShotLock=true' not in target.read_text():raise SystemExit('Launcher name occupied')
        if any(ch in str(ROOT) for ch in ('"','%','\\','\n','`','$')):raise SystemExit('Use a simple directory name')
        target.write_text('[Desktop Entry]\nName=Portable ShotLock\nType=Application\nX-ShotLock=true\nIcon=video-x-generic\nCategories=AudioVideo;Video;\nExec=/usr/bin/python3 -I -B "'+str(ROOT/'launch.py')+'"\n')
        print(target);return
    action=choose('--list','--width=510','--height=300','--text=What would you like to review?','--column=Action','--column=Workflow','Open footage','Choose one or more local takes','Try demo','Wardrobe and prop continuity','Recent cases','Return to a saved investigation')
    if action=='Recent cases':
        cases=sorted(RUNS.glob('continuity-*/index.html'),key=lambda p:p.stat().st_mtime,reverse=True)
        if not cases:choose('--info','--text=No cases yet. Start with Try demo.');return
        names={p.parent.name:p for p in cases}
        case=choose('--list','--width=510','--height=340','--column=Case','--column=Status',*[s for k,p in names.items() for s in (k,'Reviewed' if (p.parent/'events.jsonl').exists() and '"decision":' in (p.parent/'events.jsonl').read_text() else 'Open')])
        url=names[case].as_uri()
    elif action=='Try demo':url=start([])
    elif action=='Open footage':
        paths=choose('--file-selection','--multiple','--separator=\x1f','--file-filter=Video | *.mp4 *.MP4 *.mov *.MOV *.mkv *.MKV').split('\x1f')
        if not all(Path(p).is_file() for p in paths):return
        url=start(paths)
    else:return
    if not webbrowser.open(url):choose('--info','--no-markup','--text='+url)
if __name__=='__main__':main()
