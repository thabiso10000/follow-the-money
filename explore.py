import glob
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

frames = []
for path in sorted(glob.glob("0*2026.csv")):
    try:
        df = pd.read_csv(path, low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(path, low_memory=False, encoding="latin-1")
    df["source_file"] = path
    print(f"{path}: {len(df)} rows, {len(df.columns)} columns")
    frames.append(df)

all_data = pd.concat(frames, ignore_index=True)
print("\nTOTAL rows:", len(all_data))

print("\n--- COLUMN NAMES ---")
for i, col in enumerate(all_data.columns):
    print(i, col)

print("\n--- FIRST 3 ROWS ---")
print(all_data.head(3).T)