from pathlib import Path
import csv,json
R=Path(__file__).resolve().parents[1];D=R/"synthetic_dataset/adversarial_cases";rows=[]
for p in sorted(D.glob("*.json")):
 d=json.loads(p.read_text(encoding="utf-8"));rows.append((d["case_id"],d["expected_validation"],";".join(d["expected_codes"]),";".join(d["expected_warnings"]),d["description"]))
with (R/"reports/adversarial_coverage.csv").open("w",encoding="utf-8",newline="") as f:
 w=csv.writer(f);w.writerow(["case_id","expected_validation","expected_codes","expected_warnings","description"]);w.writerows(rows)
valid=sum(x[1]=="valid" for x in rows);invalid=len(rows)-valid
report={"case_count":len(rows),"expected_valid":valid,"expected_invalid":invalid,"valid_with_warnings":sum(bool(x[3]) for x in rows),"cases":rows}
(R/"reports/adversarial_coverage.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("adversarial coverage",{"cases":len(rows),"valid":valid,"invalid":invalid,"valid_with_warnings":report["valid_with_warnings"]})
