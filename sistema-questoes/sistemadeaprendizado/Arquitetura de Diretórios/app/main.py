from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import inicializar_banco
from app.routers import questoes

inicializar_banco()

app = FastAPI(
    title="API Sistema de Questões Pro",
    description="Backend RESTful completo para gestão e simulados de questões.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(questoes.router)


@app.get("/")
def status_api():
    return {"status": "online", "versao": "2.0.0"}
