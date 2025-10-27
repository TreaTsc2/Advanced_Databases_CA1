import csv, json, re

INFILE  = "rawdata.csv"
OUTFILE = "air_quality.json"

def snake(s: str) -> str:
    s = s.strip().replace("\ufeff", "")          # strip BOM if present
    s = re.sub(r"[^\w]+", "_", s)                # non-word -> underscore
    return s.strip("_").lower()

with open(INFILE, newline="", encoding="utf-8-sig") as f:
    r = csv.reader(f, delimiter=";", quotechar='"')
    header = next(r)

    # Try to detect if there are two coord columns (lat, lon)
    # Common headers: Country Code;City;Location;Coordinates;Pollutant;Source Name;Unit;Value;Last Updated;Country Label
    # Some dumps actually have: ...;Latitude;Longitude;Pollutant;...
    hdr_snake = [snake(h) for h in header]

    # If we only have a single "coordinates" header but rows have *one more* field than headers,
    # assume it's actually two coordinate columns (lat, lon) without explicit headers.
    peek = next(r)
    # put it back
    rows_iter = [peek] + list(r)

    if len(peek) == len(header) + 1 and "coordinates" in hdr_snake and "latitude" not in hdr_snake and "longitude" not in hdr_snake:
        # Upgrade header to add longitude after coordinates
        insert_at = hdr_snake.index("coordinates") + 1
        header.insert(insert_at, "Longitude")
        hdr_snake.insert(insert_at, "longitude")

    # Also normalize likely coordinate header names
    hdr_snake = [h.replace("coordinates_latitude", "latitude").replace("coordinates_longitude", "longitude") for h in hdr_snake]

    docs = []
    for i, row in enumerate(rows_iter, start=0):
        # pad/truncate to header length
        if len(row) < len(header):
            row = row + [""] * (len(header) - len(row))
        elif len(row) > len(header):
            row = row[:len(header)]

        obj = {"_id": str(i)}
        for key_raw, key, val in zip(header, hdr_snake, row):
            val = val.strip()

            # merge coordinates if needed
            if key in ("coordinates", "latitude", "longitude"):
                # we'll assemble later
                obj.setdefault("_tmp_lat", None)
                obj.setdefault("_tmp_lon", None)
                if key == "coordinates":
                    # try formats like "47.40605,19.0099" or "47.40605 19.0099"
                    parts = re.split(r"[,\s]+", val) if val else []
                    if len(parts) >= 2:
                        obj["_tmp_lat"], obj["_tmp_lon"] = parts[0], parts[1]
                elif key == "latitude":
                    obj["_tmp_lat"] = val
                elif key == "longitude":
                    obj["_tmp_lon"] = val
                continue

            # coerce numeric 'value'
            if key == "value":
                try:
                    obj[key] = float(val)
                except:
                    obj[key] = val
            else:
                obj[key] = val

        # finalize coordinates
        lat, lon = obj.pop("_tmp_lat", None), obj.pop("_tmp_lon", None)
        if lat or lon:
            try:
                lat_f = float(lat) if lat not in (None, "") else None
                lon_f = float(lon) if lon not in (None, "") else None
                if lat_f is not None and lon_f is not None:
                    obj["coordinates"] = {"lat": lat_f, "lon": lon_f}
            except:
                # keep raw if parsing fails
                obj["coordinates"] = {"lat": lat, "lon": lon}

        docs.append(obj)

with open(OUTFILE, "w", encoding="utf-8") as f:
    json.dump({"docs": docs}, f, ensure_ascii=False, indent=2)

print(f"Wrote {len(docs)} docs to {OUTFILE}")
