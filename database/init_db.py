from sqlalchemy import text

from database.connection import Base, engine
from database.models import Document, DocumentChunk


def init_db():
    with engine.begin() as conn:
        conn.execute(
            text("CREATE EXTENSION IF NOT EXISTS vector")
        )

    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully!")


if __name__ == "__main__":
    init_db()