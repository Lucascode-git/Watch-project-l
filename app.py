from flask import Flask, request, abort, url_for, jsonify
from werkzeug.exceptions import HTTPException
from db import db 
from pymongo import ReturnDocument
import datetime
import statistics
from functions import build_cases, compute_listing, load_listings, estimate
import logging
from pymongo.errors import PyMongoError``

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)

app = Flask(__name__)
app.json.sort_keys = False

try:
    docs = load_listings(db.WATCH)
    listings = compute_listing(docs)
    cases = build_cases(listings)
    logging.info(f"Loaded {len(listings)} listings, {len(cases)} cases")
except PyMongoError:
    logging.exception("Atlas unreachable at startup")
    raise


API = '/v1.0/api'


# FILTERS ----------------------------
@app.errorhandler(HTTPException)
def handle_exception(e):
    return {"error": e.name, "description": e.description}, e.code

# FUNCTIONS ----------------------------
# In -- function.py --


# ROUTES ----------------------------         

@app.route(f'{API}/watch', methods=['GET'])
def watch_list():
    allwatchs = []
    for watch in db.WATCH.find({}, {'_id':0}):
        allwatchs.append(watch)
    return allwatchs 

@app.route('/estimate', methods=['GET'])
def estimate_route():
    reference = request.args.get('reference')
    condition = request.args.get('condition')
    box_papers = request.args.get('box_papers')

    missing = [name for name, val in [
        ("reference", reference),
        ("condition", condition),
        ("box_papers", box_papers)] if not val or not val.strip()]
    if missing:
        msg = f"Bad or missing Input: {', '.join(missing)}"
        app.logger.warning(f"Refused: {msg}")
        return jsonify({"error": msg}), 400

    try :
        sheet = estimate(cases, reference, condition, box_papers)
        if sheet['listings_count'] == 0:
            app.logger.info(f"No listing in this cell: {reference} {condition} {box_papers}")
        else:
            app.logger.info(f"Estimate OK: {reference} {condition} {box_papers} -> {sheet['median_price']}")
        return jsonify(sheet), 200

    except ValueError as e:
        app.logger.warning(f"Refused: {e}")
        return jsonify({"error": str(e)}), 400
    except Exception:
        app.logger.exception(f"Unexpected error: {reference} {condition} {box_papers}")
        return jsonify({"error": "Internal error, please try again later"}), 500
    
