import json, sys, unittest
from pathlib import Path
P23=Path(__file__).resolve().parents[1]/'Paso23'
sys.path.insert(0,str(P23))
from jsonschema import Draft202012Validator, FormatChecker
from validator.schema_validator import SchemaCatalog
from validator.reference_validator import validate_references
from validator.state_validator import validate_version_chain
from validator.geometry_validator import validate_geometry
from validator.topology_validator import validate_scene_topology
SCHEMAS=P23/'schemas'; FIX=P23/'synthetic_dataset'/'adversarial_cases'
def square(x0,y0,x1,y1): return {'type':'Polygon','coordinates':[[[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]]]}
class IndependentAudit(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.catalog=SchemaCatalog(SCHEMAS)
 def test_all_ten_schema_files_meta_validate(self):
  self.assertEqual(len(list(SCHEMAS.glob('*.schema.json'))),10)
  for p in SCHEMAS.glob('*.schema.json'):
   s=json.loads(p.read_text(encoding='utf-8')); Draft202012Validator.check_schema(s)
  self.assertEqual(self.catalog.validate_all_schemas()['errors'],[])
 def test_cross_document_refs_resolve_offline(self):
  self.assertEqual(self.catalog.validate_all_schemas()['schema_count'],10)
  self.assertFalse(any(d.code=='ref_unresolved' for d in self.catalog.schema_diagnostics))
 def test_formally_valid_scene_can_have_dangling_building_reference(self):
  case=json.loads((FIX/'missing_building_reference.json').read_text(encoding='utf-8')); scene=case['scene']
  self.assertEqual(self.catalog.validate(scene,'scene'),[])
  codes={d['code'] for d in validate_references(scene,{'src_fixture'})}
  self.assertIn('building_reference_missing',codes)
 def test_reference_api_without_catalog_accepts_unknown_source(self):
  scene={'scene_id':'s','source_id':'does_not_exist','buildings':[],'roofs':[],'facets':[],'elements':[],'uncertainties':[],'events':[]}
  codes={d['code'] for d in validate_references(scene)}
  self.assertNotIn('scene_source_missing',codes) # observed false negative: fallback assumes own source exists
 def test_event_history_uses_array_order_not_timestamp(self):
  newer={'event_id':'review','entity_type':'RoofRegion','entity_id':'r','new_version_id':'v2','previous_version_id':'v1','from_status':'PROVISIONAL','to_status':'REVIEWED','author_id':'a','reviewer_id':'b','timestamp_utc':'2026-02-02T00:00:00Z'}
  older={'event_id':'draft','entity_type':'RoofRegion','entity_id':'r','new_version_id':'v1','previous_version_id':None,'from_status':'DRAFT','to_status':'PROVISIONAL','author_id':'a','timestamp_utc':'2026-02-01T00:00:00Z'}
  events=[newer,older]
  self.assertEqual(validate_version_chain(events),[])
  scene={'scene_id':'s','source_id':'src','buildings':[],'roofs':[{'roof_id':'r','annotation_status':'PROVISIONAL','review_status':{'status':'not_reviewed'},'annotation_event_ids':['review','draft']}],'facets':[],'elements':[],'uncertainties':[],'events':events}
  codes={d['code'] for d in validate_references(scene)}
  self.assertNotIn('state_history_inconsistent',codes) # timestamp says current state REVIEWED, code accepts PROVISIONAL
 def test_shapely_distinguishes_touch_overlap_gap_and_invalid(self):
  base={'roofs':[{'roof_id':'r','geometry':square(0,0,10,10)}],'elements':[],'uncertainties':[],'boundaries':[]}
  touch={**base,'facets':[{'facet_id':'f1','roof_id':'r','geometry':square(0,0,5,10)},{'facet_id':'f2','roof_id':'r','geometry':square(5,0,10,10)}]}
  self.assertNotIn('facet_overlap',[e['code'] for e in validate_scene_topology(touch,10,10)['errors']])
  overlap={**base,'facets':[{'facet_id':'f1','roof_id':'r','geometry':square(0,0,6,10)},{'facet_id':'f2','roof_id':'r','geometry':square(5,0,10,10)}]}
  self.assertIn('facet_overlap',[e['code'] for e in validate_scene_topology(overlap,10,10)['errors']])
  gap={**base,'facets':[{'facet_id':'f1','roof_id':'r','geometry':square(0,0,4,10)},{'facet_id':'f2','roof_id':'r','geometry':square(6,0,10,10)}]}
  self.assertIn('facet_coverage_gap',[e['code'] for e in validate_scene_topology(gap,10,10)['errors']])
  bad={'type':'Polygon','coordinates':[[[0,0],[4,4],[0,4],[4,0],[0,0]]]}
  self.assertIn('geometry_invalid_topology',[e['code'] for e in validate_geometry(bad,10,10)])
 def test_partial_auxiliary_element_is_warning_only(self):
  s={'roofs':[{'roof_id':'r','geometry':square(0,0,5,5)}],'facets':[],'elements':[{'element_id':'e','roof_id':'r','geometry':square(4,4,7,7)}],'uncertainties':[]}
  result=validate_scene_topology(s,10,10)
  self.assertFalse(result['errors']); self.assertIn('element_partially_outside_roof',[w['code'] for w in result['warnings']])
 def test_ring_closure_is_not_enforced_by_schema_but_geometry_layer_rejects(self):
  # The geometry contract has minItems but does not state first==last; this checks the divided responsibility.
  case=json.loads((FIX/'missing_building_reference.json').read_text(encoding='utf-8')); roof=case['scene']['roofs'][0]
  roof['geometry']={'type':'Polygon','coordinates':[[[0,0],[4,0],[4,4],[0,4]]]}
  self.assertEqual(self.catalog.validate(roof,'roof_region'),[])
  self.assertIn('ring_not_closed',[e['code'] for e in validate_geometry(roof['geometry'],8,8)])
if __name__=='__main__': unittest.main(verbosity=2)

