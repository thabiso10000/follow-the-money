import json, re, glob
from collections import Counter

PROVINCES = ["Eastern Cape", "Free State", "Gauteng", "KwaZulu-Natal",
             "KwaZulu Natal", "Limpopo", "Mpumalanga", "Northern Cape",
             "North West", "Western Cape"]

def get(d, name, default=None):
    if not isinstance(d, dict):
        return default
    for k, v in d.items():
        if k.lower() == name.lower():
            return v
    return default

def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v, f"{path}[]")
    else:
        yield path, obj

files = sorted(f for f in glob.glob("*.json") if re.fullmatch(r"010[1-7]2026\.json", f))

all_releases = []
for path in files:
    with open(path, encoding="utf-8") as f:
        rels = get(json.load(f), "Releases", [])
    aw = sum(1 for r in rels if get(r, "awards"))
    print(f"{path}: {len(rels)} releases, {aw} with awards")
    all_releases += rels
print("TOTAL releases:", len(all_releases))

# 1. Where do province names appear?
hits = Counter()
examples = {}
for r in all_releases:
    for p, v in walk(r):
        if "contact" in p.lower() or not isinstance(v, str):
            continue
        for prov in PROVINCES:
            if prov.lower() in v.lower():
                hits[p] += 1
                examples.setdefault(p, v[:90])
print("\n--- WHERE PROVINCE NAMES APPEAR (path: count) ---")
if not hits:
    print("No province names found anywhere.")
for p, n in hits.most_common(15):
    print(f"{p}: {n}   e.g. {examples[p]!r}")

# 2. Tender keys + a buyer party (no contact details)
sample = next(r for r in all_releases if get(r, "awards"))
print("\n--- TENDER KEYS ---")
print(list(get(sample, "tender", {}).keys()))
print("\n--- BUYER PARTY ---")
for p in get(sample, "parties", []):
    if "buyer" in (p.get("roles") or []):
        print({"name": p.get("name"), "roles": p.get("roles"),
               "address": p.get("address")})
print("\nBUYER OBJECT:", get(sample, "buyer"))