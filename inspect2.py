import json, re, glob

def get(d, name, default=None):
    if not isinstance(d, dict):
        return default
    for k, v in d.items():
        if k.lower() == name.lower():
            return v
    return default

# Only the 7 clean monthly files (skips the duplicate "(1)" file)

files = sorted(f for f in glob.glob("*.json") if re.fullmatch(r"010[1-7]2026\.json", f))
print("Files:", files)

total, awarded = 0, 0
sample = None
for path in files:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    rels = get(data, "Releases", [])
    aw = [r for r in rels if get(r, "awards")]
    print(f"{path}: {len(rels)} releases, {len(aw)} with awards")
    total += len(rels)
    awarded += len(aw)
    if sample is None and aw:
        sample = aw[0]

print(f"\nTOTAL: {total} releases, {awarded} with awards")

print("\n--- TENDER section of a release with awards ---")
tender = dict(get(sample, "tender", {}))
tender.pop("documents", None)  # skip long document lists
print(json.dumps(tender, indent=2, ensure_ascii=False)[:2500])

print("\n--- PARTIES (names, roles and address only; no contact details) ---")
for p in get(sample, "parties", []):
    print({
        "name": p.get("name"),
        "roles": p.get("roles"),
        "address": p.get("address"),
    })