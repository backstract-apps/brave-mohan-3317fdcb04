

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-8e08ef686db14076b18afbcfdb5eddad-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0NDgwOTAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNjk0LTk3MDEtNzZhNC1iZmNlLTQ0ZTk1OTFhNjJhNSJdfSwicnciOnsibnMiOlsiMDE5ZWM2OTQtOTcwMS03NmE0LWJmY2UtNDRlOTU5MWE2MmE1Il19fSwicmlkIjoiYzY3MWFlOTQtZjRlNy00NmY2LTkwZDUtZWM4MmJmYjFlZjhlIn0.nVD7e7QogkGa1GNj2kVHsbH2cexiOqR-iujPb59BhB_lQXHUXv7JxRklaE6KqddrcDLYO7zlaZtwUaD_en8aBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

