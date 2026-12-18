from __future__ import annotations
from dataclasses import dataclass,asdict
import json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator,FormatChecker
from jsonschema.exceptions import SchemaError
from referencing import Registry,Resource

@dataclass(frozen=True)
class Diagnostic:
    layer:str
    severity:str
    code:str
    message:str
    file:str|None=None
    instance_path:str=""
    schema_path:str=""
    details:Any=None
    def as_dict(self): return asdict(self)

def _pointer(parts):
    return "/" + "/".join(str(x).replace("~","~0").replace("/","~1") for x in parts) if parts else ""

class SchemaCatalog:
    def __init__(self,directory):
        self.directory=Path(directory)
        self.schemas={}
        self.by_id={}
        self.registry=Registry()
        self.schema_diagnostics=[]
        self._load()
    def _load(self):
        for path in sorted(self.directory.glob("*.schema.json")):
            try: schema=json.loads(path.read_text(encoding="utf-8"))
            except Exception as exc:
                self.schema_diagnostics.append(Diagnostic("json_schema","error","schema_json_parse",str(exc),str(path)))
                continue
            name=path.name
            self.schemas[name]=schema
            uri=schema.get("$id")
            if not isinstance(uri,str) or not uri:
                self.schema_diagnostics.append(Diagnostic("json_schema","error","schema_id_missing","Schema must declare a non-empty $id",str(path)))
                continue
            if uri in self.by_id:
                self.schema_diagnostics.append(Diagnostic("json_schema","error","schema_id_duplicate",f"Duplicate $id: {uri}",str(path)))
                continue
            self.by_id[uri]=name
        for uri,name in self.by_id.items():
            schema=self.schemas[name]
            try:
                Draft202012Validator.check_schema(schema)
            except SchemaError as exc:
                self.schema_diagnostics.append(Diagnostic("json_schema","error","schema_invalid",exc.message,str(self.directory/name),_pointer(exc.path),_pointer(exc.schema_path)))
        resources=[]
        for uri,name in self.by_id.items():
            try: resources.append((uri,Resource.from_contents(self.schemas[name])))
            except Exception as exc:
                self.schema_diagnostics.append(Diagnostic("json_schema","error","schema_resource_invalid",str(exc),str(self.directory/name)))
        self.registry=self.registry.with_resources(resources)
        self._check_refs()
    def _check_refs(self):
        for uri,name in self.by_id.items():
            for ref in _walk_refs(self.schemas[name]):
                try: self.registry.resolver(base_uri=uri).lookup(ref)
                except Exception as exc:
                    self.schema_diagnostics.append(Diagnostic("json_schema","error","ref_unresolved",f"Unresolvable $ref {ref!r}: {exc}",str(self.directory/name),details={"ref":ref}))
    def validator(self,name):
        key=name if name.endswith(".schema.json") else name+".schema.json"
        if key not in self.schemas: raise KeyError(f"Unknown schema {key}")
        return Draft202012Validator(self.schemas[key],registry=self.registry,format_checker=FormatChecker())
    def validate(self,instance,name,file=None):
        out=[]
        try: validator=self.validator(name)
        except Exception as exc:
            return [Diagnostic("json_schema","error","schema_unavailable",str(exc),file).as_dict()]
        for error in sorted(validator.iter_errors(instance),key=lambda e:(list(map(str,e.absolute_path)),e.validator or "")):
            out.append(Diagnostic("json_schema","error",str(error.validator or "schema_violation"),error.message,file,_pointer(error.absolute_path),_pointer(error.absolute_schema_path),error.validator_value).as_dict())
        return out
    def validate_file(self,path,name):
        p=Path(path)
        try: value=json.loads(p.read_text(encoding="utf-8"),parse_constant=_reject_constant)
        except Exception as exc:
            return [Diagnostic("json_document","error","json_parse",str(exc),str(p)).as_dict()],None
        return self.validate(value,name,str(p)),value
    def validate_all_schemas(self):
        return {"schema_count":len(self.schemas),"errors":[x.as_dict() for x in self.schema_diagnostics]}

def _reject_constant(value):
    raise ValueError(f"Non-standard JSON numeric constant {value}")
def _walk_refs(node):
    if isinstance(node,dict):
        if isinstance(node.get("$ref"),str): yield node["$ref"]
        for value in node.values(): yield from _walk_refs(value)
    elif isinstance(node,list):
        for value in node: yield from _walk_refs(value)
def validate_schema_directory(path):
    return SchemaCatalog(path).validate_all_schemas()

