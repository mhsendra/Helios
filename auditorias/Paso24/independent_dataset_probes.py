import json,shutil,sys,unittest,tempfile
from pathlib import Path
P23=Path(__file__).resolve().parents[1]/'Paso23'; ROOT=P23/'synthetic_dataset'
sys.path.insert(0,str(P23))
from validator.dataset_validator import validate_dataset
class DatasetProbes(unittest.TestCase):
 def clone(self,name):
  parent=Path(tempfile.mkdtemp(prefix='helios_probe_'))
  self.addCleanup(shutil.rmtree,parent,ignore_errors=True)
  dest=parent/name
  shutil.copytree(ROOT,dest)
  return dest
 def test_duplicate_source_ids_are_not_reported(self):
  d=self.clone('probe_duplicate_source_ids')
  src=d/'sources'/'src_02.json'; x=json.loads(src.read_text(encoding='utf-8')); x['source_id']='src_01';src.write_text(json.dumps(x),encoding='utf-8')
  scene=d/'annotations'/'scene_02.json'; x=json.loads(scene.read_text(encoding='utf-8'))
  def rename(v):
   if isinstance(v,dict):
    for k,w in v.items():
     if k in ('source_id',) and w=='src_02':v[k]='src_01'
     elif k=='source_ids' and isinstance(w,list):v[k]=['src_01' if z=='src_02' else z for z in w]
     else:rename(w)
   elif isinstance(v,list):
    for w in v:rename(w)
  rename(x);scene.write_text(json.dumps(x),encoding='utf-8')
  mp=d/'manifests'/'dataset_manifest.json';m=json.loads(mp.read_text(encoding='utf-8'))
  for c in m['cases']:
   if c['scene_id']=='scene_02':c['source_id']='src_01'
  mp.write_text(json.dumps(m),encoding='utf-8')
  result=validate_dataset(d,schema_dir=P23/'schemas',compare_masks=False)
  self.assertNotIn('source_id_duplicate',[e['code'] for e in result['errors']])
  self.assertEqual(result['status'],'PASS',result['errors'][:5])
 def test_manifest_case_file_paths_are_not_checked(self):
  d=self.clone('probe_manifest_case_paths')
  mp=d/'manifests'/'dataset_manifest.json';m=json.loads(mp.read_text(encoding='utf-8'))
  c=next(x for x in m['cases'] if x['scene_id']=='scene_01');c['annotation_file']='../../outside/forged.json';c['image_file']='../../outside/forged.png'
  mp.write_text(json.dumps(m),encoding='utf-8')
  result=validate_dataset(d,schema_dir=P23/'schemas',compare_masks=False)
  self.assertEqual(result['status'],'PASS',result['errors'][:5])
if __name__=='__main__':unittest.main(verbosity=2)
