import sys,unittest
from pathlib import Path
P23=Path(__file__).resolve().parents[1]/'Paso23';sys.path.insert(0,str(P23))
from validator.reference_validator import validate_references
class SemanticProbes(unittest.TestCase):
 def test_adjudication_accepts_same_version_twice(self):
  base={'event_id':'e1','entity_type':'RoofRegion','entity_id':'r','new_version_id':'v1','previous_version_id':None,'author_id':'a'}
  adjud={'event_id':'e2','entity_type':'RoofRegion','entity_id':'r','new_version_id':'v2','previous_version_id':'v1','author_id':'a','from_status':'REVIEWED','to_status':'ADJUDICATED','adjudicator_id':'c','conflict_id':'conflict','compared_version_ids':['v1','v1']}
  scene={'scene_id':'s','source_id':'src','buildings':[],'roofs':[{'roof_id':'r','source_id':'src','annotation_status':'ADJUDICATED','review_status':{'status':'adjudicated'},'annotation_event_ids':['e1','e2']}],'facets':[],'elements':[],'uncertainties':[],'events':[base,adjud]}
  self.assertEqual(validate_references(scene),[])
 def test_roof_source_need_not_be_one_of_building_sources(self):
  scene={'scene_id':'s','source_id':'src1','buildings':[{'building_id':'b','source_ids':['src2']}],'roofs':[{'roof_id':'r','source_id':'src1','building_ids':['b']}],'facets':[],'elements':[],'uncertainties':[],'events':[]}
  self.assertEqual(validate_references(scene,{'src1','src2'}),[])
if __name__=='__main__':unittest.main(verbosity=2)

