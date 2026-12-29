
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Reproducible dataset
random.seed(42)

NUM_RECORDS = 1000

OUTPUT_FILE = Path(__file__).parent / "agriculture_dataset.csv"

start_time = datetime(2025, 6, 1, tzinfo=timezone.utc)


def irrigation_decision(temperature, humidity,
                        soil_moisture, rainfall):

    if rainfall >= 5:
        return 0

    if soil_moisture < 20:
        return 1

    if (soil_moisture < 35
            and temperature >= 30
            and humidity < 60):
        return 1

    return 0


records = []

for i in range(NUM_RECORDS):

    sensor_id = f"SENSOR_{(i % 10) + 1:02d}"

    timestamp = start_time + timedelta(hours=i)

    temperature = round(random.uniform(15, 45), 2)

    humidity = round(random.uniform(20, 95), 2)

    soil_moisture = round(random.uniform(5, 90), 2)

    # Most readings have no rainfall
    if random.random() < 0.70:
        rainfall = 0.0
    else:
        rainfall = round(random.uniform(0, 30), 2)

    irrigation_needed = irrigation_decision(
        temperature,
        humidity,
        soil_moisture,
        rainfall
    )

    records.append([
        sensor_id,
        timestamp.isoformat(),
        temperature,
        humidity,
        soil_moisture,
        rainfall,
        irrigation_needed
    ])


headers = [
    "sensor_id",
    "timestamp",
    "temperature",
    "humidity",
    "soil_moisture",
    "rainfall",
    "irrigation_needed"
]


with open(OUTPUT_FILE, "w", newline="",
          encoding="utf-8") as file:

    writer = csv.writer(file)
    writer.writerow(headers)
    writer.writerows(records)


required = sum(row[-1] for row in records)

print("=" * 45)
print("SMART AGRICULTURE DATASET GENERATED")
print("=" * 45)
print("Total records:", len(records))
print("Irrigation required:", required)
print("Irrigation not required:", len(records) - required)
print("File saved at:", OUTPUT_FILE)
print("=" * 45)
