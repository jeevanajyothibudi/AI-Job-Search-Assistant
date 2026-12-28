from app.core.database import Base, engine
from app.models.user import User
from app.models.job import JobApplication
from app.models.resume import Resume
from app.models.profile import ApplicationProfile
from app.models.reward import Reward

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")