import logging
import json

from db import db
from read_csv import read_listings

logging.basicConfig(level=logging.INFO)

watch_list, rejected = read_listings("Watchprices.csv")

RETIRED = "retired"

inserted = 0
updated = 0
unchanged = 0
skipped = 0

seen_ids = set()
retired_ids = {doc["id"] for doc in db.WATCH.find({"status": RETIRED}, {"id": 1})}

for w in watch_list:
    # Rule: a retired listing never comes back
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

summary = {"read": len(watch_list) + len(rejected),
           "inserted": inserted, "updated": updated,
           "unchanged": unchanged, "skipped": skipped,
           "rejected": rejected}

with open("load_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

with open('load_summary.json', newline="", encoding='utf-8') as f:
    print(json.load(f))