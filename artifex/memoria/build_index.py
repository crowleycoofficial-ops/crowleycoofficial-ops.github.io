"""MEMORIA I: versioned bilingual evidence cards from reviewed educational notes."""
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import lab_cases

SELECT=(3,6,7,8,11,15,16,19,21,22,23,24)
KEYWORDS={
3:("bibliométrie citations moyenne médiane distribution","bibliometrics citations mean median distribution"),
6:("résidus erreur quadratique comparaison modèles validation","residuals mean squared error model comparison validation"),
7:("échelle pixels longueur mire métrologie","scale pixels length reference chart metrology"),
8:("jumeau numérique conservation écarts mesures versions","digital twin conservation differences measurements versions"),
11:("publications dates année chronologie séries temporelles","publications dates year chronology time series"),
15:("calibration affine pente régression résidus","calibration affine slope regression residuals"),
16:("humidité climat amplitude conservation valeurs manquantes","humidity climate range conservation missing values"),
19:("bibliométrie couverture notices titres dates complétude","bibliometrics coverage records titles dates completeness"),
21:("médiane moyenne valeurs atypiques robustesse","median mean outliers robustness"),
22:("biais données manquantes zéro absence","bias missing data zero absence"),
23:("conservation intégrité numérique octets utf-8","preservation digital integrity bytes utf-8"),
24:("archivage scientifique versions rejeu historique","scientific archiving versions replay history")
}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    raw=(ROOT/"notes.json").read_bytes()
    notes={n["id"]:n for n in json.loads(raw)["notes"]}
    report=lab_cases.run()
    assert report["passed"]==report["total"]==24
    cards=[]
    for number in SELECT:
        c=report["cases"][number-1]
        assert c["id"]==f"LF-LAB-{number:03d}" and c["status"]=="PASS"
        note=notes[c["note"]]
        assert len(note["sections"])==3
        for index,section in enumerate(note["sections"],1):
            # Preserve the text and limitations verbatim; source URLs are reference
            # metadata, not claims that this builder has independently read them.
            cards.append({
                "id":f"{note['id']}-{index:02d}",
                "document":note["id"],"case":c["id"],
                "title":note["title"],"heading":section["title"],
                "text":section["text"],"limits":note["limits"],
                "keywords":dict(zip(("fr","en"),KEYWORDS[number])),
                "path":f"notes/{note['slug']}/#part-{index}",
                "version":note["version"],"date":note["date"],
                "status":"editorial-synthesis",
                "references":[note["sources"][i-1] for i in section["refs"]],
                "source_sha256":sha(json.dumps(section,ensure_ascii=False,sort_keys=True).encode()),
                "calculation_status":"reproduced-synthetic"
            })
    assert len(cards)==36 and len({c["id"] for c in cards})==36
    payload={"schema":"oculus.memoria.v1","scope":"Reviewed public educational notes, bilingual excerpts; laboratory calculations reproduced, no physical experiments.","cards":cards}
    body=(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    (out/"cards.json").write_bytes(body)
    (out/"manifest.json").write_text(json.dumps({"schema":"oculus.memoria.manifest.v1","sha256":sha(body),"bytes":len(body),"documents":12,"cards":36,"notes_sha256":sha(raw),"lab_source_sha256":report["source_sha256"]},sort_keys=True)+"\n")
    print("MEMORIA_PASS 12 documents, 36 bilingual cards, 24/24 educational calculations reproduced.")
if __name__=="__main__":
    build(Path(sys.argv[1]))
