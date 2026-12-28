
from pymongo import MongoClient
from app.utils.config import MONGO_URI, MONGO_DATABASE

# MongoDB client
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Database
mongo_db = client[MONGO_DATABASE]

# Collections
call_transcripts = mongo_db["call_transcripts"]
extracted_details = mongo_db["extracted_details"]
decision_logs = mongo_db["decision_logs"]
human_handoffs = mongo_db["human_handoffs"]

def test_mongo_connection():
    """Test MongoDB connectivity."""
    try:
        client.admin.command("ping")
        return True
    except Exception as error:
        print(f"MongoDB connection failed: {error}")
        return False
