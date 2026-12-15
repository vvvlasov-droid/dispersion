import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
from scipy.stats import f_oneway
from analysis import analyze

class AnalysisTests(unittest.TestCase):
 def test_example(self):
  x=[[22.5,23.1,23.7,23.2],[23.3,24.5,25,24.3],[20.3,20.5,20,20.2],[19,18.8,19.3,22],[18.7,19.8,19.5,21]]
  d=analyze(x,5);self.assertEqual(d['dfe'],12)
  self.assertAlmostEqual(d['sst'],83.5255,places=8)
  self.assertAlmostEqual(d['ssb']+d['ssblocks']+d['sse'],d['sst'])
 def test_linear_model_reference(self):
  rng=np.random.default_rng(624)
  for a,b in [(3,1),(2,3),(3,4)]:
   for blocked in [False,True]:
    r=4;k=a*b;x=rng.normal(size=(k,r))+np.arange(k)[:,None]+np.arange(r)[None,:]*.4
    d=analyze(x.tolist(),a,b,blocked)
    rows=[]
    for i in range(k):
     for j in range(r):rows.append([1]+[int(i==v) for v in range(1,k)]+([int(j==v) for v in range(1,r)] if blocked else []))
    X=np.array(rows);y=x.ravel();beta=np.linalg.lstsq(X,y,rcond=None)[0]
    self.assertAlmostEqual(d['sse'],float(np.sum((y-X@beta)**2)),places=10)
    self.assertAlmostEqual(d['sst'],sum(v['ss'] for v in d['sources'][:-1]),places=10)
    self.assertEqual(d['n']-1,sum(v['df'] for v in d['sources'][:-1]))
    if b==1 and not blocked:self.assertAlmostEqual(d['sources'][0]['F'],float(f_oneway(*x).statistic))
 def test_offset_and_scale(self):
  x=[[1.,2.,4.],[3.,5.,8.],[2.,3.,9.]];d=analyze(x,3)
  shifted=analyze([[v+1e9 for v in row] for row in x],3)
  self.assertAlmostEqual(d['sse'],shifted['sse'])
  scaled=analyze([[v*3 for v in row] for row in x],3)
  self.assertAlmostEqual(scaled['sse'],d['sse']*9)
  self.assertAlmostEqual(scaled['comparisons'][0]['lsd'],d['comparisons'][0]['lsd']*3)
 def test_degenerate_and_invalid(self):
  d=analyze([[2,2],[2,2]],2);self.assertIsNone(d['cv']);self.assertIsNone(d['sources'][0]['F'])
  for x in [[[1,2],[3]],[[1,float('nan')],[2,3]],[[1],[2]]]:
   with self.assertRaises(ValueError):analyze(x,2)
if __name__=='__main__':unittest.main()
