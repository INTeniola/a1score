#!/usr/bin/env python3
"""
Database setup script for A1Score application.
This script helps initialize the database and run migrations.
"""

import os
import sys
from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.database import Base
from app.models import user, document, study_session, quiz, quiz_attempt, user_progress

def create_database():
    """Create the database if it doesn't exist"""
    # Extract database name from URL
    db_url = settings.DATABASE_URL
    if db_url.startswith("postgresql://"):
        # For PostgreSQL, we need to connect to the default database first
        # to create our target database
        base_url = db_url.rsplit('/', 1)[0] + '/postgres'
        engine = create_engine(base_url)
        
        # Extract database name
        db_name = db_url.split('/')[-1]
        
        with engine.connect() as conn:
            # Check if database exists
            result = conn.execute(text(
                "SELECT 1 FROM pg_database WHERE datname = :db_name"
            ), {"db_name": db_name})
            
            if not result.fetchone():
                # Create database
                conn.execute(text(f"CREATE DATABASE {db_name}"))
                print(f"Database '{db_name}' created successfully")
            else:
                print(f"Database '{db_name}' already exists")
    
    else:
        print("This script currently only supports PostgreSQL")

def create_tables():
    """Create all tables"""
    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    print("All tables created successfully")

def main():
    """Main setup function"""
    print("Setting up A1Score database...")
    
    try:
        # Create database
        create_database()
        
        # Create tables
        create_tables()
        
        print("Database setup completed successfully!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the application: uvicorn main:app --reload")
        print("3. Access the API docs at: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"Error setting up database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
