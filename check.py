from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI"))
db = client["unmute_db"]

docs = db.dataset_urls.find().limit(5)

for d in docs:
    d.pop("_id", None)
    print(d)
