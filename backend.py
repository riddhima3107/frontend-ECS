from flask import Flask, jsonify, render_template, request, send_file
import csv, time, os
import pandas as pd

app = Flask(__name__)
CSV_FILE = "sensor_data.csv"

latest_data = {
    "temperature": "--",
    "humidity": "--",
    "fan_status": "--"
}

# Auto-create CSV
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "temperature", "humidity", "fan_status"])

@app.route("/")
def home():
    return render_template("frontend.html")

# ESP32 sends data here
@app.route("/update")
def update():
    temp = request.args.get("temp")
    hum = request.args.get("hum")
    fan = request.args.get("fan")

    print("RECEIVED FROM ESP32 →", temp, hum, fan)

    if temp and hum and fan:
        latest_data["temperature"] = temp
        latest_data["humidity"] = hum
        latest_data["fan_status"] = fan

        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([time.time(), temp, hum, fan])

    return "OK"

# Frontend reads ONLY this
@app.route("/sensor_data")
def sensor_data():
    return jsonify(latest_data)

@app.route("/download-csv")
def download_csv():
    return send_file(CSV_FILE, as_attachment=True)

@app.route("/download-excel")
def download_excel():
    df = pd.read_csv(CSV_FILE)
    file = "sensor_data.xlsx"
    df.to_excel(file, index=False)
    return send_file(file, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
