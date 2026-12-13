"""Download and unpack the UCI Bike Sharing Dataset."""
import os
import urllib.request
import zipfile

URL = "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def main():
    os.makedirs(DATA, exist_ok=True)
    zip_path = os.path.join(DATA, "bike.zip")
    if not os.path.exists(zip_path):
        req = urllib.request.Request(URL, headers={"User-Agent": "bikeshare-dashboard/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(zip_path, "wb") as fh:
            fh.write(r.read())
        print(f"downloaded {zip_path} ({os.path.getsize(zip_path)} bytes)")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(DATA)
    for name in ("hour.csv", "day.csv", "Readme.txt"):
        print(name, os.path.getsize(os.path.join(DATA, name)), "bytes")


if __name__ == "__main__":
    main()
