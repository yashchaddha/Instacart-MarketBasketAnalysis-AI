"""Database connection and management."""
import logging
from contextlib import contextmanager
from typing import Generator
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool

from app.config import settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections using SQLAlchemy."""
    
    def __init__(self):
        self.engine = None
        self.session_factory = None
        self._initialize()
    
    def _initialize(self):
        """Initialize database connection pool."""
        try:
            self.engine = create_engine(
                settings.DATABASE_URL,
                poolclass=NullPool,
                echo=settings.DEBUG,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20
            )
            self.session_factory = sessionmaker(
                bind=self.engine,
                autocommit=False,
                autoflush=False
            )
            logger.info("Database connection pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Get a database session with context management."""
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    def execute_query(self, query: str, params: dict = None) -> list:
        """Execute a raw SQL query and return results."""
        with self.get_session() as session:
            result = session.execute(text(query), params or {})
            return [dict(row) for row in result]
    
    def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            with self.get_session() as session:
                session.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False


# Global database manager instance
db_manager = DatabaseManager()


class PostgreSQLConnection:
    """Direct PostgreSQL connection for COPY operations."""
    
    @staticmethod
    def get_connection():
        """Get a raw psycopg2 connection."""
        try:
            conn = psycopg2.connect(settings.DATABASE_URL)
            return conn
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    @staticmethod
    @contextmanager
    def get_cursor(dictionary: bool = True):
        """Get a database cursor with context management."""
        conn = PostgreSQLConnection.get_connection()
        try:
            cur = conn.cursor(cursor_factory=RealDictCursor if dictionary else None)
            yield cur, conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database cursor error: {e}")
            raise
        finally:
            cur.close()
            conn.close()

