from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Dict, Any
from bson import ObjectId


async def create_session(
    db: AsyncIOMotorDatabase,
    user_id: Any,
    quiz_set: str = None,
    subject_filter: str = None
) -> Dict[str, Any]:
    """Create a new quiz session"""
    session = {
        "user_id": user_id,
        "quiz_set": quiz_set,
        "subject_filter": subject_filter,
        "started_at": datetime.utcnow(),
        "ended_at": None
    }
    result = await db.quiz_sessions.insert_one(session)
    session["_id"] = result.inserted_id
    return session


async def end_session(db: AsyncIOMotorDatabase, session_id: Any) -> Dict[str, Any]:
    """End a quiz session"""
    result = await db.quiz_sessions.update_one(
        {"_id": ObjectId(session_id) if isinstance(session_id, str) else session_id},
        {"$set": {"ended_at": datetime.utcnow()}}
    )
    if result.modified_count > 0:
        session = await db.quiz_sessions.find_one({"_id": ObjectId(session_id) if isinstance(session_id, str) else session_id})
        return session
    return None


async def get_active_session(db: AsyncIOMotorDatabase, user_id: Any) -> Dict[str, Any]:
    """Get active (not ended) session for user"""
    return await db.quiz_sessions.find_one({
        "user_id": user_id,
        "ended_at": None
    })


async def save_answer(
    db: AsyncIOMotorDatabase,
    user_id: Any,
    session_id: Any,
    question_id: int,
    question_text: str,
    selected_answer: str,
    correct_answer: str,
    is_correct: bool,
    subject: str = None,
    phase: str = None,
    category: str = None,
    response_time_ms: int = None
) -> Dict[str, Any]:
    """Save an answer to the database"""
    answer = {
        "user_id": user_id,
        "session_id": session_id,
        "question_id": question_id,
        "question_text": question_text,
        "selected_answer": selected_answer,
        "correct_answer": correct_answer,
        "is_correct": is_correct,
        "subject": subject,
        "phase": phase,
        "category": category,
        "response_time_ms": response_time_ms,
        "answered_at": datetime.utcnow()
    }
    result = await db.answers.insert_one(answer)
    answer["_id"] = result.inserted_id
    return answer


async def get_session_stats(db: AsyncIOMotorDatabase, session_id: Any) -> Dict[str, Any]:
    """Get statistics for a session"""
    answers = await db.answers.find({"session_id": session_id}).to_list(length=None)
    
    if not answers:
        return {
            "total_questions": 0,
            "correct": 0,
            "incorrect": 0,
            "accuracy": 0.0
        }
    
    total = len(answers)
    correct = sum(1 for a in answers if a.get("is_correct", False))
    incorrect = total - correct
    accuracy = (correct / total * 100) if total > 0 else 0.0
    
    return {
        "total_questions": total,
        "correct": correct,
        "incorrect": incorrect,
        "accuracy": round(accuracy, 2)
    }


async def get_user_analytics(db: AsyncIOMotorDatabase, user_id: Any) -> Dict[str, Any]:
    """Get comprehensive analytics for a user"""
    sessions = await db.quiz_sessions.find({"user_id": user_id}).to_list(length=None)
    answers = await db.answers.find({"user_id": user_id}).to_list(length=None)
    
    if not answers:
        return {
            "total_sessions": len(sessions),
            "total_questions": 0,
            "overall_accuracy": 0.0,
            "by_subject": {},
            "by_phase": {},
            "by_category": {}
        }
    
    total_questions = len(answers)
    correct_answers = sum(1 for a in answers if a.get("is_correct", False))
    overall_accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0.0
    
    by_subject = {}
    by_phase = {}
    by_category = {}
    
    for answer in answers:
        subject = answer.get("subject")
        if subject:
            if subject not in by_subject:
                by_subject[subject] = {"total": 0, "correct": 0}
            by_subject[subject]["total"] += 1
            if answer.get("is_correct", False):
                by_subject[subject]["correct"] += 1
        
        phase = answer.get("phase")
        if phase:
            if phase not in by_phase:
                by_phase[phase] = {"total": 0, "correct": 0}
            by_phase[phase]["total"] += 1
            if answer.get("is_correct", False):
                by_phase[phase]["correct"] += 1
        
        category = answer.get("category")
        if category:
            if category not in by_category:
                by_category[category] = {"total": 0, "correct": 0}
            by_category[category]["total"] += 1
            if answer.get("is_correct", False):
                by_category[category]["correct"] += 1
    
    for key in by_subject:
        total = by_subject[key]["total"]
        correct = by_subject[key]["correct"]
        by_subject[key]["accuracy"] = round((correct / total * 100) if total > 0 else 0.0, 2)
    
    for key in by_phase:
        total = by_phase[key]["total"]
        correct = by_phase[key]["correct"]
        by_phase[key]["accuracy"] = round((correct / total * 100) if total > 0 else 0.0, 2)
    
    for key in by_category:
        total = by_category[key]["total"]
        correct = by_category[key]["correct"]
        by_category[key]["accuracy"] = round((correct / total * 100) if total > 0 else 0.0, 2)
    
    return {
        "total_sessions": len(sessions),
        "total_questions": total_questions,
        "overall_accuracy": round(overall_accuracy, 2),
        "by_subject": by_subject,
        "by_phase": by_phase,
        "by_category": by_category
    }
