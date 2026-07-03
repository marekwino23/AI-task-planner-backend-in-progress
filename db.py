import mysql.connector
import os
from itsdangerous import URLSafeTimedSerializer
from fastapi import BackgroundTasks, Depends, HTTPException
from fastapi_mail import FastMail, MessageSchema
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from config import conf
from dotenv import load_dotenv
load_dotenv()

key = os.getenv("SECRET_KEY")
serializer = URLSafeTimedSerializer(key)  # unikalny klucz

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# bcrypt do hashowania haseł
pwd_context = CryptContext(
    schemes=["argon2"],  # dokładnie "argon2"
    deprecated="auto"
)

db_config = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}

def get_connection():
    return mysql.connector.connect(**db_config)
