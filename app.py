from flask import Flask, request, abort, url_for
from werkzeug.exceptions import HTTPException
from db import db 
from pymongo import ReturnDocument
import datetime
import statistics


app = Flask('__name__')


API = '/v1.O/api'


@app.route(f'{API}/watch', methods=['GET'])
def watch_list():
    allwatchs = []
    for watch in db.WATCH.find({}, {'_id':0}):
        allwatchs.append(watch)
    return allwatchs

