from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
import database, utlis  # utlis -> utils bo'lishi mumkin, tekshiring
import random
from pydantic import BaseModel

app = FastAPI()

# Role nomlarini o'zgarmas qilib belgilab olamiz
ROLE_WORKER = "worker"
ROLE_EMPLOYER = "employer"

@app.on_event("startup")
def update_db_schemes():
    db = database.sessionlocal()
    try:
        # VARCHAR() o'rniga VARCHAR yozish ba'zi bazalarda xato berishi mumkin
        db.execute(text('ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(255)'))
        db.commit()
    except Exception as e:
        print(f"Baza yangilanishida xatolik: {e}")
    finally:
        db.close()

class Job_create(BaseModel):
    phone: str
    title: str
    description: str
    salary: str
    location: str

def clean_phone(phone: str):
    cleaned = "".join(filter(str.isdigit, phone))
    return f"+{cleaned}"

@app.post('/send-otp')
def send_otp(phone: str, db: Session = Depends(database.get_db)):
    phone = clean_phone(phone)
    otp = str(random.randint(1000, 9999))
    
    user = db.query(database.User).filter(database.User.phone == phone).first()
    if not user:
        user = database.User(phone=phone)
        db.add(user)
    
    user.otp_code = otp
    db.commit()
    return {"status": "Success", "otp": otp}

@app.post('/verify-otp')
def verify_otp(phone: str, code: str, db: Session = Depends(database.get_db)):
    phone = clean_phone(phone)
    user = db.query(database.User).filter(database.User.phone == phone).first()
    
    if not user or user.otp_code != code:
        raise HTTPException(status_code=400, detail="Kod yoki raqam xato")

    token = utlis.create_access_token({"sub": phone})
    user.otp_code = None
    db.commit()
    return {"access_token": token, "token_type": "bearer"}

@app.post("/set-role")
def set_role(phone: str, role: str, db: Session = Depends(database.get_db)):
    phone = clean_phone(phone)
    if role not in ["worker", "employer"]:
        raise HTTPException(status_code=400, detail="Role noto'g'ri. 'worker' yoki 'employer' bo'lishi kerak")
    
    user = db.query(database.User).filter(database.User.phone == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    
    user.role = role
    db.commit()
    return {"status": "success", "message": f"Sizga {role} roli berildi"}

@app.post("/create-job")
def create_job(job_create: Job_create, db: Session = Depends(database.get_db)):
    phone = clean_phone(job_create.phone)
    user = db.query(database.User).filter(database.User.phone == job_create.phone).first()
    print(f"Qidirilayotgan raqam: {phone}")
    if user:
        print(f"Topilgan user roli: {user.role}")
    else:
        print("User topilmadi!")
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    if user.role != ROLE_EMPLOYER:
        raise HTTPException(status_code=403, detail="Ish e'lonini faqat ish beruvchilar qo'sha oladi")
    
    new_job = database.Job(
        title=job_create.title,
        description=job_create.description,
        salary=job_create.salary,
        location=job_create.location,
        owner_id=user.id  # id=user.id emas, owner_id=user.id bo'lishi kerak
    )    
    db.add(new_job)
    db.commit()
    return {"status": "success", "message": "E'lon qo'shildi"}

@app.get("/take-jobs")
def get_jobs(db: Session = Depends(database.get_db)):
    return db.query(database.Job).all()

@app.get("/workers")
def get_workers(db: Session = Depends(database.get_db)):
    workers = db.query(database.User).filter(database.User.role == ROLE_WORKER).all()
    if not workers:
        raise HTTPException(status_code=404, detail="Hozircha ishchilar yo'q")
    return workers