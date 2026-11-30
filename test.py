from db import db 

all = list(db.WATCH.find({}))
print(type(all))

def watch_list():
    allwatchs = []
    for watch in db.WATCH.find({}, {'_id':0}):
        allwatchs.append(watch)
    return allwatchs

print(watch_list())