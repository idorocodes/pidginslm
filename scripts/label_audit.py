import csv
import os
import sys
import termios
import tty

# Point to data/raw/audit_sample.csv (works from root or scripts/)
CSV_PATH = os.path.join(
    os.path.dirname(__file__), "..", "data", "raw", "audit_sample.csv"
)

LABELS = {
    "p": "real_pidgin",
    "e": "english",
    "m": "mixed",
    "n": "noise",
}


def get_key():
  """Read a single keypress without needing to press Enter."""
  fd = sys.stdin.fileno()
  old = termios.tcgetattr(fd)
  try:
    tty.setraw(fd)
    return sys.stdin.read(1).lower()
  finally:
    termios.tcsetattr(fd, termios.TCSADRAIN, old)


def save_rows(rows):
  with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "label", "text"])
    writer.writeheader()
    writer.writerows(rows)


def print_summary(rows):
  total = len(rows)
  counts = {v: 0 for v in LABELS.values()}
  labeled = 0
  for r in rows:
    if r["label"] in counts:
      counts[r["label"]] += 1
      labeled += 1
  print(f"\n--- Audit Progress: {labeled}/{total} ---")
  for k, v in counts.items():
    pct = (v / labeled * 100) if labeled else 0
    print(f"  {k:12s}: {v:3d} ({pct:5.1f}%)")
  if labeled == total:
    pidgin_pct = counts["real_pidgin"] / total * 100
    status = "PASS (>= 70%)" if pidgin_pct >= 70 else "BELOW 70% GATE"
    print(f"\nDecision Gate: {status}")


def main():
  with open(CSV_PATH, "r", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

  try:
    for i, row in enumerate(rows):
      if row["label"].strip():
        continue  # skip already-labeled rows so you can resume

      os.system("clear")
      done = sum(1 for r in rows if r["label"].strip())
      print(f"Sample {row['id']}/{len(rows)}  |  Done: {done}/{len(rows)}")
      print("-" * 60)
      print(row["text"][:1000])  # show first 1000 chars
      print("-" * 60)
      print("[p] real_pidgin  [e] english  [m] mixed  [n] noise  [q] quit")

      while True:
        key = get_key()
        if key == "q":
          print("\nSaved and exiting.")
          print_summary(rows)
          return
        if key in LABELS:
          row["label"] = LABELS[key]
          save_rows(rows)
          break
  except KeyboardInterrupt:
    print("\nSaved and exiting.")

  print_summary(rows)


if __name__ == "__main__":
  main()