from pathlib import Path
import unittest, subprocess, tempfile, json
from agent import panel, digest
from demo import draw
import cv2 as cv
class Handoff(unittest.TestCase):
    def test_panel(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'V01').mkdir()
            pins=[]
            for i in range(3):
                b=cv.imencode('.jpg',draw(i,False))[1].tobytes()
                pins.append(digest(b))
                (root/'V01'/f'{i:05d}.jpg').write_bytes(b)
            data=dict(clips={'V01':dict(pts=[0,.04,.08])},pins={'V01':pins})
            blob,refs=panel(root,data,'custom-V01:2-V01:0-V01:1')
            self.assertEqual([r['frame'] for r in refs],[2,0,1])
            self.assertEqual(blob[:2],b'\xff\xd8')
            pins[0]='bad'
            with self.assertRaises(ValueError):panel(root,data,'custom-V01:2-V01:0-V01:1')
    def test_no_conda(self):
        proc=subprocess.run(['/usr/bin/python3','-I','-S','-B','agent.py','bad'],capture_output=True,text=True)
        self.assertIn('Invalid case',proc.stderr)
