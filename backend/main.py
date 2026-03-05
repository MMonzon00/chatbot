"""
Dummy Chatbot Backend — Rule-based FAQ chatbot.
Extend the RULES list to add new patterns/responses.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import re
import random
from datetime import datetime

app = FastAPI(title="Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    message: str


class Response(BaseModel):
    reply: str
    timestamp: str


# --- Rule definitions ---
# Each rule: (compiled_regex_pattern, list_of_possible_responses)
# First match wins. Put more specific patterns before general ones.

RULES: list[tuple[re.Pattern, list[str]]] = [
    (
        re.compile(r"\b(hola|hi|hello|hey|buenas|buenos d[ií]as|buenas tardes|buenas noches)\b", re.IGNORECASE),
        [
            "Hola! En qué puedo ayudarte?",
            "Buenas! Cómo te puedo asistir?",
            "Hola, bienvenido. Decime en qué te puedo ayudar.",
        ],
    ),
    (
        re.compile(r"\b(horario|hora|abierto|abre|cierra|hor[aá]rio)\b", re.IGNORECASE),
        [
            "Nuestro horario de atención es de lunes a viernes, de 08:00 a 17:00.",
            "Estamos disponibles de lunes a viernes, 8am a 5pm.",
        ],
    ),
    (
        re.compile(r"\b(contacto|contactar|tel[eé]fono|email|correo|mail)\b", re.IGNORECASE),
        [
            "Podés contactarnos en contacto@ejemplo.com o al +595 21 000 0000.",
            "Nuestro email es contacto@ejemplo.com. También podés llamar al +595 21 000 0000.",
        ],
    ),
    (
        re.compile(r"\b(precio|costo|cuánto|cuanto|tarifa|cobr)\b", re.IGNORECASE),
        [
            "Para consultas sobre precios, por favor contactá a nuestro equipo de ventas.",
            "Los precios varían según el servicio. Escribinos a ventas@ejemplo.com para una cotización.",
        ],
    ),
    (
        re.compile(r"\b(servicio|ofrecen|hacen|trabaj)\b", re.IGNORECASE),
        [
            "Ofrecemos servicios de consultoría, desarrollo y soporte técnico. Querés más detalles sobre alguno?",
            "Nuestros servicios incluyen consultoría, desarrollo a medida y soporte. Preguntame sobre cualquiera de ellos.",
        ],
    ),
    (
        re.compile(r"\b(ubica|direcci[oó]n|donde|dónde|oficina|sede)\b", re.IGNORECASE),
        [
            "Nuestra oficina queda en Asunción, Paraguay. Consultanos para la dirección exacta.",
        ],
    ),
    (
        re.compile(r"\b(gracia|thank|thx|agradec)\b", re.IGNORECASE),
        [
            "De nada! Si necesitás algo más, acá estoy.",
            "Con gusto! No dudes en preguntar cualquier otra cosa.",
        ],
    ),
    (
        re.compile(r"\b(chau|adi[oó]s|bye|nos vemos|hasta luego)\b", re.IGNORECASE),
        [
            "Hasta luego! Que tengas un buen día.",
            "Chau! No dudes en volver si necesitás algo.",
        ],
    ),
]

FALLBACK_RESPONSES = [
    "No estoy seguro de entender tu consulta. Podés reformularla?",
    "Disculpá, no tengo información sobre eso. Querés que te conecte con un agente?",
    "No tengo una respuesta para eso ahora. Probá preguntar sobre nuestros servicios, horarios o contacto.",
]


def get_reply(user_message: str) -> str:
    for pattern, responses in RULES:
        if pattern.search(user_message):
            return random.choice(responses)
    return random.choice(FALLBACK_RESPONSES)


@app.post("/chat", response_model=Response)
async def chat(msg: Message):
    reply = get_reply(msg.message)
    return Response(reply=reply, timestamp=datetime.now().isoformat())


@app.get("/health")
async def health():
    return {"status": "ok"}
