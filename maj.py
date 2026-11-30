from db import db, client 
from read_csv import watch_list


inserted = 0
maj = 0
no_change = 0

for w in watch_list:
    test = db.WATCH.find_one({'id': w['id']})
    if test is None: 
        db.WATCH.insert_one(w)
        total += 1
    if test['status'] == w['status']:
        no_change += 1
    else:
        db.WATCH.find_one_and_update({'id': w['id']}, {'$set': {'status': w['status']}})
        maj += 1

print('Inserted', inserted)
print('Maj', maj)
print('No change', no_change)