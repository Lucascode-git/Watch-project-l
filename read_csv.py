import csv
import logging

VALID_REFERENCES = {"116610LN", "116500LN", "126710BLRO"}  
VALID_CONDITIONS = {"GOOD", "VERY GOOD", "NEW"}
VALID_BOX_PAPERS = {"naked", "box or papers only", "box papers"}
VALID_STATUS = {"active", "retired"}
EXPECTED_COLUMNS = {"id", "reference", "condition", "box_papers", "price_dollars", "year", "status", "link"}


def to_int(value):
    """Return value as int, or None if it is not a number."""
    try:
        return int(value.replace(",", "").strip())
    except ValueError:
        return None


def clean_row(row):
    """Check one CSV row and return a typed dict, or raise ValueError."""
    listing_id = row["id"].strip()
    if not listing_id:
        raise ValueError("empty id")

    reference = row["reference"].strip()
    if reference not in VALID_REFERENCES:
        raise ValueError(f"unknown reference: {row['reference']}")

    condition = row["condition"].strip().upper()
    if condition not in VALID_CONDITIONS:
        raise ValueError(f"unknown condition: {row['condition']}")

    box_papers = row["box_papers"].strip().lower()
    if box_papers not in VALID_BOX_PAPERS:
        raise ValueError(f"unknown box_papers: {row['box_papers']}")

    status = row["status"].strip().lower()
    if status not in VALID_STATUS:
        raise ValueError(f"unknown status: {row['status']}")

    price = to_int(row["price_dollars"])
    if price is None:
        raise ValueError(f"unreadable price: {row['price_dollars']}")

    year = to_int(row["year"])  # None allowed: UNKNOW

    item = dict(row)
    item.update({"id": listing_id, "reference": reference, "condition": condition,
                 "box_papers": box_papers, "status": status,
                 "price": price, "year": year})
    return item


def read_listings(path):
    """Read the CSV, return clean listings, skip invalid rows and duplicate ids."""
    listings = []
    rejected = []
    seen_ids = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = EXPECTED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns in {path}: {sorted(missing)}")
        for line_number, row in enumerate(reader, start=2):
            try:
                item = clean_row(row)
            except ValueError as e:
                logging.warning("line %s rejected: %s", line_number, e)
                rejected.append({"line": line_number, "reason": str(e)})
                continue
            if item["id"] in seen_ids:
                logging.warning("line %s rejected: duplicate id %s", line_number, item["id"])
                rejected.append({"line": line_number, "reason": f"duplicate id {item['id']}"})
                continue
            seen_ids.add(item["id"])
            listings.append(item)
    return listings, rejected