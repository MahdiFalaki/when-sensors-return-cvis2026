import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import protocol
class ProtocolTests(unittest.TestCase):
 def test_timing_and_intervention_boundaries(self):
  s,r,end=protocol.schedule(375);self.assertEqual((s,r,end),(125,145,245))
  self.assertIsNone(protocol.blacked_out('RGB_BLACKOUT',s-1,s,r));self.assertEqual(protocol.blacked_out('RGB_BLACKOUT',s,s,r),'rgb');self.assertEqual(protocol.blacked_out('THERMAL_BLACKOUT',r-1,s,r),'thermal');self.assertIsNone(protocol.blacked_out('THERMAL_BLACKOUT',r,s,r))
 def test_state_boundaries(self):
  self.assertEqual(protocol.state(.5,20),'adequate');self.assertEqual(protocol.state(.2,20),'intermediate');self.assertEqual(protocol.state(.1999,20),'failed');self.assertEqual(protocol.state(.9,20.01),'failed')
 def test_dual_ground_truth_and_inclusive_iou(self):
  q,e=protocol.overlap_and_error((0,0,10,10),(5,0,10,10),(0,0,10,10));self.assertEqual((q,e),(1.,0.))
  q,e=protocol.overlap_and_error((0,0,10,10),(5,0,10,10),(5,0,10,10));self.assertAlmostEqual(q,1/3);self.assertEqual(e,5)
 def test_candidate_partition(self):
  self.assertEqual(protocol.candidate_case('failed',True,True),'A');self.assertEqual(protocol.candidate_case('failed',False,True),'B');self.assertEqual(protocol.candidate_case('failed',False,False),'C')
  with self.assertRaises(ValueError):protocol.candidate_case('failed',True,False)

class GeometryAndEpisodesTests(unittest.TestCase):
 def test_source_crop_clipping(self):
  self.assertEqual(protocol.crop_support((5,5,4,4),(-5,-5,12,12),(10,10)),'full')
  self.assertEqual(protocol.crop_support((8,8,4,4),(-5,-5,12,12),(10,10)),'partial')
  self.assertEqual(protocol.crop_support((11,11,1,1),(-5,-5,12,12),(10,10)),'absent')
 def test_confirmed_failure_recovery_and_relapse(self):
  events,b=protocol.episodes('BBBBBIHHHHHBBBBB',100)
  self.assertEqual(events,[{'onset':100,'confirmation':104,'first_healthy':106,'recovery_confirmation':110},{'onset':111,'confirmation':115,'first_healthy':None,'recovery_confirmation':None}]);self.assertIsNone(b)
 def test_truncated_boundary(self):
  e,b=protocol.episodes('HHHBBB',10);self.assertEqual(e,[]);self.assertEqual(b,13)

if __name__=='__main__':unittest.main()
