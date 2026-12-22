import csv
import os
import sys
import termios
import tty

CSV_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "raw",
    "translation_test_pidgin_cleaned.csv",
)

LEVELS = {"1": "none", "2": "minor", "3": "major"}


def get_key():
  fd = sys.stdin.fileno()
  old = termios.tcgetattr(fd)
  try:
    tty.setraw(fd)
    return sys.stdin.read(1).lower()
  finally:
    termios.tcsetattr(fd, termios.TCSADRAIN, old)


def save_rows(rows):
  fields = ["id", "english", "mt_pidgin", "post_edited", "edit_level", "notes"]
  with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)


def print_summary(rows):
  total = len(rows)
  counts = {v: 0 for v in LEVELS.values()}
  labeled = 0
  for r in rows:
    if r["edit_level"] in counts:
      counts[r["edit_level"]] += 1
      labeled += 1
  print(f"\n--- Post-Edit Progress: {labeled}/{total} ---")
  for k, v in counts.items():
    pct = (v / labeled * 100) if labeled else 0
    print(f"  {k:6s}: {v:3d} ({pct:5.1f}%)")
  if labeled == total:
    major_pct = counts["major"] / total * 100
    status = (
        "MOSTLY MAJOR -> use translated data sparingly"
        if major_pct >= 50
        else "ACCEPTABLE -> safe to use with tags"
    )
    print(f"\nPhase 2 Gate: {status}")


def main():
  with open(CSV_PATH, "r", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

  try:
    for row in rows:
      if row["edit_level"].strip():
        continue

      os.system("clear")
      done = sum(1 for r in rows if r["edit_level"].strip())
      print(f"Row {row['id']}/{len(rows)}  |  Done: {done}/{len(rows)}")
      print("-" * 60)
      print(f"EN: {row['english']}")
      print(f"MT: {row['mt_pidgin']}")
      print("-" * 60)
      print("[1] none   [2] minor (edit)   [3] major (rewrite)   [q] quit")

      while True:
        key = get_key()
        if key == "q":
          print("\nSaved and exiting.")
          print_summary(rows)
          return
        if key in LEVELS:
          level = LEVELS[key]
          row["edit_level"] = level
          if level in ("minor", "major"):
            new_text = input(
                f"\nEnter {level} edit (blank = keep MT):\n> "
            ).strip()
            if new_text:
              row["post_edited"] = new_text
          else:
            row["post_edited"] = row["mt_pidgin"]
          save_rows(rows)
          break
  except KeyboardInterrupt:
    print("\nSaved and exiting.")

  print_summary(rows)


if __name__ == "__main__":
  main()