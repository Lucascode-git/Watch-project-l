import logging
from pprint import pprint
import statistics
from sample_data import FAKE_LISTINGS

from db import db

CONDITIONS = ["good", "very good", "new"]
BOX_PAPERS = ["naked", "box or papers only", "box papers"]
EXTRAPOLATED = "Price extrapolated from close conditions"
NO_DATA = "No price available for this condition"
FEW_LISTINGS = "Few listings: price based on this condition only"

#logging.basicConfig(
    #filename="watch_api.log",
    #level=logging.INFO,
    #format="%(asctime)s - %(levelname)s - %(message)s",
    #force=True,
#)


def normalize_text(value):
    """Return value without outer spaces and in lower case (condition, box_papers)."""
    return value.strip().lower()


def normalize_reference(value):
    """Return a reference without outer spaces and in upper case."""
    return value.strip().upper()


# Step 1: load
def load_listings(collection):
    """Load active listings from Atlas, ready to be sorted into cases.

    Returns a Atlas cursor with id, reference, condition, box_papers and price.
    """
    # The collection is passed as a parameter on purpose, even though we only
    # use db.WATCH today: tests (week 4, pytest) can pass a small test
    # collection with known results instead of hitting the real Atlas data.
    cursor = collection.find(
        {"status": "active"},
        {"_id": 0, "id": 1, "reference": 1, "condition": 1, "box_papers": 1, "price_dollars": 1},
    )
    return cursor

def compute_listing(cursor):    
    '''Returns a list of dicts with id, reference, condition, box_papers and price.'''
    # refactorisation form load_listings
    listings = []
    for doc in cursor:
        price = doc.get("price_dollars")
        if price is None or price == "":
            # Skip listings without a price, but show them so they can be fixed in the Sheet
            logging.warning(f"Skipped, no price for watch n°{doc.get('id')}: {doc.get('reference')}, {doc.get('condition')}, {doc.get('box_papers')}")
            continue
        try:
            fprice = float(price)
        except ValueError:
            logging.warning(f"Skipped, unreadable price for watch n°{doc.get('id')}: {price}")
            continue
        listings.append({
            "reference": normalize_reference(doc["reference"]),
            "condition": normalize_text(doc["condition"]),
            "box_papers": normalize_text(doc["box_papers"]),
            "price": fprice,
        })
    return listings
#print(load_listings(db.WATCH)[1])
#print()

# Step 2: sort into cases
def build_cases(listings):
    """Sort listings into cases: cases[reference][condition][box_papers] = list of prices."""
    cases = {}
    for listing in listings:
        (cases.setdefault(listing["reference"], {})
              .setdefault(listing["condition"], {})
              .setdefault(listing["box_papers"], [])
              .append(listing["price"]))
    return cases

#print(build_cases(load_listings(db.WATCH)))
#print()


# Neighbors and gathering (this morning's lesson)
def neighbors_in_list(values, value):
    """Return the values just before and just after value in the list."""
    i = values.index(value)
    result = []
    if i - 1 >= 0:
        result.append(values[i - 1])
    if i + 1 < len(values):
        result.append(values[i + 1])
    return result


def get_neighbors(condition, box_papers):
    """Return the cases touching this case by a side (no diagonals)."""
    pairs = []
    for c in neighbors_in_list(CONDITIONS, condition):
        pairs.append((c, box_papers))
    for b in neighbors_in_list(BOX_PAPERS, box_papers):
        pairs.append((condition, b))
    return pairs


def gather_prices(model_cases, case_set):
    """Return a new list with the prices of all the cases in case_list."""
    gathered = []
    for condition, box_papers in case_set:
        gathered = gathered + model_cases.get(condition, {}).get(box_papers, [])
    return gathered
#print(gather_prices(build_cases(load_listings(db.WATCH))['116610LN'], [('new', 'box papers'),('very good', 'box papers')]))
#print()

# Step 3: filter
def filter_outliers(prices, base=None):
    """Return a new list without prices more than 30% below or 30% (or more)
    above the median of base (by default, the median of prices itself)."""
    if base is None:
        base = prices
    if not prices or not base:
        return []
    median = statistics.median(base)
    kept = []
    for price in prices:
        if median * 0.7 <= price < median * 1.3:
            kept.append(price)
    return kept


# Step 4: estimate
def make_sheet(reference, condition, box_papers, count, price, method, warning):
    """Build the estimate sheet, always with the same 7 keys."""
    return {
        "reference": reference,
        "condition": condition,
        "box_papers": box_papers,
        "listings_count": count,
        "median_price": price,
        "method": method,
        "warning": warning,
    }

def check_input(cases, reference, condi, box_p):
    """Return the cleaned inputs, or raise ValueError with what the user typed."""
    for name, value in [("reference", reference), ("condition", condi), ("box_papers", box_p)]:
        if not isinstance(value, str):
            raise ValueError(f"{name} must be text, got: {value}")
    clean_reference = normalize_reference(reference)
    condition = normalize_text(condi)
    box_papers = normalize_text(box_p)

    if condition not in CONDITIONS:
        raise ValueError(f"Unknown Condition: {condi}")
    if box_papers not in BOX_PAPERS:
        raise ValueError(f"Unknown Box/Papers: {box_p}")
    if clean_reference not in cases:
        raise ValueError(f"Unknown Reference: {reference}")
    return clean_reference, condition, box_papers


def estimate(cases, reference, condi, box_p):
    """Return the estimate sheet of one case, following the rules decided on Dec 5."""
    reference, condition, box_papers = check_input(cases, reference, condi, box_p)
    model_cases = cases.get(reference, {})
    target = model_cases.get(condition, {}).get(box_papers, [])
    # Rule 1: 5 listings or more, median of the case alone
    if len(target) >= 5:
        kept = filter_outliers(target)
        return make_sheet(reference, condition, box_papers, len(kept),
                          round(statistics.median(kept)), "case", None)

    neighbors = get_neighbors(condition, box_papers)
    neighbor_prices = gather_prices(model_cases, neighbors)

    # Rule 2: 1 to 4 listings, 50/50 between the case and all its neighbors
    if target:
        base = target + neighbor_prices  # new list, the cases are not modified
        case_kept = filter_outliers(target, base)
        neighbor_kept = filter_outliers(neighbor_prices, base)
        if case_kept and neighbor_kept:
            price = (statistics.median(case_kept) + statistics.median(neighbor_kept)) / 2
            logging.debug(f'{len(case_kept)} prices found')
            return make_sheet(reference, condition, box_papers,
                              len(case_kept) + len(neighbor_kept),
                              round(price), "case_and_neighbors", EXTRAPOLATED)
        # Rule 2b: 1 to 4 listings and no usable neighbor, median of the case alone
        if case_kept and not neighbor_kept:
            logging.debug(f'{len(case_kept)} prices found, no usable neighbor')
            return make_sheet(reference, condition, box_papers, len(case_kept),
                              round(statistics.median(case_kept)), "case_only", FEW_LISTINGS)

    # Rule 3: empty case (or nothing usable left in rule 2), neighbors only
    kept = filter_outliers(neighbor_prices)
    if kept:
        logging.debug(f'{len(kept)} prices found')
        return make_sheet(reference, condition, box_papers, len(kept),
                          round(statistics.median(kept)), "neighbors", EXTRAPOLATED)

    # Rule 4: no price in the case nor in its neighbors
    logging.debug('0 prices found')
    return make_sheet(reference, condition, box_papers, 0, None, None, NO_DATA)


