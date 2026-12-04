import json, re, glob
import pandas as pd

PROVINCES = {
    "eastern cape": "Eastern Cape", "free state": "Free State",
    "gauteng": "Gauteng", "kwazulu-natal": "KwaZulu-Natal",
    "kwazulu natal": "KwaZulu-Natal", "limpopo": "Limpopo",
    "mpumalanga": "Mpumalanga", "northern cape": "Northern Cape",
    "north west": "North West", "western cape": "Western Cape",
}

def g(d, *keys, default=None):
    """Case-insensitive nested lookup: g(r, 'tender', 'value', 'amount')"""
    for key in keys:
        if not isinstance(d, dict):
            return default
        found = None
        for k, v in d.items():
            if k.lower() == key.lower():
                found = v
                break
        if found is None:
            return default
        d = found
    return d

def province_from_name(name):
    low = (name or "").lower()
    for key, proper in PROVINCES.items():
        if key in low:
            return proper
    return None

files = sorted(f for f in glob.glob("*.json") if re.fullmatch(r"010[1-7]2026\.json", f))

tenders, awards = {}, []
for path in files:
    with open(path, encoding="utf-8") as f:
        releases = g(json.load(f), "Releases", default=[])
    for r in releases:
        ocid = g(r, "ocid")
        buyer = g(r, "buyer", "name")
        tenders[ocid] = {   # later months overwrite earlier ones = dedupe
            "ocid": ocid,
            "release_date": g(r, "date"),
            "buyer": buyer,
            "province": province_from_name(buyer),
            "title": g(r, "tender", "title"),
            "category": g(r, "tender", "mainProcurementCategory"),
            "status": g(r, "tender", "status"),
            "closing_date": g(r, "tender", "tenderPeriod", "endDate"),
            "has_award": bool(g(r, "awards")),
            "source_file": path,
        }

for path in files:
    with open(path, encoding="utf-8") as f:
        releases = g(json.load(f), "Releases", default=[])
    for r in releases:
        ocid = g(r, "ocid")
        if tenders.get(ocid, {}).get("source_file") != path:
            continue  # only take awards from the version we kept
        for a in g(r, "awards", default=[]) or []:
            names = [g(s, "Name") for s in (g(a, "suppliers", default=[]) or [])]
            awards.append({
                "ocid": ocid,
                "buyer": tenders[ocid]["buyer"],
                "province": tenders[ocid]["province"],
                "category": tenders[ocid]["category"],
                "tender_title": tenders[ocid]["title"],
                "supplier": " | ".join(n for n in names if n),
                "amount_zar": g(a, "value", "amount"),
                "award_status": g(a, "status"),
            })

t = pd.DataFrame(tenders.values())
a = pd.DataFrame(awards)
t.to_csv("tenders.csv", index=False, encoding="utf-8-sig")
a.to_csv("awards.csv", index=False, encoding="utf-8-sig")

print(f"Tenders (unique): {len(t)}   Awards: {len(a)}")
print("\n--- TENDERS BY PROVINCE (None = not in buyer name) ---")
print(t["province"].fillna("None").value_counts())

print("\n--- TOP 15 BUYERS WITH NO PROVINCE YET ---")
print(t[t["province"].isna()]["buyer"].value_counts().head(15))

print("\n--- AWARD AMOUNTS ---")
amt = pd.to_numeric(a["amount_zar"], errors="coerce")
print("Missing:", amt.isna().sum(), "| zero or under R1000:", (amt < 1000).sum())
print("Total value of awards: R{:,.0f}".format(amt.sum()))
print("Largest 5:")
print(a.assign(amount=amt).nlargest(5, "amount")[["buyer", "supplier", "amount"]])

print("\n--- TOP 10 SUPPLIERS BY NUMBER OF AWARDS ---")
print(a["supplier"].value_counts().head(10))