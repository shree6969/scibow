from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from motor.motor_asyncio import AsyncIOMotorDatabase
import os
import json
from pathlib import Path
from typing import List, Optional, Dict
from pydantic import BaseModel
from jose import JWTError, jwt
from bson import ObjectId

from .database import get_db, init_db, test_connection
from .auth import authenticate_user, create_user, create_access_token, get_user_by_username, SECRET_KEY, ALGORITHM
from .session_manager import (
    create_session, end_session, get_active_session, save_answer,
    get_session_stats, get_user_analytics
)

app = FastAPI(title="Science Bowl Quiz API")

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000,http://localhost"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()
DATA_DIR = Path(__file__).parent.parent / "data" / "mit"


async def get_database() -> AsyncIOMotorDatabase:
    """Get database instance"""
    return get_db()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: AsyncIOMotorDatabase = Depends(get_database)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = await get_user_by_username(db, username)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str


class QuestionResponse(BaseModel):
    id: int
    question: str
    options: List[str]
    correct_answer: str
    category: Optional[str] = None
    phase: Optional[str] = None
    subject: Optional[str] = None


class QuizSetResponse(BaseModel):
    filename: str
    name: str
    question_count: int


class AnswerRequest(BaseModel):
    question_id: int
    question_text: str
    selected_answer: str
    correct_answer: str
    is_correct: bool
    subject: Optional[str] = None
    phase: Optional[str] = None
    category: Optional[str] = None
    response_time_ms: Optional[int] = None


@app.on_event("startup")
async def startup_event():
    try:
        connected = await test_connection()
        if connected:
            await init_db()
            print("✓ Database initialized successfully")
        else:
            print("⚠ Warning: Database connection failed")
            print("⚠ Server will start but authentication and session features will not work")
    except Exception as e:
        print(f"⚠ Warning: Database initialization failed: {e}")
        print("⚠ Server will start but authentication and session features will not work")


@app.get("/")
async def root():
    return {"message": "Science Bowl Quiz API"}


