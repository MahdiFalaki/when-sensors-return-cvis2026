import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import candidate_decode
class _Tensor:
 def __init__(self,shape,data):self.shape=shape;self.data=data
 def __getitem__(self,key):return self.data.get(key,0.0)
class DecoderTests(unittest.TestCase):
 def test_recorded_scalar_map_box(self):
  a={'raw_response':_Tensor((1,1,2,2),{}),'offset_map':_Tensor((1,2,2,2),{}),'size_map':_Tensor((1,2,2,2),{(0,0,0,1):.5,(0,1,0,1):.25})}
  capture={'input_size':100,'resize_factor':1,'previous_box':[40,40,20,20],'image_shape':[100,100,6]}
  x,y,w,h=candidate_decode.box_at(a,capture,1)
  for a,b in zip((x,y,w,h),(25,0,50,12.5)):self.assertAlmostEqual(a,b)
 def test_inclusive_iou_and_center(self):
  q,e=candidate_decode.qe([0,0,10,10],[5,0,10,10]);self.assertAlmostEqual(q,1/3);self.assertEqual(e,5)
if __name__=='__main__':unittest.main()
