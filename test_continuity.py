from pathlib import Path
import json,subprocess,tempfile,unittest
import numpy as np
from continuity import run
from cadence import validate
from measure import measure
from evidence import assemble, score

class Continuity(unittest.TestCase):
    def test_patch(self):
        img=np.random.default_rng(42).integers(0,255,(96,96),dtype=np.uint8)
        ref=img[20:45,20:45]
        match=score(np.roll(img,5,axis=1),ref,(20,20,25,25))
        self.assertEqual(match['x'],25)
        self.assertTrue(match['visible'])
        self.assertFalse(score(np.zeros_like(img),ref,(20,20,25,25))['visible'])
        self.assertIsNone(score(img,np.zeros_like(ref),(20,20,25,25)))

    def test_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            a,b=root/'a.mkv',root/'b.mkv'
            subprocess.run(['ffmpeg','-v','error','-nostdin','-f','lavfi','-i','testsrc2=s=320x180:r=12:d=1',
                            '-vf','fps=24','-c:v','ffv1',str(a)],check=True)
            b.write_bytes(a.read_bytes())
            folder=run(root/'runs',[a,b])
            measure(folder)
            validate(folder)
            assemble(folder)
            result=json.loads((folder/'review.json').read_text())
            self.assertFalse(result['clearance'])
            self.assertEqual(len(result['clips']),1)
            row=result['clips']['V01']
            self.assertEqual(row['copies'],2)
            self.assertEqual(row['exact'],list(range(1,24,2)))
            self.assertEqual(row['near'],[])
