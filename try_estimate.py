import logging
from pprint import pprint
from sample_data import FAKE_LISTINGS, RAW_DOCS
from functions import build_cases, load_listings, estimate, compute_listing

from db import db


# Tests
cases = build_cases(compute_listing(load_listings(db.WATCH)))

print(estimate(cases, "116610LN", "New", "box papers"))   # 12 listings, rule 1
print(estimate(cases, "116610LN", "good", "naked"))       # 2 listings, rule 2
print(estimate(cases, "116610LN", "new", "naked"))        # 0 listing, rule 3
print()

reference = cases.keys()

#for r in reference:
    #for c in CONDITIONS:
        #for bp in BOX_PAPERS:
            #pprint(estimate(cases, r, c, bp))
print()

# Test with sample data with empty cases
casestest = build_cases(FAKE_LISTINGS)
print(casestest)
print(estimate(casestest, "116610LN", "good", "naked"))
print()

false_request = [
    (cases, "116610LNNNNN", "New", "box papers"),
    (cases, "116610LN", "Neww", "box papers"),
    (cases, "116610LN", "New", "box paperssss"),
    (cases, "116610LN", "new", "naked"),
    (casestest, "116610LN", "good", "naked"),
    (cases, "116610ln", "new", "naked"),
    (cases, "116610LN", "new", "naked"),
    (casestest, "116610LN", "very good", "box or papers only")
]
for index, (data, model, condition, boxpaper) in enumerate(false_request, start=1):
    try:
        sheet = estimate(data, model, condition, boxpaper)
        print(index, "OK:", model, condition, boxpaper, '->', sheet)
    except ValueError as e:
        print(index, "Refused:", e)
    except Exception as e:
        print(index, "Unexpected error:", e)
print()

# Test logfiles
for data, model, condition, boxpaper in false_request:
    try:
        sheet = estimate(data, model, condition, boxpaper)
        if sheet['listings_count'] == 0:
            logging.info(f"No listing in this cell: {model} {condition} {boxpaper}")
        else:
            logging.info(f"Estimate OK: {model} {condition} {boxpaper} -> {sheet}")
    except ValueError as e:
        logging.warning(f"Refused: {e}")
    except Exception:
        logging.exception(f"Unexpected error: {model} {condition} {boxpaper}")
print()

clean = compute_listing(RAW_DOCS)
print(len(clean), "listings kept")
pprint(clean)



