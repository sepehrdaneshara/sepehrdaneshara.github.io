"""Refresh publications.json from OpenAlex. Preserves manually curated fields
(title, pdf) for works already in the file; adds new works; updates counts."""
import json, urllib.request, datetime, pathlib

AUTHOR = "A5164127495"
PATH = pathlib.Path(__file__).resolve().parent.parent / "publications.json"

def get(url):
    with urllib.request.urlopen(url) as r:
        return json.load(r)

current = json.loads(PATH.read_text(encoding="utf-8"))
by_id = {w["openalex"]: w for w in current["works"]}

data = get(f"https://api.openalex.org/works?filter=author.id:{AUTHOR}&per-page=200&sort=publication_year:desc")
works = []
for w in data["results"]:
    oid = w["id"]
    old = by_id.get(oid)
    if old:
        old["cited_by"] = w.get("cited_by_count", 0)
        works.append(old)
        continue
    doi = (w.get("doi") or "").replace("https://doi.org/", "") or None
    oa = (w.get("best_oa_location") or {}).get("pdf_url")
    works.append({
        "title": w["title"],
        "year": w["publication_year"],
        "type": w["type"],
        "authors": [a["author"]["display_name"] for a in w["authorships"]],
        "doi": doi,
        "pdf": oa,
        "openalex": oid,
        "cited_by": w.get("cited_by_count", 0),
    })

works.sort(key=lambda x: -x["year"])
current["works"] = works
current["updated"] = datetime.date.today().isoformat()
current["author"]["works_count"] = len(works)
current["author"]["cited_by_count"] = sum(w["cited_by"] for w in works)
PATH.write_text(json.dumps(current, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"{len(works)} works")
