from app.database.postgres import engine
from app.database.models import Base

def initialize_database():
    print("Creating RepairVoice AI database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")

if __name__ == "__main__":
    initialize_database()
