import os
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import db
from fastapi import BackgroundTasks
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import JSONResponse
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PlannerTask(BaseModel):
    id: int
    name: str
    priority:str
    estimated_hours:int

class PlannedTask(BaseModel):
    title: str
    duration_hours: float

class DayPlan(BaseModel):
    day: int
    tasks: list[PlannedTask]

class WeeklyPlan(BaseModel):
    days: list[DayPlan]   
    
class PlannerTasksRequest(BaseModel):
    tasks: list[PlannerTask]
    goal: str
    hours_per_day: int

# 🔑 Sekretny klucz do podpisywania tokenów JWT


@app.get("/")
def home():
    return "<h1>Form API</h1><p>Użyj /users aby zobaczyć użytkowników</p>"


@app.post("/generate-plan", response_model=WeeklyPlan)
async def create_plan_for_user(tasks: PlannerTasksRequest):

    tasks_text = "\n".join(
    f"""
Nazwa: {task.name}
Priorytet: {task.priority}
Szacowany czas: {task.estimated_hours} godzin
"""
    for task in tasks.tasks
)

    prompt = f"""
Jesteś doświadczonym ekspertem od planowania czasu i produktywności.

Twoim zadaniem jest stworzenie realistycznego planu pracy na 7 dni.

CEL UŻYTKOWNIKA

{tasks.goal}

DOSTĘPNY CZAS

Użytkownik może poświęcić maksymalnie {tasks.hours_per_day} godzin dziennie.

LISTA ZADAŃ

{tasks_text}

ZASADY PLANOWANIA

1. Zaplanuj dokładnie 7 dni.

2. Maksymalny czas pracy jednego dnia to {tasks.hours_per_day} godzin.

3. Zadania High wykonuj przed Medium, a Medium przed Low.

4. Staraj się ukończyć jedno zadanie zanim rozpoczniesz kolejne.

5. Dziel zadanie wyłącznie wtedy, gdy nie mieści się ono w pozostałym czasie dnia.

6. Wypełniaj dni możliwie do limitu godzin.

7. Nie twórz nowych zadań.

8. Zachowaj oryginalne nazwy zadań.

9. Zwróć wyłącznie strukturę zgodną z WeeklyPlan.
"""

    response = client.responses.parse(
        model="gpt-5-mini",
        input=prompt,
        text_format=WeeklyPlan,
    )

    return response.output_parsed

