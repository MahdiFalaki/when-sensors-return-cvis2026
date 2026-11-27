import importlib.util,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
HAS_NUMPY=importlib.util.find_spec('numpy') is not None
@unittest.skipUnless(HAS_NUMPY,'NumPy is optional; required only for the original intervention helper')
class InterventionTests(unittest.TestCase):
 def test_preprocessing_blackout_and_boundaries(self):
  import numpy as np
  from interventions import apply_blackout
  rgb=np.full((2,3,3),17,dtype=np.uint8);thermal=np.full((2,3),9,dtype=np.uint16)
  a,b=apply_blackout(rgb,thermal,'RGB_BLACKOUT',5,5,25)
  self.assertTrue(np.array_equal(a,np.zeros_like(rgb)));self.assertTrue(np.array_equal(b,thermal));self.assertIs(b,thermal)
  a,b=apply_blackout(rgb,thermal,'THERMAL_BLACKOUT',24,5,25)
  self.assertIs(a,rgb);self.assertTrue(np.array_equal(b,np.zeros_like(thermal)))
  for frame in (0,4,25):
   a,b=apply_blackout(rgb,thermal,'RGB_BLACKOUT',frame,5,25);self.assertIs(a,rgb);self.assertIs(b,thermal)
  self.assertTrue(np.all(rgb==17));self.assertTrue(np.all(thermal==9))
