
from app.database.postgres import test_postgres_connection
from app.database.mongo import test_mongo_connection

print("\nTesting database connections...\n")

postgres_status = test_postgres_connection()
mongo_status = test_mongo_connection()

print("PostgreSQL:", "CONNECTED" if postgres_status else "FAILED")
print("MongoDB:", "CONNECTED" if mongo_status else "FAILED")

if postgres_status and mongo_status:
    print("\nBoth databases are working!")
