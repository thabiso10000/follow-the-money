import pandas as pd # pyright: ignore[reportMissingModuleSource]

pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 70)

# Free State buyers: provincial depts (name contains 'Free State')
# + municipalities identified by name
FS_MUNIS = [
    "Mangaung Metropolitan Municipality",
    "Xhariep District Municipality",
    "Fezile Dabi District Municipality",
    "Maluti-a-Phofung Local Municipality",
    "Masilonyana local municipality",
    "Phumelela Local Municipality",
    "Tswelopele Local Municipality",
    # add as they appear in future data:
    "Matjhabeng", "Metsimaholo", "Dihlabeng", "Nala Local",
    "Tokologo", "Letsemeng", "Mohokare", "Kopanong",
    "Nketoana", "Mafube", "Setsoto",
]

t = pd.read_csv("tenders.csv")
a = pd.read_csv("awards_clean.csv")
a["amount_zar"] = pd.to_numeric(a["amount_zar"], errors="coerce")

def is_fs(name):
    if not isinstance(name, str):
        return False
    if "free state" in name.lower():
        return True
    return any(m.lower() in name.lower() for m in FS_MUNIS)

t["is_fs"] = t["buyer"].apply(is_fs)

fs_t = t[t["is_fs"]].copy()
fs_ocids = set(fs_t["ocid"])
fs_a = a[a["ocid"].isin(fs_ocids)].copy()

fs_t.to_csv("fs_tenders.csv", index=False, encoding="utf-8-sig")
fs_a.to_csv("fs_awards.csv", index=False, encoding="utf-8-sig")

print("Free State tenders:", len(fs_t))
print("Free State awards :", len(fs_a))

print("\n--- FS TENDERS BY BUYER ---")
print(fs_t["buyer"].value_counts().to_string())

print("\n--- FS AWARDS ---")
if len(fs_a):
    print("Total awarded: R{:,.0f}".format(fs_a["amount_zar"].sum()))
    print("Median award:  R{:,.0f}".format(fs_a["amount_zar"].median()))
    print(fs_a[["buyer","supplier","amount_zar"]]
          .sort_values("amount_zar", ascending=False).to_string(index=False))
else:
    print("No awards recorded for Free State tenders in this period.")

print("\n--- FS TENDER CATEGORIES ---")
print(fs_t["category"].value_counts().to_string())

print("\n--- FS TENDERS WITH NO AWARD YET (open/unawarded) ---")
print(len(fs_t) - len(fs_a), "tenders")python free_state.py > fs.txt # type: ignore