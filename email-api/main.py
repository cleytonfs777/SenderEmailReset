import os
import secrets
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field

from sender_email import MSG_ERROR_TEXT, MSG_SUCCESS_TEXT, send_email_full

load_dotenv()

API_TOKEN = os.getenv("API_TOKEN", "")

app = FastAPI(title="API de Disparo de E-mails")


class SendEmailRequest(BaseModel):
    token: str = Field(..., min_length=1)
    email: EmailStr
    type: Literal["success", "error"]


class SendEmailResponse(BaseModel):
    sent: bool
    message: str


def _token_valido(fornecido: str) -> bool:
    if not API_TOKEN:
        return False
    if len(fornecido) != len(API_TOKEN):
        return False
    return secrets.compare_digest(fornecido, API_TOKEN)

@app.get("/")
def root():
    return {"message": "API de Disparo de E-mails"}

@app.post("/send-email", response_model=SendEmailResponse)
def send_email_endpoint(body: SendEmailRequest):
    if not _token_valido(body.token):
        raise HTTPException(status_code=401, detail="Token inválido.")

    enviado = send_email_full(body.email, body.type)

    if not enviado:
        return JSONResponse(
            status_code=502,
            content={"sent": False, "message": "Erro ao enviar email."},
        )

    message = MSG_SUCCESS_TEXT if body.type == "success" else MSG_ERROR_TEXT
    return SendEmailResponse(sent=True, message=message)
