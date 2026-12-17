import json, unittest, tempfile
from pathlib import Path
from demo import make, run, measure, validate, assemble
from agent import can_review, quality
from swatches import measure_colors

class Demo(unittest.TestCase):
    def test_exercise(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            folder=run(root,make(root))
            measure(folder)
            validate(folder)
            assemble(folder)
            data=json.loads((folder/'review.json').read_text())
            for c in ['V01','V02']:
                self.assertEqual(data['clips'][c]['exact'],[12])
            colors=measure_colors(folder,data)
            self.assertEqual([(r['first'],r['last']) for r in colors['V01']['yellow_chest']],[(0,17),(31,47)])
            self.assertEqual([(r['first'],r['last']) for r in colors['V01']['red_neck']],[(0,32),(46,47)])
            self.assertFalse(colors['V02']['red_neck'])
    def test_guard(self):
        a=dict(view='prop',mode='live')
        b=dict(view='wardrobe-wide',mode='failed')
        self.assertFalse(can_review([a,b],True))
        b['mode']='live'
        self.assertTrue(can_review([a,b],True))
        self.assertEqual(quality("A: Star\nB: Plain\nC: Star"),"Unverified")
        self.assertEqual(quality('A: Same\nB: Same\nC: Same'),'Repeated answer')