@app.post("/api/auth/register")
async def register(request: RegisterRequest, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Register a new user"""
    try:
        user = await create_user(db, request.username, request.password)
        if not user:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        access_token = create_access_token(data={"sub": user["username"]})
        return {"access_token": access_token, "token_type": "bearer", "user_id": str(user["_id"])}
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        if "connection" in error_msg.lower() or "timeout" in error_msg.lower():
            error_msg = "Database connection failed. Please check MongoDB is running and credentials are correct."
        print(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail=error_msg)


@app.post("/api/auth/login")
async def login(request: LoginRequest, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Login and get access token"""
    try:
        user = await authenticate_user(db, request.username, request.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        access_token = create_access_token(data={"sub": user["username"]})
        return {"access_token": access_token, "token_type": "bearer", "user_id": str(user["_id"])}
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        if "connection" in error_msg.lower() or "timeout" in error_msg.lower():
            error_msg = "Database connection failed. Please check MongoDB is running and credentials are correct."
        print(f"Login error: {e}")
        raise HTTPException(status_code=500, detail=error_msg)


@app.get("/api/auth/me")
async def get_current_user_info(current_user = Depends(get_current_user)):
    """Get current user information"""
    return {"user_id": str(current_user["_id"]), "username": current_user["username"]}


@app.post("/api/sessions/start")
async def start_session(
    quiz_set: Optional[str] = None,
    subject_filter: Optional[str] = None,
    current_user = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Start a new quiz session"""
    active_session = await get_active_session(db, current_user["_id"])
    if active_session:
        raise HTTPException(status_code=400, detail="Active session already exists")
    
    session = await create_session(db, current_user["_id"], quiz_set, subject_filter)
    return {
        "session_id": str(session["_id"]),
        "started_at": session["started_at"].isoformat(),
        "quiz_set": session.get("quiz_set"),
        "subject_filter": session.get("subject_filter")
    }


@app.post("/api/sessions/{session_id}/end")
async def end_quiz_session(
    session_id: str,
    current_user = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """End a quiz session"""
    try:
        session_obj_id = ObjectId(session_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid session ID")
    
    session = await db.quiz_sessions.find_one({"_id": session_obj_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["user_id"] != current_user["_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    session = await end_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    stats = await get_session_stats(db, session_obj_id)
    return {
        "session_id": str(session["_id"]),
        "ended_at": session["ended_at"].isoformat(),
        "stats": stats
    }


@app.get("/api/sessions/active")
async def get_active_session_info(
    current_user = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get active session information"""
    session = await get_active_session(db, current_user["_id"])
    if not session:
        return {"active": False}
    
    stats = await get_session_stats(db, session["_id"])
    return {
        "active": True,
        "session_id": str(session["_id"]),
        "started_at": session["started_at"].isoformat(),
        "quiz_set": session.get("quiz_set"),
        "subject_filter": session.get("subject_filter"),
        "stats": stats
    }


@app.post("/api/answers")
async def submit_answer(
    answer: AnswerRequest,
    current_user = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Save an answer"""
    active_session = await get_active_session(db, current_user["_id"])
    if not active_session:
        raise HTTPException(status_code=400, detail="No active session")
    
    saved_answer = await save_answer(
        db,
        current_user["_id"],
        active_session["_id"],
        answer.question_id,
        answer.question_text,
        answer.selected_answer,
        answer.correct_answer,
        answer.is_correct,
        answer.subject,
        answer.phase,
        answer.category,
        answer.response_time_ms
    )
    
    return {"answer_id": str(saved_answer["_id"]), "saved": True}


@app.get("/api/analytics")
async def get_analytics(
    current_user = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get user analytics"""
    analytics = await get_user_analytics(db, current_user["_id"])
    return analytics


@app.get("/api/quiz-sets", response_model=List[QuizSetResponse])
async def get_quiz_sets():
    """Get list of available quiz sets (JSON files)"""
    json_files = sorted(DATA_DIR.glob("*.json"))
    quiz_sets = []
    
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                question_count = len(data.get('questions', []))
                quiz_sets.append(QuizSetResponse(
                    filename=json_file.name,
                    name=json_file.stem.replace("_", " ").title(),
                    question_count=question_count
                ))
        except Exception as e:
            print(f"Error loading {json_file.name}: {e}")
            continue
    
    return quiz_sets


@app.get("/api/quiz-sets/{filename}/questions", response_model=List[QuestionResponse])
async def get_questions(filename: str):
    """Get all questions from a specific quiz set"""
    json_path = DATA_DIR / filename
    
    if not json_path.exists():
        return JSONResponse(
            status_code=404,
            content={"error": f"Quiz set '{filename}' not found"}
        )
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            questions_data = data.get('questions', [])
            
            result = []
            for i, q_data in enumerate(questions_data):
                options = []
                if q_data.get('category') == 'multiple_choice' and 'choices' in q_data:
                    choices = q_data['choices']
                    for letter in ['W', 'X', 'Y', 'Z']:
                        if letter in choices:
                            options.append(choices[letter])
                
                result.append(QuestionResponse(
                    id=i,
                    question=q_data.get('question', ''),
                    options=options,
                    correct_answer=q_data.get('answer', ''),
                    category=q_data.get('category'),
                    phase=q_data.get('phase'),
                    subject=q_data.get('subject')
                ))
            
            return result
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error loading JSON: {str(e)}"}
        )


@app.get("/api/quiz-sets/{filename}/questions/{question_id}", response_model=QuestionResponse)
async def get_question(filename: str, question_id: int):
    """Get a specific question by ID"""
    json_path = DATA_DIR / filename
    
    if not json_path.exists():
        return JSONResponse(
            status_code=404,
            content={"error": f"Quiz set '{filename}' not found"}
        )
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            questions_data = data.get('questions', [])
            
            if question_id < 0 or question_id >= len(questions_data):
                return JSONResponse(
                    status_code=404,
                    content={"error": f"Question {question_id} not found"}
                )
            
            q_data = questions_data[question_id]
            options = []
            if q_data.get('category') == 'multiple_choice' and 'choices' in q_data:
                choices = q_data['choices']
                for letter in ['W', 'X', 'Y', 'Z']:
                    if letter in choices:
                        options.append(choices[letter])
            
            return QuestionResponse(
                id=question_id,
                question=q_data.get('question', ''),
                options=options,
                correct_answer=q_data.get('answer', ''),
                category=q_data.get('category'),
                phase=q_data.get('phase'),
                subject=q_data.get('subject')
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error loading JSON: {str(e)}"}
        )
