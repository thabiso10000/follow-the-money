import requests, json

BASE = "https://ocds-api.etenders.gov.za/api/OCDSReleases"

def try_fetch(date_from, date_to, page_size, page=1):
    params = {
        "PageNumber": page,
        "PageSize": page_size,
        "dateFrom": date_from,
        "dateTo": date_to,
    }
    try:
        r = requests.get(BASE, params=params, timeout=60)
    except Exception as e:
        print(f"  request failed: {e}")
        return None
    print(f"  {date_from} -> {date_to}, size {page_size}, page {page}: {r.status_code}")
    if r.ok:
        return r.json()
    print("  response:", r.text[:200])
    return None

data = None
# try small page sizes first, over a few different days
for day in ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"]:
    for size in [1, 5]:
        data = try_fetch(day, day, size)
        if data:
            break
    if data:
        break

if data:
    with open("sample.json", "w") as f:
        json.dump(data, f, indent=2)
    print("Top-level keys:", list(data.keys()))
    releases = data.get("releases", [])
    print("Releases returned:", len(releases))
    if releases:
        print("Keys of first release:", list(releases[0].keys()))
else:
    print("Nothing worked. Send me the output above.")