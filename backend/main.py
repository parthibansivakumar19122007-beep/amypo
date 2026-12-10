
from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import engine


# =========================================================
# HOSTEL MANAGEMENT SYSTEM - BACKEND
# =========================================================

app = FastAPI(
    title="Hostel Management System API",
    description="Backend API for hostel feedback, attendance, events, weekly food menu and tickets.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# DATABASE INITIALIZATION
# Creates missing tables without deleting existing data.
# =========================================================

CREATE_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS feedback (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_name VARCHAR(100) NOT NULL,
        category VARCHAR(100) NOT NULL,
        description TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS attendance (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_name VARCHAR(100) NOT NULL,
        attendance_date DATE NOT NULL,
        status VARCHAR(30) NOT NULL DEFAULT 'Present',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS events (
        id INT AUTO_INCREMENT PRIMARY KEY,
        event_name VARCHAR(150) NOT NULL,
        event_date DATE NOT NULL,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS food_menu (
        id INT AUTO_INCREMENT PRIMARY KEY,
        menu_date DATE NOT NULL,
        meal_type VARCHAR(50) NOT NULL,
        items TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ON UPDATE CURRENT_TIMESTAMP,
        UNIQUE KEY uq_food_menu_date_meal (menu_date, meal_type)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS tickets (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_name VARCHAR(100) NOT NULL,
        category VARCHAR(100) NOT NULL,
        description TEXT NOT NULL,
        status VARCHAR(30) NOT NULL DEFAULT 'Open',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
]


@app.on_event("startup")
def initialize_database():
    try:
        with engine.begin() as connection:
            for statement in CREATE_TABLES:
                connection.execute(text(statement))
        print("Hostel Management System database initialized.")
    except SQLAlchemyError as exc:
        print("Database initialization failed:", str(exc))


# =========================================================
# PYDANTIC REQUEST MODELS
# =========================================================

class FeedbackCreate(BaseModel):
    student_name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)


class AttendanceCreate(BaseModel):
    student_name: str = Field(min_length=1, max_length=100)
    attendance_date: date
    status: str = Field(default="Present", max_length=30)


class EventCreate(BaseModel):
    event_name: str = Field(min_length=1, max_length=150)
    event_date: date
    description: str = ""


class MenuCreate(BaseModel):
    menu_date: date
    meal_type: str = Field(min_length=1, max_length=50)
    items: str = Field(min_length=1)


class TicketCreate(BaseModel):
    student_name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def fetch_all(sql: str, params: dict = None):
    with engine.connect() as connection:
        result = connection.execute(text(sql), params or {})
        return [dict(row) for row in result.mappings().all()]


def fetch_one(sql: str, params: dict = None):
    with engine.connect() as connection:
        result = connection.execute(text(sql), params or {})
        row = result.mappings().first()
        return dict(row) if row else None


def execute_insert(sql: str, params: dict):
    with engine.begin() as connection:
        result = connection.execute(text(sql), params)
        return result.lastrowid


# =========================================================
# HOME AND HEALTH CHECK
# =========================================================

@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Hostel Management System API is running",
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {
            "status": "success",
            "message": "Backend and database are connected",
        }
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        )


# =========================================================
# FEEDBACK
# =========================================================

@app.post("/api/feedback", status_code=201)
def create_feedback(feedback: FeedbackCreate):
    try:
        new_id = execute_insert(
            """
            INSERT INTO feedback (student_name, category, description)
            VALUES (:student_name, :category, :description)
            """,
            feedback.model_dump(),
        )
        return {
            "status": "success",
            "message": "Feedback submitted successfully",
            "id": new_id,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/feedback")
def get_feedback():
    try:
        records = fetch_all(
            "SELECT * FROM feedback ORDER BY id DESC"
        )
        return {
            "status": "success",
            "count": len(records),
            "feedback": records,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# =========================================================
# ATTENDANCE
# =========================================================

@app.post("/api/attendance", status_code=201)
def mark_attendance(attendance: AttendanceCreate):
    try:
        new_id = execute_insert(
            """
            INSERT INTO attendance
                (student_name, attendance_date, status)
            VALUES
                (:student_name, :attendance_date, :status)
            """,
            attendance.model_dump(),
        )
        return {
            "status": "success",
            "message": "Attendance saved successfully",
            "id": new_id,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/attendance")
def get_attendance(
    attendance_date: Optional[date] = Query(default=None),
):
    try:
        if attendance_date:
            records = fetch_all(
                """
                SELECT * FROM attendance
                WHERE attendance_date = :attendance_date
                ORDER BY id DESC
                """,
                {"attendance_date": attendance_date},
            )
        else:
            records = fetch_all(
                "SELECT * FROM attendance ORDER BY attendance_date DESC, id DESC"
            )

        return {
            "status": "success",
            "count": len(records),
            "attendance": records,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# =========================================================
# EVENTS
# =========================================================

@app.post("/api/events", status_code=201)
def create_event(event: EventCreate):
    try:
        new_id = execute_insert(
            """
            INSERT INTO events (event_name, event_date, description)
            VALUES (:event_name, :event_date, :description)
            """,
            event.model_dump(),
        )
        return {
            "status": "success",
            "message": "Event created successfully",
            "id": new_id,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/events")
def get_events():
    try:
        records = fetch_all(
            "SELECT * FROM events ORDER BY event_date ASC, id DESC"
        )
        return {
            "status": "success",
            "count": len(records),
            "events": records,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# =========================================================
# WEEKLY FOOD MENU
# Meal types: Breakfast, Lunch, Snacks, Dinner
# =========================================================

VALID_MEALS = {"breakfast", "lunch", "snacks", "dinner"}


@app.get("/api/menu")
def get_menu(
    menu_date: Optional[date] = Query(default=None),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
):
    try:
        if start_date and end_date and start_date > end_date:
            raise HTTPException(
                status_code=400,
                detail="start_date must be on or before end_date",
            )

        if menu_date:
            records = fetch_all(
                """
                SELECT * FROM food_menu
                WHERE menu_date = :menu_date
                ORDER BY FIELD(meal_type, 'Breakfast', 'Lunch', 'Snacks', 'Dinner')
                """,
                {"menu_date": menu_date},
            )
        elif start_date and end_date:
            records = fetch_all(
                """
                SELECT * FROM food_menu
                WHERE menu_date BETWEEN :start_date AND :end_date
                ORDER BY menu_date ASC,
                    FIELD(meal_type, 'Breakfast', 'Lunch', 'Snacks', 'Dinner')
                """,
                {"start_date": start_date, "end_date": end_date},
            )
        elif start_date:
            records = fetch_all(
                """
                SELECT * FROM food_menu
                WHERE menu_date >= :start_date
                ORDER BY menu_date ASC, meal_type ASC
                """,
                {"start_date": start_date},
            )
        elif end_date:
            records = fetch_all(
                """
                SELECT * FROM food_menu
                WHERE menu_date <= :end_date
                ORDER BY menu_date ASC, meal_type ASC
                """,
                {"end_date": end_date},
            )
        else:
            records = fetch_all(
                "SELECT * FROM food_menu ORDER BY menu_date ASC, meal_type ASC"
            )

        return {
            "status": "success",
            "count": len(records),
            "menus": records,
        }
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/menu", status_code=201)
def save_menu(menu: MenuCreate):
    meal = menu.meal_type.strip().title()

    if meal.lower() not in VALID_MEALS:
        raise HTTPException(
            status_code=400,
            detail="meal_type must be Breakfast, Lunch, Snacks, or Dinner",
        )

    if not menu.items.strip():
        raise HTTPException(
            status_code=400,
            detail="Menu items cannot be empty",
        )

    params = {
        "menu_date": menu.menu_date,
        "meal_type": meal,
        "items": menu.items.strip(),
    }

    try:
        with engine.begin() as connection:
            existing = connection.execute(
                text(
                    """
                    SELECT id FROM food_menu
                    WHERE menu_date = :menu_date
                      AND meal_type = :meal_type
                    """
                ),
                params,
            ).mappings().first()

            if existing:
                connection.execute(
                    text(
                        """
                        UPDATE food_menu
                        SET items = :items
                        WHERE id = :id
                        """
                    ),
                    {"items": params["items"], "id": existing["id"]},
                )
                menu_id = existing["id"]
                message = "Menu updated successfully"
            else:
                result = connection.execute(
                    text(
                        """
                        INSERT INTO food_menu (menu_date, meal_type, items)
                        VALUES (:menu_date, :meal_type, :items)
                        """
                    ),
                    params,
                )
                menu_id = result.lastrowid
                message = "Menu saved successfully"

        return {
            "status": "success",
            "message": message,
            "id": menu_id,
            "menu_date": str(menu.menu_date),
            "meal_type": meal,
            "items": params["items"],
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# =========================================================
# TICKETS / HOSTEL COMPLAINTS
# =========================================================

@app.post("/api/tickets", status_code=201)
def create_ticket(ticket: TicketCreate):
    try:
        new_id = execute_insert(
            """
            INSERT INTO tickets (student_name, category, description)
            VALUES (:student_name, :category, :description)
            """,
            ticket.model_dump(),
        )
        return {
            "status": "success",
            "message": "Ticket submitted successfully",
            "id": new_id,
            "ticket_status": "Open",
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/tickets")
def get_tickets():
    try:
        records = fetch_all(
            "SELECT * FROM tickets ORDER BY id DESC"
        )
        return {
            "status": "success",
            "count": len(records),
            "tickets": records,
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
