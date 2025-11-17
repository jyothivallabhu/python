from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from datetime import datetime, timedelta
from typing import Annotated, Optional, List
import models
from database import engine, Sessionlocal
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from passlib.context import CryptContext



SECRET_KEY = "792eb801de3252e8d56d670921c586109d86981f1feeb03ddbb86e0104ebf5c6"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=engine)

# Pydantic models
class Token(BaseModel):
    access_token: str
    token_type: str
    user: "UserBase"


class TokenData(BaseModel):
    username: Optional[str] = None


class PostBase(BaseModel):
    title: str
    description: str 


class PostResponse(PostBase):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class UserRegister(BaseModel):
    username: str
    useremail: str
    password: str


class UserBase(BaseModel):
    id: int
    username: str
    useremail: str
    model_config = ConfigDict(from_attributes=True)


class UserInDB(UserBase):
    hashed_password: str
    disabled: Optional[bool] = False


# Security
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    try:
        return pwd_context.hash(password)
    except Exception as e:
        print(f"Hashing error: {e}")
        return None


def authenticate_user(db: Session, username: str, password: str):
    # Try to authenticate by username first, then by email
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        # If not found by username, try by email
        user = db.query(models.User).filter(models.User.useremail == username).first()
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


async def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    print(f"[get_current_user] Received token: {token[:50] if token else 'None'}...")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print(f"[get_current_user] Decoded payload: {payload}")
        username: str = payload.get("sub")
        if username is None:
            print("[get_current_user] Username is None")
            raise credential_exception
        token_data = TokenData(username=username)
    except JWTError as e:
        print(f"[get_current_user] JWTError: {e}")
        raise credential_exception

    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None:
        print(f"[get_current_user] User not found: {token_data.username}")
        raise credential_exception
    
    print(f"[get_current_user] User found: {user.username}")
    return user


async def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


# Auth Endpoints
@app.post("/auth/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user: UserRegister, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.useremail == user.useremail)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Hash password and create user
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        useremail=user.useremail,
        hashed_password=hashed_password,
        disabled=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {
        "id": db_user.id,
        "username": db_user.username,
        "useremail": db_user.useremail,
        "message": "User registered successfully"
    }


@app.post("/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login user and get access token"""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "useremail": user.useremail
        }
    }


@app.post("/token", response_model=Token)
async def login_for_swagger(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login endpoint for Swagger UI - accepts username or email as 'username' field"""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password. Use username or email in the username field.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "useremail": user.useremail
        }
    }


@app.post("/auth/logout", status_code=status.HTTP_200_OK)
async def logout(current_user: models.User = Depends(get_current_active_user)):
    """Logout user (client should discard the token)"""
    print(f"[logout] User logging out: {current_user.username}")
    return {
        "message": "Logged out successfully",
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "useremail": current_user.useremail
        }
    }

@app.get("/posts", response_model=List[PostResponse])
async def get_user_posts(current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get all posts for the current user"""
    posts = db.query(models.Post).filter(models.Post.user_id == current_user.id).all()
    return posts


@app.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(post: PostBase, current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Create a new post for the current user"""
    db_post = models.Post(
        title=post.title,
        description=post.description,
        user_id=current_user.id
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


@app.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, post: PostBase, current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Update a post (only by the post owner)"""
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    
    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if db_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own posts"
        )
    
    db_post.title = post.title
    db_post.description = post.description
    db.commit()
    db.refresh(db_post)
    return db_post


@app.delete("/posts/{post_id}", status_code=status.HTTP_200_OK)
async def delete_post(post_id: int, current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Delete a post (only by the post owner)"""
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    
    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if db_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own posts"
        )
    
    db.delete(db_post)
    db.commit()
    return {"message": "Post deleted successfully"}



