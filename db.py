import os

import certifi
import pymongo
from dotenv import load_dotenv

# Locally, load variables from .env; on the server, systemd provides them
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    # Stop at startup with a clear message, without ever printing the URI
    raise RuntimeError("MONGODB_URI is not set")

client = pymongo.MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=3000,
    tlsCAFile=certifi.where(),
)
db = client["WATCH"]