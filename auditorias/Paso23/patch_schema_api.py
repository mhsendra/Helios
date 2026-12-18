from pathlib import Path
p=Path(__file__).parent/"validator/schema_validator.py"
s=p.read_text(encoding="utf-8-sig")
s=s.replace('return [Diagnostic("json_document","error","json_parse",str(exc),str(p)).as_dict()]','return [Diagnostic("json_document","error","json_parse",str(exc),str(p)).as_dict()],None')
p.write_text(s,encoding="utf-8")
