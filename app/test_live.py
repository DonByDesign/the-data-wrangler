"""Manual smoke test against a *running* backend.

This is a developer convenience, not part of CI. Point it at a local or hosted
deployment via environment variables so no host or token is hardcoded:

    DW_HOST=https://your-app.onrender.com DW_TOKEN=<school token> python app/test_live.py

Without DW_TOKEN it exits immediately instead of hitting a live service anonymously.
"""
import os
import sys
import urllib.request
import urllib.error


def sa_id(yy, mm, dd, seq):
    """Build a checksum-valid 13-digit South African ID number."""
    base = f"{yy:02d}{mm:02d}{dd:02d}{seq:04d}08"
    odd = sum(int(d) for d in base[0::2])
    ev = 0
    for d in base[1::2]:
        x = int(d) * 2
        ev += x if x < 10 else x - 9
    return base + str((10 - (odd + ev) % 10) % 10)


host = os.environ.get("DW_HOST", "http://127.0.0.1:8000").rstrip("/")
token = os.environ.get("DW_TOKEN", "").strip()
year = os.environ.get("DW_YEAR", "2026")

if not token:
    sys.exit("Set DW_TOKEN (and optionally DW_HOST) before running this smoke test.")

url = f"{host}/api/v1/ingest?year={year}"
headers = {"X-Wrangler-Token": token, "Content-Type": "text/csv"}
# id_number, first_name, last_name, grade, subject, mark, attendance_rate
data = f"{sa_id(10, 3, 4, 99)},Don,Afrikha,10,Mathematics,85.5,0.98".encode("utf-8")

print(f"Sending live request to {url} ...")
req = urllib.request.Request(url, data=data, headers=headers, method="POST")

try:
    with urllib.request.urlopen(req) as response:
        print(f"HTTP Status: {response.status}")
        print("Response:", response.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    print(f"FAILED with HTTP Error: {e.code}")
    print(e.read().decode("utf-8"))
except Exception as e:
    print(f"FAILED: {e}")
