from pymongo import MongoClient
from config import Config

_client = None
_indexes_ready = False

def get_db():
    global _client, _indexes_ready
    if _client is None:
        _client = MongoClient(
            Config.MONGODB_URI,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
        )

    db = _client[Config.MONGODB_DB_NAME]
    if not _indexes_ready:
        try:
            db.contacts.create_index("user_id")
            db.groups.create_index("user_id")
            db.campaigns.create_index([("user_id", 1), ("created_at", -1)])
            db.sent_emails.create_index([("user_id", 1), ("status", 1)])
            _indexes_ready = True
        except Exception:
            # The app can still serve reads if index creation permissions are unavailable.
            pass
    return db
