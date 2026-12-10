from datetime import date, datetime


from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator 

from typing import Literal



Status = Literal["applied", "interview", "offer", "rejected"]


 #what the API sends out
class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role: str
    status: str
    applied_on: date
    salary: int | None
    notes: str | None
    user_id: int


  # What the user sends IN to create an application
class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)
    status: Status = "applied"
    applied_on: date | None = None
    salary: int | None = Field(default=None, ge=0)
    notes: str | None = None

    @field_validator("company", "role")
    @classmethod
    def no_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("cannot be only spaces")
        return value

    @field_validator("applied_on")
    @classmethod
    def not_in_future(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("cannot be in the future")
        return value


# What the user sends IN to update an application (every field optional)
class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=100)
    role: str | None = Field(default=None, min_length=1, max_length=100)
    status: Status | None = None
    applied_on: date | None = None
    salary: int | None = Field(default=None, ge=0)
    notes: str | None = None


#What the user sendsb IN to sign up
class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


#What the API sends OUT about a user ( never the password)
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    created_at: datetime 


#the token schema
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"