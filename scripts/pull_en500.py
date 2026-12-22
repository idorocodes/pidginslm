import csv
import os
import random
from datasets import load_dataset

# Using FLORES-200 (dev split has 997 clean, diverse English sentences)
ds = load_dataset("facebook/flores", "eng_Latn", split="dev")


# Filter to the 8-20 word sweet spot
candidates = [
    row["sentence"].strip()
    for row in ds
    if 8 <= len(row["sentence"].split()) <= 20
]

print(f"Found {len(candidates)} sentences between 8 and 20 words.")

# If fewer than 500 match strictly, fall back to devtest to top up
if len(candidates) < 500:
  ds_extra = load_dataset(
      "facebook/flores", "eng_Latn", split="devtest", trust_remote_code=True
  )
  candidates += [
      row["sentence"].strip()
      for row in ds_extra
      if 8 <= len(row["sentence"].split()) <= 20
  ]
  print(f"After adding devtest: {len(candidates)} candidates.")

random.seed(42)
sample_500 = random.sample(candidates, min(500, len(candidates)))

# Save to data/raw/translation_test.csv
out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "translation_test.csv")

with open(out_path, "w", newline="", encoding="utf-8") as f:
  writer = csv.writer(f)
  writer.writerow(
      ["id", "english", "mt_pidgin", "post_edited", "edit_level", "notes"]
  )
  for idx, sent in enumerate(sample_500, start=1):
    writer.writerow([idx, sent, "", "", "", ""])

print(f"Saved {len(sample_500)} sentences to {os.path.abspath(out_path)}")