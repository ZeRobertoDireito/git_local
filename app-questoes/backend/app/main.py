from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.init_db import criar_tabelas
from app.routers import questoes_router, simulado_router

# Garante que a estrutura do banco esteja verificada na inicialização
criar_tabelas()

app = FastAPI(
    title="API Sistema de Questões (Arquitetura Modular)",
    description="Backend RESTful estruturado em camadas (Routers, Services, Repositories, Schemas).",
    version="3.0.0"
)

# Libera o acesso para os Frontends Web (React) e Mobile (React Native / Expo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registra os grupos de rotas
app.include_router(questoes_router)
app.include_router(simulado_router)

@app.get("/", tags=["Status"])
def status_api():
    return {
        "status": "online",
        "arquitetura": "Modular em Camadas",
        "documentacao": "/docs"
    }
