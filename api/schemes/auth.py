from pydantic import BaseModel, EmailStr

class RequestVerifyCode(BaseModel):
    email: EmailStr
    code: str

class RequestSendMail(BaseModel):
    email: EmailStr