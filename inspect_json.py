import json
from collections import Counter

PATH = "01012026.json"

def get(d, name, default=None):
    """Case-insensitive dict lookup."""
    if not isinstance(d, dict):
        return default
    for k, v in d.items():
        if k.lower() == name.lower():
            return v
    return default

with open(PATH, encoding="utf-8") as f:
    data = json.load(f)

print("PageNumber:", get(data, "PageNumber"))
print("PageSize:", get(data, "PageSize"))
print("TotalRecords:", get(data, "TotalRecords"))
print("TotalPages:", get(data, "TotalPages"))
print("Links:", get(data, "Links"))

releases = get(data, "Releases", [])
print("\nReleases in this file:", len(releases))

if not releases:
    print("Still empty. Send me this output.")
    raise SystemExit

first = releases[0]
print("\nKeys of first release:", list(first.keys()))

print("\n--- FIRST RELEASE (shortened) ---")
print(json.dumps(first, indent=2, ensure_ascii=False)[:3500])

with_awards = [r for r in releases if get(r, "awards")]
print("\nReleases with awards:", len(with_awards))
print("Tag counts:", Counter(tuple(get(r, "tag", [])) for r in releases).most_common(5))

if with_awards:
    print("\n--- FIRST RELEASE WITH AWARDS: awards section ---")
    print(json.dumps(get(with_awards[0], "awards"), indent=2, ensure_ascii=False)[:2500])