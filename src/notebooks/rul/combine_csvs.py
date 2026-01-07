import pandas as pd
from glob import glob

# Get all CSV files in a directory
files = glob("csvdump/*.csv")
print(files);
# Read and combine
df = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)

# Save to a single CSV
df.to_csv("combined.csv", index=False)
