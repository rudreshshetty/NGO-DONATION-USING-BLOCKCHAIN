from pymongo import MongoClient
from config import Config

class MongoDatabase:
    """MongoDB database connection and operations"""
    
    def __init__(self):
        self.client = None
        self.db = None
        self.connected = False
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=2000)
            self.client.admin.command('ping')
            self.db = self.client[Config.MONGODB_DB]
            self.connected = True
            print(f"Connected to MongoDB: {Config.MONGODB_DB}")
            return True
        except Exception as e:
            print(f"MongoDB connection failed: {e}")
            self.connected = False
            return False
    
    def get_db(self):
        """Get database instance"""
        return self.db
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            print("MongoDB connection closed")

# Initialize database connection
db_instance = MongoDatabase()

# MongoDB Collections
def get_users_collection():
    """Get users collection"""
    return db_instance.db['users'] if db_instance.db is not None else None

def get_ngos_collection():
    """Get NGOs collection"""
    return db_instance.db['ngos'] if db_instance.db is not None else None

def get_donations_collection():
    """Get donations collection"""
    return db_instance.db['donations'] if db_instance.db is not None else None

def get_expenditures_collection():
    """Get expenditures collection"""
    return db_instance.db['expenditures'] if db_instance.db is not None else None
