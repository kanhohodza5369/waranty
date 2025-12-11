import os
from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy without app context
db = SQLAlchemy()


def init_db(app):
    # Set default database URI - will try Supabase first, then fallback to SQLite
    if not hasattr(app, '_db_configured'):
        try:
            # Try to get Supabase URL from environment or use default
            database_url = os.environ.get("DATABASE_URL")
            if not database_url:
                # Use default Supabase format (user needs to set DATABASE_URL env var with correct password)
                database_url = "sqlite:///warranty.db"  # Default to SQLite for now
            
            app.config["SQLALCHEMY_DATABASE_URI"] = database_url
            
            # Only set engine options for PostgreSQL
            if "postgresql" in database_url:
                app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
                    "pool_recycle": 300,
                    "pool_pre_ping": True,
                    "pool_size": 10,
                    "max_overflow": 20,
                }
            
            # Initialize database
            db.init_app(app)
            app._db_configured = True
            
            # Test connection only for PostgreSQL
            if "postgresql" in database_url:
                with app.app_context():
                    try:
                        db.engine.connect()
                        print("Supabase database connected successfully!")
                    except Exception as e:
                        print(f"Supabase connection failed: {e}")
                        print("Please check your DATABASE_URL environment variable")
                        
        except Exception as e:
            print(f"Database configuration error: {e}")
            # Ensure we have a working configuration
            if not hasattr(app, '_db_configured'):
                app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///warranty.db"
                db.init_app(app)
                app._db_configured = True