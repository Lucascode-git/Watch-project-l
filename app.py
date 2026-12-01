from flask import Flask, request, abort, url_for
from werkzeug.exceptions import HTTPException
from db import db 
from pymongo import ReturnDocument
import datetime
import statistics


app = Flask(__name__)
app.json.sort_keys = False

API = '/v1.0/api'

@app.errorhandler(HTTPException)
def handle_exception(e):
    return {"error": e.name, "description": e.description}, e.code


@app.route(f'{API}/watch', methods=['GET'])
def watch_list():
    allwatchs = []
    for watch in db.WATCH.find({}, {'_id':0}):
        allwatchs.append(watch)
    return allwatchs

            