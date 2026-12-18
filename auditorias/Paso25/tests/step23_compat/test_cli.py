import json,subprocess,sys
from pathlib import Path
P25=Path(__file__).resolve().parents[2]
R=P25.parent/"Paso23"
def run(*args):
 mapped=[]
 for arg in args:
  if arg=="schemas":arg=str(R/"schemas")
  elif arg=="synthetic_dataset":arg=str(R/"synthetic_dataset")
  elif arg=="synthetic_dataset/sources/src_01.json":arg=str(R/"synthetic_dataset/sources/src_01.json")
  elif arg=="tests/test_geometry_semantics.py":arg="tests/step23_compat/test_geometry_semantics.py"
  mapped.append(arg)
 return subprocess.run([sys.executable,"-m","validator.cli",*mapped],cwd=P25,capture_output=True,text=True)
def test_cli_schema_and_dataset_commands():
 x=run("validate-schema","--schemas","schemas")
 assert x.returncode==0 and json.loads(x.stdout)["schema_count"]==10
 y=run("validate","--dataset","synthetic_dataset")
 assert y.returncode==0 and json.loads(y.stdout)["summary"]["scenes"]==20
 z=run("validate-geometry","--dataset","synthetic_dataset")
 assert z.returncode==0
def test_cli_document_invalid_and_report(tmp_path):
 good=run("validate-document","--document","synthetic_dataset/sources/src_01.json","--schema","source_image.schema.json","--schemas","schemas")
 assert good.returncode==0
 bad=tmp_path/"bad.json";bad.write_text('{"schema_version":"1.0.0"}')
 result=subprocess.run([sys.executable,"-m","validator.cli","validate-document","--document",str(bad),"--schema","source_image.schema.json","--schemas",str(R/"schemas")],cwd=P25,capture_output=True,text=True)
 payload=json.loads(result.stdout)
 assert result.returncode==1 and payload["schema_errors"]
 assert {"layer","severity","code","message","file","instance_path","schema_path","details"}<=set(payload["schema_errors"][0])
 report=run("report","--dataset","synthetic_dataset","--output",str(tmp_path/"report"))
 assert report.returncode==0
 assert json.loads((tmp_path/"report/validation.json").read_text())["status"]=="PASS"
def test_cli_propose_repair_writes_separate_output(tmp_path):
 geometry={"type":"Polygon","coordinates":[[[1,1],[9,9],[9,1],[1,9],[1,1]]]}
 src=tmp_path/"invalid.json";src.write_text(json.dumps(geometry))
 out=tmp_path/"proposal.json"
 result=run("propose-repair","--geometry-file",str(src),"--output",str(out))
 assert result.returncode==0
 assert json.loads(src.read_text())==geometry
 proposal=json.loads(out.read_text());assert proposal["proposal_valid"] and proposal["original_valid"] is False
def test_cli_rasterization_creates_separate_masks(tmp_path):
 result=run("rasterize","--dataset","synthetic_dataset","--output",str(tmp_path/"masks"))
 payload=json.loads(result.stdout)
 assert result.returncode==0 and payload["mask_count"]==20
 assert len(list((tmp_path/"masks").glob("*.png")))==20

def test_cli_test_command_runs_a_targeted_pytest_file():
 result=run("test","--tests-path","tests/test_geometry_semantics.py")
 assert result.returncode==0,result.stdout+result.stderr

def test_documented_repair_fixture_is_accepted_by_cli(tmp_path):
 source=R/"tests/fixtures/invalid_bowtie.json";out=tmp_path/"repair.json"
 result=run("propose-repair","--geometry-file",str(source),"--output",str(out))
 assert result.returncode==0 and json.loads(out.read_text())["proposal_valid"]
