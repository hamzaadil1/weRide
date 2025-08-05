#!/usr/bin/env python3
"""
Database schema migration script to fix PostgreSQL schema issues
"""

import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def fix_database_schema():
    """Fix the PostgreSQL database schema by adding missing columns"""
    
    # Database connection parameters
    db_url = os.getenv('SQLALCHEMY_DATABASE_URI', 'postgresql://postgres:1234@localhost:5432/weride_db')
    
    # Parse the database URL
    if db_url.startswith('postgresql://'):
        # Extract connection parameters
        import re
        match = re.match(r'postgresql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', db_url)
        if match:
            user, password, host, port, database = match.groups()
        else:
            print("❌ Could not parse database URL")
            return False
    else:
        print("❌ Only PostgreSQL databases are supported by this migration")
        return False
    
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host=host,
            port=int(port),
            database=database,
            user=user,
            password=password
        )
        
        cursor = conn.cursor()
        
        print("🔄 Connected to PostgreSQL database")
        
        # Check if passenger_id column exists in ride table
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='ride' AND column_name='passenger_id';
        """)
        
        passenger_id_exists = cursor.fetchone() is not None
        
        if not passenger_id_exists:
            print("➕ Adding missing passenger_id column to ride table...")
            cursor.execute("""
                ALTER TABLE ride 
                ADD COLUMN passenger_id INTEGER;
            """)
            
            cursor.execute("""
                ALTER TABLE ride 
                ADD CONSTRAINT fk_ride_passenger 
                FOREIGN KEY (passenger_id) REFERENCES "user"(id);
            """)
            
            print("✅ Added passenger_id column with foreign key constraint")
        else:
            print("ℹ️  passenger_id column already exists")
        
        # Check other missing columns and add them if needed
        required_columns = [
            ('driver_id', 'INTEGER'),
            ('pickup_address', 'VARCHAR(300)'),
            ('pickup_lat', 'FLOAT'),
            ('pickup_lng', 'FLOAT'),
            ('destination_address', 'VARCHAR(300)'),
            ('destination_lat', 'FLOAT'),
            ('destination_lng', 'FLOAT'),
            ('passenger_offer', 'FLOAT'),
            ('driver_counter_offer', 'FLOAT'),
            ('final_price', 'FLOAT'),
            ('estimated_distance', 'FLOAT'),
            ('estimated_duration', 'INTEGER'),
            ('status', 'VARCHAR(30)'),
            ('requested_at', 'TIMESTAMP'),
            ('accepted_at', 'TIMESTAMP'),
            ('pickup_time', 'TIMESTAMP'),
            ('completed_at', 'TIMESTAMP'),
            ('arrival_call_made', 'BOOLEAN'),
            ('safety_check_made', 'BOOLEAN'),
            ('feedback_call_made', 'BOOLEAN')
        ]
        
        for column_name, column_type in required_columns:
            cursor.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='ride' AND column_name=%s;
            """, (column_name,))
            
            if cursor.fetchone() is None:
                print(f"➕ Adding missing column: {column_name}")
                if column_name == 'status':
                    cursor.execute(f"""
                        ALTER TABLE ride 
                        ADD COLUMN {column_name} {column_type} DEFAULT 'pending';
                    """)
                elif 'BOOLEAN' in column_type:
                    cursor.execute(f"""
                        ALTER TABLE ride 
                        ADD COLUMN {column_name} {column_type} DEFAULT FALSE;
                    """)
                else:
                    cursor.execute(f"""
                        ALTER TABLE ride 
                        ADD COLUMN {column_name} {column_type};
                    """)
        
        # Commit all changes
        conn.commit()
        print("✅ Database schema migration completed successfully!")
        
        # Test the schema by running a simple query
        cursor.execute("SELECT COUNT(*) FROM ride;")
        ride_count = cursor.fetchone()[0]
        print(f"📊 Current rides in database: {ride_count}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Database migration failed: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

if __name__ == "__main__":
    print("🔧 Starting Database Schema Migration...")
    print("="*50)
    
    success = fix_database_schema()
    
    print("="*50)
    if success:
        print("🎉 Migration completed successfully!")
        print("💡 You can now restart your Flask app and test the dashboard")
    else:
        print("❌ Migration failed. Please check the error messages above.")
