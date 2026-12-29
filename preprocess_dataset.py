
import csv
from pathlib import Path

folder = Path(__file__).parent

input_file = folder / "agriculture_dataset.csv"
output_file = folder / "clean_agriculture_dataset.csv"

clean_records = []
seen = set()

missing = 0
duplicates = 0
invalid = 0
total = 0

with open(input_file, "r", encoding="utf-8") as file:

    reader = csv.DictReader(file)
    headers = reader.fieldnames

    for row in reader:

        total += 1

        # Check missing values
        if any(v is None or not v.strip()
               for v in row.values()):
            missing += 1
            continue

        # Check numeric values and ranges
        try:
            t = float(row["temperature"])
            h = float(row["humidity"])
            s = float(row["soil_moisture"])
            r = float(row["rainfall"])
            label = int(row["irrigation_needed"])

            valid = (
                15 <= t <= 45
                and 20 <= h <= 95
                and 5 <= s <= 90
                and 0 <= r <= 30
                and label in (0, 1)
            )

            expected = int(
                r < 5 and (
                    s < 20 or
                    (s < 35 and t >= 30 and h < 60)
                )
            )

            if not valid or label != expected:
                invalid += 1
                continue

        except (ValueError, KeyError, TypeError):
            invalid += 1
            continue

        # Check duplicate records
        key = tuple(row.values())

        if key in seen:
            duplicates += 1
            continue

        seen.add(key)
        clean_records.append(row)


with open(output_file, "w", newline="",
          encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=headers)
    writer.writeheader()
    writer.writerows(clean_records)


print("=" * 45)
print("DATA PREPROCESSING REPORT")
print("=" * 45)
print("Original records:", total)
print("Missing records removed:", missing)
print("Duplicate records removed:", duplicates)
print("Invalid records removed:", invalid)
print("Clean records:", len(clean_records))
print("Clean dataset:", output_file)
print("=" * 45)
