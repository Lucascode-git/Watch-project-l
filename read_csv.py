import csv 
import json

with open("Watchprices.csv", newline="", encoding="utf-8") as f:
    datas = []
    for line in csv.DictReader(f):
        datas.append(line)

for i in datas:
    for k, v in i.items():
        if v == "":
            i[k] = None
    if i['price_dollars']:
        try:
            price = int(i['price_dollars'])
            i['price_dollars'] = price
        except ValueError:
            i['price_dollars'] = None

    if i['year']:
        try:
            year = int(i['year'])
            i['year'] = year
        except ValueError:
            i['year'] = None

watch_list = datas
