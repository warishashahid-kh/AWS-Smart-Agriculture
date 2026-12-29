
const API_URL =
    "https://oc96r3jpxe.execute-api.eu-north-1.amazonaws.com/readings";

let readings = [];
let charts = {};

const $ = id => document.getElementById(id);

function setConnection(connected) {
    $("connection").textContent = connected
        ? "● AWS Connected"
        : "● Connection Failed";

    $("connection").className = connected
        ? "connection online"
        : "connection offline";
}

async function loadReadings() {
    try {
        const response = await fetch(API_URL);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "GET request failed");
        }

        if (!Array.isArray(data.readings)) {
            throw new Error("Unexpected API response");
        }

        readings = data.readings.sort(
            (a, b) => new Date(b.timestamp) - new Date(a.timestamp)
        );

        setConnection(true);
        updateDashboard();

    } catch (error) {
        setConnection(false);
        console.error(error);
        $("reason").textContent = error.message;
    }
}

$("sensorForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const payload = {
        sensor_id: $("sensor_id").value.trim(),
        temperature: Number($("temperature").value),
        humidity: Number($("humidity").value),
        soil_moisture: Number($("soil_moisture").value),
        rainfall: Number($("rainfall").value)
    };

    const button = $("submitButton");

    button.disabled = true;
    button.textContent = "Processing on AWS...";

    const start = performance.now();

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || data.message || "Processing failed"
            );
        }

        const duration = Math.round(performance.now() - start);

        $("responseTime").textContent = duration + " ms";

        const result = data.data || data.reading || data.result || data;

        showRecommendation(result);
        setConnection(true);

        await loadReadings();

    } catch (error) {
        $("recommendation").textContent = "Request Failed";
        $("reason").textContent = error.message;
        $("resultBox").className = "result dry";

        console.error(error);

    } finally {
        button.disabled = false;
        button.textContent = "Analyze Irrigation";
    }
});

function showRecommendation(reading) {
    const required = Number(reading.irrigation_needed) === 1;

    $("recommendation").textContent =
        reading.recommendation || "Recommendation unavailable";

    $("reason").textContent = reading.reason || "";

    $("resultBox").className = required
        ? "result dry"
        : "result healthy";

    $("temperatureCard").textContent =
        reading.temperature + " °C";

    $("humidityCard").textContent =
        reading.humidity + " %";

    $("moistureCard").textContent =
        reading.soil_moisture + " %";

    $("rainfallCard").textContent =
        reading.rainfall + " mm";
}

function updateDashboard() {
    $("totalRecords").textContent = readings.length;

    const required = readings.filter(
        r => Number(r.irrigation_needed) === 1
    ).length;

    $("requiredCount").textContent = required;

    $("notRequiredCount").textContent =
        readings.length - required;

    if (readings.length > 0) {
        showRecommendation(readings[0]);
    }

    updateTable();
    updateCharts();
}

function updateTable() {
    const tbody = $("historyBody");

    tbody.replaceChildren();

    readings.forEach(reading => {
        const row = document.createElement("tr");

        const values = [
            reading.sensor_id,
            reading.temperature + " °C",
            reading.humidity + " %",
            reading.soil_moisture + " %",
            reading.rainfall + " mm",
            reading.recommendation,
            new Date(reading.timestamp).toLocaleString()
        ];

        values.forEach((value, index) => {
            const cell = document.createElement("td");

            cell.textContent = value;

            if (index === 5) {
                cell.className =
                    Number(reading.irrigation_needed) === 1
                    ? "required"
                    : "not-required";
            }

            row.appendChild(cell);
        });

        tbody.appendChild(row);
    });
}

function simulateReading() {
    const random = (min, max) =>
        Math.floor(Math.random() * (max - min + 1)) + min;

    $("sensor_id").value = "SIM_" + Date.now();

    $("temperature").value = random(15, 45);
    $("humidity").value = random(20, 95);
    $("soil_moisture").value = random(5, 90);
    $("rainfall").value = random(0, 1) ? random(0, 25) : 0;
}

function createChart(id, config) {
    if (charts[id]) {
        charts[id].destroy();
    }

    charts[id] = new Chart($(id), config);
}

function updateCharts() {
    if (typeof Chart === "undefined") {
        console.warn("Chart.js could not be loaded");
        return;
    }

    const recent = readings.slice(0, 15).reverse();

    const labels = recent.map(r => r.sensor_id);

    const options = {
        responsive: true,
        maintainAspectRatio: false
    };

    createChart("sensorChart", {
        type: "bar",
        data: {
            labels: labels,
            datasets: [
                {
                    label: "Humidity (%)",
                    data: recent.map(r => r.humidity),
                    backgroundColor: "#62a8d1"
                },
                {
                    label: "Soil Moisture (%)",
                    data: recent.map(r => r.soil_moisture),
                    backgroundColor: "#4d9b68"
                }
            ]
        },
        options: {
            ...options,
            scales: {
                y: { min: 0, max: 100 }
            }
        }
    });

    const required = readings.filter(
        r => Number(r.irrigation_needed) === 1
    ).length;

    createChart("irrigationChart", {
        type: "doughnut",
        data: {
            labels: [
                "Irrigation Required",
                "Not Required"
            ],
            datasets: [{
                data: [
                    required,
                    readings.length - required
                ],
                backgroundColor: [
                    "#e6a34c",
                    "#4d9b68"
                ]
            }]
        },
        options: options
    });

    createChart("temperatureChart", {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Temperature (°C)",
                data: recent.map(r => r.temperature),
                borderColor: "#e39b42",
                backgroundColor: "#e39b4222",
                fill: true,
                tension: 0.3
            }]
        },
        options: options
    });

    createChart("rainfallChart", {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Rainfall (mm)",
                data: recent.map(r => r.rainfall),
                borderColor: "#438fc4",
                backgroundColor: "#438fc422",
                fill: true,
                tension: 0.3
            }]
        },
        options: options
    });
}

function downloadCSV() {
    if (!readings.length) {
        alert("No readings available");
        return;
    }

    const columns = [
        "reading_id",
        "sensor_id",
        "temperature",
        "humidity",
        "soil_moisture",
        "rainfall",
        "irrigation_needed",
        "recommendation",
        "reason",
        "timestamp"
    ];

    function escapeCSV(value) {
        let text = String(value ?? "");

        if (/^[\s]*[=+\-@]/.test(text) &&
            typeof value !== "number") {
            text = "'" + text;
        }

        return '"' + text.replace(/"/g, '""') + '"';
    }

    const rows = readings.map(
        r => columns.map(c => escapeCSV(r[c])).join(",")
    );

    const csv = [columns.join(","), ...rows].join("\n");

    const blob = new Blob([csv], {
        type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = "agricloud_readings.csv";

    link.click();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

loadReadings();
