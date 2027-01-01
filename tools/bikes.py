"""Prepare the public UCI daily series, without weather or component counts."""
import csv
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path
from datetime import date, timedelta

url = "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
source = urllib.request.urlopen(url, timeout=45).read()
digest = hashlib.sha256(source).hexdigest()
print("Archive SHA-256", digest)
if digest != "b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401":
    raise ValueError("UCI archive changed. Review upstream release before regenerating the pilot.")
with zipfile.ZipFile(io.BytesIO(source)) as z:
    member, = [nm for nm in z.namelist() if nm.split("/")[-1] == "day.csv"]
    records = list(csv.DictReader(io.StringIO(z.read(member).decode("utf-8-sig"))))
assert len(records) == 731
assert all(r["dteday"] == str(date(2011,1,1)+timedelta(i)) for i,r in enumerate(records))
series = [(r["dteday"], int(r["cnt"])) for r in records]
assert sum(v for d,v in series) == 3292679
with (Path(__file__).resolve().parents[1]/"data"/"bikes.csv").open("w",newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["date","rentals"])
    writer.writerows(series)
print(len(series), series[:2], series[-2:])
