from app import app, db
import sqlite3

def migrate():
    print("Migrating database...")
    from sqlalchemy import text
    
    with app.app_context():
        # Use SQLAlchemy engine to avoid path issues
        engine = db.engine
        
        with engine.connect() as conn:
            # Check columns
            # For SQLite, we can inspect PRAGMA
            result = conn.execute(text("PRAGMA table_info(message)"))
            columns = [row[1] for row in result.fetchall()]
            print(f"Current columns: {columns}")
            
            if 'attachment_type' not in columns:
                print("Adding 'attachment_type' column...")
                conn.execute(text("ALTER TABLE message ADD COLUMN attachment_type TEXT"))
                
            if 'attachment_path' not in columns:
                print("Adding 'attachment_path' column...")
                conn.execute(text("ALTER TABLE message ADD COLUMN attachment_path TEXT"))
                
            conn.commit()
            print("Migration complete.")

if __name__ == "__main__":
    migrate()
