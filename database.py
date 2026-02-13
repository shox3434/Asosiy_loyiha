from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy import ForeignKey
import os 
from dotenv import load_dotenv
load_dotenv()
SQLALCHAMY_DATABASE_URL = os.getenv("DATABASE_URL")
Base = declarative_base()
engine = create_engine(
    SQLALCHAMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=10,
    max_overflow=20
)

sessionlocal = sessionmaker(
    autocommit = False,
    autoflush= False,
    bind=engine
)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True)
    otp_code = Column(String, nullable=True)
    role = Column(String, nullable=True)
    jobs = relationship("Job", back_populates="owner")
Base.metadata.create_all(bind=engine)

class Job(Base):
    __tablename__ = "Jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String,index=True)
    description = Column(String)
    salary = Column(String, nullable=True)
    location = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="jobs")
    
Base.metadata.create_all(bind=engine)

def get_db():
    db =sessionlocal()
    try:
        yield db
    finally:
        db.close()
    