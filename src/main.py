from contextlib import asynccontextmanager
from datetime import date

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI

from src import database, models
from src.routers import cards


# --- Background Job Logic ---
# פונקציה שתרוץ ברקע ותדפיס כרטיסים שפג תוקפם
def check_expired_cards():
    db = database.SessionLocal()
    try:
        today = date.today()
        # שליפת כל הכרטיסים שתאריך התוקף שלהם קטן מהיום
        expired_cards = (
            db.query(models.Card).filter(models.Card.expiry_date < today).all()
        )

        if expired_cards:
            print(f"--- DAILY JOB REPORT: Found {len(expired_cards)} expired cards ---")
            for card in expired_cards:
                print(
                    f"Card {card.card_uuid} belonging to {card.first_name} expired on {card.expiry_date}"
                )
        else:
            print("--- DAILY JOB REPORT: No expired cards found today ---")
    finally:
        db.close()


# --- Lifespan Manager (Startup/Shutdown) ---
# מחליף את ה-Startup.cs הישן. כל מה שקורה לפני ה-yield הוא ה-Setup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. יצירת טבלאות ב-DB (בפרודקשן נשתמש ב-Migrations/Alembic)
    models.Base.metadata.create_all(bind=database.engine)

    # 2. הפעלת התזמון (Scheduler)
    scheduler = BackgroundScheduler()
    # הוספת ג'וב שרץ כל 24 שעות (אפשר לשנות לשניות לצורך בדיקה)
    scheduler.add_job(check_expired_cards, "interval", hours=24)
    scheduler.start()
    print("Scheduler started...")

    yield  # כאן האפליקציה רצה ומקבלת בקשות

    # 3. ניקוי משאבים בירידה
    scheduler.shutdown()
    print("Scheduler shut down...")


# --- App Definition ---
app = FastAPI(
    title="Library Card System",
    description="A simple system to manage library cards",
    version="1.0.0",
    lifespan=lifespan,  # חיבור ה-Lifespan שהגדרנו למעלה
)

# חיבור הראוטרים (כמו MapControllers ב-.NET)
app.include_router(cards.router)


@app.get("/")
def root():
    return {"message": "Welcome to the Library System API!", "docs_url": "/docs"}


if __name__ == "__main__":
    import uvicorn

    # הרצת השרת ישירות מתוך הקוד
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)
