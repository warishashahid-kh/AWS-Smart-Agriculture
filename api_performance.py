import requests
import time
import csv
import statistics
import matplotlib.pyplot as plt
from pathlib import Path

API_URL = "https://oc96r3jpxe.execute-api.eu-north-1.amazonaws.com/readings"

OUTPUT = Path(__file__).parent / "results"
OUTPUT.mkdir(exist_ok=True)

test_cases = [
    ("Dry Soil", 36, 40, 18, 0, 200, 1),
    ("Wet Soil", 25, 75, 65, 0, 200, 0),
    ("Rainfall", 35, 45, 15, 12, 200, 0),
    ("Hot Weather", 38, 35, 28, 0, 200, 1),
    ("Normal Weather", 25, 65, 40, 0, 200, 0),
    ("Invalid Moisture", 30, 50, 150, 0, 400, None),
    ("Invalid Temperature", 90, 50, 25, 0, 400, None),
    ("Rainfall Boundary", 35, 40, 15, 5, 200, 0),
    ("Moisture Boundary", 25, 65, 20, 0, 200, 0),
    ("Critical Dry Soil", 22, 80, 10, 0, 200, 1)
]

results = []

for i, case in enumerate(test_cases):

    name, t, h, s, r, expected_status, expected_decision = case

    payload = {
        "sensor_id": f"PERF_TEST_{i+1:02d}",
        "temperature": t,
        "humidity": h,
        "soil_moisture": s,
        "rainfall": r
    }

    start = time.perf_counter()

    try:
        res = requests.post(
            API_URL,
            json=payload,
            timeout=15
        )

        elapsed = (time.perf_counter() - start) * 1000

        status = res.status_code
        body = res.json()

        decision = body.get("data", {}).get(
            "irrigation_needed"
        )

        passed = status == expected_status

        if expected_status == 200:
            passed = passed and decision == expected_decision

    except Exception as e:

        elapsed = (time.perf_counter() - start) * 1000
        status = 0
        decision = None
        passed = False

        print("Error:", e)

    results.append([
        name,
        expected_status,
        status,
        expected_decision,
        decision,
        round(elapsed, 2),
        "PASS" if passed else "FAIL"
    ])

    print(
        f"{name:22} | "
        f"HTTP {status} | "
        f"{elapsed:.2f} ms | "
        f"{'PASS' if passed else 'FAIL'}"
    )

    time.sleep(0.5)


# Save results
with open(
    OUTPUT / "api_test_results.csv",
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Test Case",
        "Expected Status",
        "Actual Status",
        "Expected Decision",
        "Actual Decision",
        "Response Time (ms)",
        "Result"
    ])

    writer.writerows(results)


# Calculate performance
times = [row[5] for row in results if row[2] == 200]

passed_count = sum(
    row[-1] == "PASS" for row in results
)

failed_count = len(results) - passed_count

success_rate = passed_count / len(results) * 100

print("\n" + "=" * 50)
print("AWS API PERFORMANCE REPORT")
print("=" * 50)

print("Total tests:", len(results))
print("Passed tests:", passed_count)
print("Failed tests:", failed_count)
print(f"Test pass rate: {success_rate:.2f}%")

if times:
    print(f"Average response: {statistics.mean(times):.2f} ms")
    print(f"Minimum response: {min(times):.2f} ms")
    print(f"Maximum response: {max(times):.2f} ms")


# Graph 1: Response time
plt.figure(figsize=(12, 6))

plt.bar(
    [row[0] for row in results],
    [row[5] for row in results],
    color="steelblue"
)

plt.title("AWS API Response Time")
plt.ylabel("Response Time (ms)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    OUTPUT / "api_response_time.png",
    dpi=300
)

plt.close()


# Graph 2: Test results
plt.figure(figsize=(7, 6))

plt.pie(
    [passed_count, failed_count],
    labels=["Passed", "Failed"],
    colors=["seagreen", "tomato"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("API Test Pass Rate")

plt.savefig(
    OUTPUT / "api_success_rate.png",
    dpi=300
)

plt.close()

print("\nAll results saved in:", OUTPUT)