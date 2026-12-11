import pytest
from functions import build_cases, estimate, compute_listing

LISTINGS = [
    {"id":1, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": 10200},
    {"id":2, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": 9800},
    {"id":3, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": 12500},
    {"id":4, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": 10500},
    {"id":5, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": 11000},
    {"id":6, "reference": "116610LN", "condition": "good", "box_papers": "box papers", "price_dollars": 9000},
]
# Test 1: good median price
def test_valid_len_median():
    case = build_cases(compute_listing(LISTINGS))
    sheet = estimate(case, '116610LN', 'new', 'box papers')
    assert sheet['listings_count'] == 5
    assert sheet['median_price'] == 10500

# Test 2: a reference that does not exist is refused
def test_unknown_model_is_refused():
    case = build_cases(compute_listing(LISTINGS))
    with pytest.raises(ValueError, match='Unknown Reference: 116610LNNNN'): 
        estimate(case, '116610LNNNN', 'good', 'box papers')

# Test 3: a condition that does not exist is refused
def test_unknown_condition_is_refused():
    cases = build_cases(compute_listing(LISTINGS))
    with pytest.raises(ValueError, match="Unknown Condition: excellent"):
        estimate(cases, "116610LN", "excellent", "box papers")


# Test 4: a box_papers value that does not exist is refused
def test_unknown_box_papers_is_refused():
    cases = build_cases(compute_listing(LISTINGS))
    with pytest.raises(ValueError, match="Unknown Box/Papers: box"):
        estimate(cases, "116610LN", "new", "box")


# Test 5: an input that is not text is refused (isinstance check)
def test_non_text_input_is_refused():
    cases = build_cases(compute_listing(LISTINGS))
    with pytest.raises(ValueError, match="condition must be text, got: None"):
        estimate(cases, "116610LN", None, "box papers")


# Test 6: a case with fewer than 5 listings is extrapolated with its neighbors (rule 2)
# very good / box papers: 2 listings (9500, 9700)
# neighbors: good / box papers (9000) and new / box papers (10200, 9800, 12500, 10500, 11000)
# case median 9600, neighbors median 10350, price (9600 + 10350) / 2 = 9975
LISTINGS_FEW = LISTINGS + [
    {"id": 7, "reference": "116610LN", "condition": "very good", "box_papers": "box papers", "price_dollars": 9500},
    {"id": 8, "reference": "116610LN", "condition": "very good", "box_papers": "box papers", "price_dollars": 9700},
]


def test_few_listings_are_extrapolated():
    cases = build_cases(compute_listing(LISTINGS_FEW))
    sheet = estimate(cases, "116610LN", "very good", "box papers")
    assert sheet["method"] == "case_and_neighbors"
    assert sheet["warning"] == "Price extrapolated from close conditions"
    assert sheet["median_price"] == 9975


# Test 7: an empty case whose neighbors are empty too gives no price, without error (rule 4)
# good / naked: no listing; its neighbors very good / naked and good / box or papers only: no listing
def test_empty_case_gives_no_price():
    cases = build_cases(compute_listing(LISTINGS))
    sheet = estimate(cases, "116610LN", "good", "naked")
    assert sheet["listings_count"] == 0
    assert sheet["median_price"] is None
    assert sheet["warning"] == "No price available for this condition"


# Test 8: unreadable prices are skipped by compute_listing, the others are kept
LISTINGS_BAD_PRICES = [
    {"id": 1, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": 10200},
    {"id": 2, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": "UNKNOW"},
    {"id": 3, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": "12,500"},
    {"id": 4, "reference": "116610LN", "condition": "new", "box_papers": "box papers", "price_dollars": "9800"},
]

# Test 9: not case sensitivee
def test_unreadable_prices_are_skipped():
    listings = compute_listing(LISTINGS_BAD_PRICES)
    assert len(listings) == 2
    assert [listing["price"] for listing in listings] == [10200.0, 9800.0]

@pytest.mark.parametrize("reference, condition, box_papers, expected", [
    ('116610LN', 'new', 'box papers', 10500),
    ('116610ln', 'New', 'Box papers', 10500),
    ('116610LN  ', 'neW', 'BOX papers', 10500),
    ('116610LN  ', 'GOOD ', 'BOX papers', 9000)
])
def test_median_by_cell(reference, condition, box_papers, expected):
    cells = build_cases(compute_listing(LISTINGS))
    assert estimate(cells, reference, condition, box_papers)['median_price']==expected



