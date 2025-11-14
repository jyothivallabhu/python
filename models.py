from sqlalchemy import Table, Boolean, Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    useremail = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(300))
    disabled = Column(Boolean, default=False)
    
    # Relationship to posts
    posts = relationship("Post", back_populates="owner", cascade="all, delete-orphan")


class Post(Base):
    __tablename__ = 'posts'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(50))
    description = Column(String(500))
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Relationship to user
    owner = relationship("User", back_populates="posts")
