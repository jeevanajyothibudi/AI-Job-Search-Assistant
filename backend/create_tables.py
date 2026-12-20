from app.core.database import Base, engine
from app.models.user import User
from app.models.job import JobApplication
from app.models.resume import Resume

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")