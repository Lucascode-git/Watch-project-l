"""Small fake listings to test edge cases of the estimate, without Atlas."""

# Target: ("GOOD", "naked") -> empty.
# Its neighbors (no diagonals): ("VERY GOOD", "naked") and ("GOOD", "box or papers only") -> empty too.
# ("VERY GOOD", "box or papers only") is a diagonal: it has listings, but must NOT be used.
# ("NEW", "box and papers") has 5 listings: a valid cell to compare with.

FAKE_LISTINGS = [
    {"reference": "116610LN", "condition": "very good", "box_papers": "box or papers only", "price": 11800},
    {"reference": "116610LN", "condition": "very good", "box_papers": "box or papers only", "price": 12100},
    {"reference": "116610LN", "condition": "new", "box_papers": "box papers", "price": 14500},
    {"reference": "116610LN", "condition": "new", "box_papers": "box papers", "price": 14700},
    {"reference": "116610LN", "condition": "new", "box_papers": "box papers", "price": 14900},
    {"reference": "116610LN", "condition": "new", "box_papers": "box papers", "price": 15100},
    {"reference": "116610LN", "condition": "new", "box_papers": "box papers", "price": 15300},
]

RAW_DOCS = [
    {"id": 1, "reference": "116610LN", "condition": "GOOD", "box_papers": "naked", "price_dollars": 12000},
    {"id": 2, "reference": " 116610ln ", "condition": " Very Good", "box_papers": "Box Papers ", "price_dollars": "13500"},
    {"id": 3, "reference": "116610LN", "condition": "NEW", "box_papers": "box papers", "price_dollars": "UNKNOW"},
    {"id": 4, "reference": "116610LN", "condition": "NEW", "box_papers": "box papers", "price_dollars": "14,500"},
    {"id": 5, "reference": "116610LN", "condition": "NEW", "box_papers": "box papers", "price_dollars": ""},
    {"id": 6, "reference": "116610LN", "condition": "NEW", "box_papers": "box papers"},
]