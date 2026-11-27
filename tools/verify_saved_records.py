"""Optional verification against locally held, sealed research records; no inference."""
import argparse,csv,gzip,hashlib,json,math,sys,zipfile
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import candidate_decode,protocol

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def require(ok,message):
 if not ok:raise ValueError(message)
def close(a,b,tol=1e-8):return math.isclose(float(a),float(b),rel_tol=0,abs_tol=tol)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--research-root',type=Path,required=True);p.add_argument('--dataset-root',type=Path,required=True);a=p.parse_args();root=a.research_root
 n=root/'cvis2026_paper/POST_RUN6H_ANALYSIS_20261105_v1';seal=n/'FINAL_ANALYSIS_SEAL.json'
 require(sha(seal)=='1082f66b4e280429bc095d40a2d6b92c8d1cba2598985c6075d3f84a00a875c9','RUN6H seal hash mismatch');ss=json.loads(seal.read_text());manifest=n/'AUDIT_MANIFEST.json';require(sha(manifest)==ss['audit_manifest_sha256'],'RUN6H audit hash mismatch');m=json.loads(manifest.read_text())
 index=n/'ACCEPTED_PHYSICAL_INDEX.csv';require(sha(index)==ss['output_hashes']['ACCEPTED_PHYSICAL_INDEX.csv'],'index hash mismatch')
 rows=list(csv.DictReader(index.open()));rows=[r for r in rows if r['sequence']=='boyss'];require(len(rows)==12,'boyss panel must have 12 runs')
 gts=[]
 for name in ('visible.txt','infrared.txt'):
  path=a.dataset_root/'boyss'/name;matches=[v for k,v in m['inputs'].items() if k.endswith('/boyss/'+name)];require(len(matches)==1 and sha(path)==matches[0],'annotation hash mismatch');gts.append(np.loadtxt(path,delimiter=',',ndmin=2)[176])
 checks=0;cells=0
 for r in rows:
  part=r['physical_path'].split('/CVIS_RUN6H_PREP/',1);require(len(part)==2,'unexpected indexed run path');run=root/'CVIS_RUN6H_PREP'/part[1];base=run/'response_captures/frame_0176';capfile=base.with_suffix('.json');tensor=base.with_suffix('.npz')
  for f in (capfile,tensor):
   key=next((k for k in m['inputs'] if k.endswith('/CVIS_RUN6H_PREP/'+part[1]+'/response_captures/'+f.name)),None);require(key is not None and sha(f)==m['inputs'][key],'capture hash mismatch')
  cap=json.loads(capfile.read_text());npz=np.load(tensor,allow_pickle=False);grid=npz['raw_response'].shape[-1];require(grid==(14 if r['tracker'] in ('sutrack','uetrack') else 16),'unexpected response grid')
  ref=n/'chunks'/f"{r['run_id']}.json";name='chunks/'+ref.name;require(sha(ref)==m['outputs'][name],'saved scalar chunk hash mismatch');rec=next(x for x in json.loads(ref.read_text())['frames'] if x['frame']==176)
  raw=int(npz['raw_response'].argmax());native=int(npz['post_response'].argmax());require(raw==cap['raw_argmax_flat'] and native==cap['post_argmax_flat'],'response selection mismatch')
  qualities=[]
  for k in range(grid*grid):
   box=candidate_decode.box_at(npz,cap,k);q,e=protocol.overlap_and_error(box,*gts);u=candidate_decode.qe(box,gts[0]);v=candidate_decode.qe(box,gts[1]);require(close(q,max(u[0],v[0])) and close(e,min(u[1],v[1])),'scalar metric mismatch');qualities.append((q,e))
  qs=[x[0] for x in qualities];best=max(range(len(qs)),key=qs.__getitem__);adequate=[protocol.state(q,e)=='adequate' for q,e in qualities];not_bad=[protocol.state(q,e)!='failed' for q,e in qualities];rawq,rawe=qualities[raw];bestq,beste=qualities[best]
  require(close(rawq,rec['raw_q']) and close(rawe,rec['raw_e']) and close(bestq,rec['oracle_q']) and close(beste,rec['oracle_e']),'decoded q/e mismatch')
  require(sum(adequate)==rec['healthy_cells'] and any(not_bad)==rec['any_NOT_BAD'],'candidate count mismatch')
  actual=protocol.candidate_case('failed',adequate[raw],any(adequate)) if rec['native_BAD'] else 'NOT_NATIVE_BAD';require(actual==rec['case'],'case mismatch')
  require(protocol.crop_support(gts[0],cap['crop_integer_xyxy'],cap['image_shape'])==rec['support'],'crop support mismatch')
  cells+=grid*grid;checks+=1
 # Verify the saved state and candidate-C predicates on the independently retained original 36,000 frame rows.
 framesfile=root/'cvis2026_paper/V4_20261027/reproducibility/verified_frames.json.gz'
 require(sha(framesfile)=='a8706c848807e047270bdc1f6b1f09e548c53b26a4a30d187875d2f45d39bc22','retained frame hash mismatch')
 with gzip.open(framesfile,'rt') as f: frames=json.load(f)
 require(len(frames)==36000,'retained frame count mismatch')
 for f in frames:
  native=protocol.state(f['native_q'],f['native_e']);require((native=='failed')==f['native_BAD'],'retained native state mismatch')
  require((f['healthy_cells']>0)==f['any_HEALTHY'],'retained adequate count mismatch')
  require((protocol.state(f['oracle_q'],f['oracle_e'])=='failed')==f['oracle_BAD'],'retained oracle state mismatch')
  if f['native_BAD']:require((f['case']=='C')==(not f['any_HEALTHY']),'retained case C mismatch')
  else:require(f['case']=='NOT_NATIVE_BAD','retained non-failed label mismatch')
 # Numeric final Figure 2 examples and both timeline state/episode sequences.
 zpath=root/'CVIS2026_RGBT_Diagnostic_V5_9.zip';require(sha(zpath)=='05e56e4f44c226af631d896cc8b5a855808dbcc8fcd8425ce56bf9e7f380e922','V5.9 source mismatch')
 with zipfile.ZipFile(zpath) as z:data=json.loads(z.read('figure_provenance/figure_data.json'))
 for f in data['frames']:
  for kind in ('native','best'):
   q,e=protocol.overlap_and_error(f['boxes'][kind],f['boxes']['GT'],f['boxes']['GT']);require(close(q,f[kind+'_q']) and close(e,f[kind+'_e']),'figure q/e mismatch')
  extent=f['image_extent'];shape=(int(extent[2]+.5),int(extent[1]+.5));require((protocol.crop_support(f['boxes']['GT'],f['crop_integer_xyxy'],shape)=='full')==f['full_source_support'],'figure crop mismatch')
 for t in data['timelines']:
  states=['H' if (s:=protocol.state(q,e))=='adequate' else 'B' if s=='failed' else 'I' for q,e in zip(t['q'],t['e'])];require(states==t['states'],'timeline state mismatch');episode,_=protocol.episodes(states,t['R']-20);require(episode==t['episodes'],'episode mismatch')
 print(json.dumps({'status':'PASS','saved_captures':checks,'decoded_cells':cells,'retained_frame_predicates':len(frames),'figure_boxes':len(data['frames'])*2,'figure_timelines':len(data['timelines']),'note':'Sampled saved response arrays and figure evidence; no tracker inference and no claim of full corpus validation.'},indent=2))
if __name__=='__main__':main()
