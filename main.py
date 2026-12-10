from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from requests import Session
from sqlalchemy import select

from database import get_db
from modals import Application, User
from schemas import ApplicationCreate, ApplicationOut, ApplicationUpdate, Token, UserCreate, UserOut
from security import create_access_token, hash_password, verify_password

app = FastAPI()

CURRENT_USER_ID = 1



@app.post("/auth/signup", response_model=UserOut, status_code=201)
def signup(data: UserCreate, db: Session = Depends(get_db)):
    email = data.email.lower()

    existing = db.scalar(select(User).where(User.email == email))
    if existing is not None:
        raise HTTPException(status_code=409, datail="Email already registered")

    user = User(
        name=data.name,
        email=email,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user



@app.post("/auth/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    email = form.username.lower()
    user = db.scalar(select(User).where(User.email == email))

    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.id))


@app.get("/")
def home():
    return {"message": "Job Tracker API is running"}


def get_own_application(application_id: int, db: Session) -> Application:
    application = db.get(Application, application_id)
    if application is None or application.user_id != CURRENT_USER_ID:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


@app.get("/applications", response_model=list[ApplicationOut])
def list_applications(db: Session = Depends(get_db)):
    query = (
        select(Application).where(Application.user_id == CURRENT_USER_ID).order_by(Application.id)
    )   
    return db.scalars(query).all()


@app.get("/applications/{application_id}",response_model=ApplicationOut)
def get_application(application_id: int, db:Session =  Depends(get_db)):
    return get_own_application(application_id, db)


@app.post("/applications", response_model=ApplicationOut, status_code=201)
def create_application(data: ApplicationCreate, db: Session = Depends(get_db)):
    application = Application(**data.model_dump(exclude_none=True), user_id=CURRENT_USER_ID)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@app.patch("/applications/{application_id}", response_model=ApplicationOut)
def update_application(application_id: int, data: ApplicationUpdate, db: Session = Depends(get_db)):
    application = get_own_application(application_id, db)
    changes = data.model_dump(exclude_unset=True) 

    for field, value in changes.items():
        setattr(application, field, value)

    db.commit()
    db.refresh(application)
    return application


@app.delete("/applications/{application_id}", status_code=204)
def delete_application(application_id: int, db: Session = Depends(get_db)):
    application = get_own_application(application_id, db)
    db.delete(application)
    db.commit()
