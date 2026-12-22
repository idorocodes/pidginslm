import csv
import os
import random
from datasets import load_dataset

url = "hf://datasets/HuggingFaceFW/fineweb-2/data/pcm_Latn/train/000_00000.parquet"
ds = load_dataset("parquet", data_files=url, split="train", streaming=True)

buffer = []
for i, row in enumerate(ds):
  if i >= 5000:
    break
  buffer.append(row["text"])

random.seed(42)
sample_500 = random.sample(buffer, 500)

# Save to data/raw/audit_sample.csv (works whether run from root or scripts/)
out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "audit_sample.csv")

with open(out_path, "w", newline="", encoding="utf-8") as f:
  writer = csv.writer(f)
  writer.writerow(["id", "label", "text"])
  for idx, text in enumerate(sample_500, start=1):
    writer.writerow([idx, "", text])

print(f"Saved {len(sample_500)} samples to {os.path.abspath(out_path)}")