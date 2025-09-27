from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

class DatabaseConfig:
    """Database configuration and connection management"""
    
    def __init__(self):
        self.mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        self.db_name = os.getenv('MONGODB_DB_NAME', 'research_assistant')
        self.client = None
        self.db = None
        
    def connect(self):
        """Establish connection to MongoDB"""
        try:
            self.client = MongoClient(self.mongodb_uri)
            # Test connection
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            logging.info(f"Successfully connected to MongoDB database: {self.db_name}")
            return True
        except ConnectionFailure as e:
            logging.error(f"Failed to connect to MongoDB: {e}")
            return False
    
    def disconnect(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logging.info("MongoDB connection closed")
    
    def get_database(self):
        """Get database instance"""
        if self.db is None:
            self.connect()
        return self.db
    
    def create_indexes(self):
        """Create indexes for better query performance"""
        if self.db is None:
            self.connect()
            
        # Create indexes for papers collection
        papers_collection = self.db.papers
        
        # Text index for full-text search
        papers_collection.create_index([
            ("title", "text"),
            ("abstract", "text"),
            ("full_text", "text"),
            ("authors", "text")
        ])
        
        # Index for metadata fields
        papers_collection.create_index("arxiv_id")
        papers_collection.create_index("pubmed_id")
        papers_collection.create_index("publication_date")
        papers_collection.create_index("categories")
        
        # Index for vector embeddings (if using MongoDB Atlas Vector Search)
        # Uncomment if using Atlas Vector Search
        # papers_collection.create_index([("embedding", "2dsphere")])
        
        logging.info("Database indexes created successfully")

# Global database instance
db_config = DatabaseConfig()