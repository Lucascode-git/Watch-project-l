import pymongo
import certifi
import os
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv('KEY_MONGODB')

URL = f'mongodb+srv://lf16code_db_user:{KEY}@30daysofpython.ozjjgep.mongodb.net/'
client = pymongo.MongoClient(URL, tlsCAFile=certifi.where())
db = client['WATCH']