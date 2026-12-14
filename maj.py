import logging

from db import db
from read_csv import watch_list

logging.basicConfig(level=logging.INFO)

RETIRED = "retired"

inserted = 0
updated = 0
unchanged = 0
skipped = 0

seen_ids = set()
retired_ids = {doc["id"] for doc in db.WATCH.find({"status": RETIRED}, {"id": 1})}

for w in watch_list:
    # Rule 1: the same id twice in the CSV
    if w["id"] in seen_ids:
        logging.warning("duplicate id %s skipped", w["id"])
        skipped += 1
        continue
    seen_ids.add(w["id"])

    # Rule 2: a retired listing never comes back
    if w["id"] in retired_ids and w["status"] != RETIRED:
        logging.warning("id %s is retired, reactivation refused", w["id"])
        skipped += 1
        continue

    # Load: update if it exists, create otherwise
    result = db.WATCH.update_one({"id": w["id"]}, {"$set": w}, upsert=True)

    if result.upserted_id is not None:
        inserted += 1
    elif result.modified_count == 1:
        updated += 1
    else:
        unchanged += 1

logging.info("inserted=%s updated=%s unchanged=%s skipped=%s",
             inserted, updated, unchanged, skipped)