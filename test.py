from db import db 

all = list(db.WATCH.find({}))
print(all)