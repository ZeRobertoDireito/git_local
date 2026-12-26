from docx import Document
from docx.shared import Pt, RGBColor

doc = Document()

# Configuração básica da fonte
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def adicionar_codigo(doc, texto_codigo):
    p = doc.add_paragraph()
    run = p.add_run(texto_codigo)
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(30, 30, 30)


# Capa / Título Principal
doc.add_heading(
    "Apostila: Construção de Backend Profissional com Arquitetura em Camadas (MVC / Repository-Service)",
    0,
)
doc.add_paragraph(
    "Projeto Prático: API Sistema de Questões Pro (FastAPI + SQLite + Pydantic)"
)
doc.add_paragraph(
    "Objetivo Didático: Ensinar alunos a sair de um código monolítico (main.py gigante) e construir uma API RESTful organizada, modular, legível e pronta para trabalho em equipe."
)

# Capítulo 1
doc.add_heading("Capítulo 1: Por que não deixar tudo no main.py?", level=1)
doc.add_paragraph(
    "Quando começamos a programar, é comum colocar tudo em um único arquivo: conexão com o banco, criação de tabelas, validações, regras de negócio, comandos SQL e rotas da API. Isso é chamado de código monolítico."
)
doc.add_paragraph(
    "Embora funcione para testes rápidos, em projetos reais esse formato gera problemas graves:"
)
doc.add_paragraph(
    "Dificuldade de manutenção: Um erro em um comando SQL pode obrigar o desenvolvedor a procurar em um arquivo com centenas ou milhares de linhas.",
    style="List Bullet",
)
doc.add_paragraph(
    "Conflitos em equipe: Se dois programadores editarem o mesmo arquivo ao mesmo tempo, o controle de versão (Git) terá conflitos constantes.",
    style="List Bullet",
)
doc.add_paragraph(
    "Baixa reusabilidade: Misturar regras do banco com regras da web (HTTP) impede que você reutilize a lógica do sistema em outro lugar.",
    style="List Bullet",
)

doc.add_heading(
    "A Solução: Princípio da Responsabilidade Única (SRP)", level=2
)
doc.add_paragraph(
    "Em empresas profissionais, aplicamos a Arquitetura em Camadas (Layered Architecture), muito próxima ao padrão MVC (Model-View-Controller), adaptado para APIs modernas como Router -> Service -> Repository. A regra de ouro é simples: cada arquivo deve ter apenas um motivo para existir e uma única responsabilidade."
)

# Capítulo 2
doc.add_heading(
    "Capítulo 2: O Mapa da Arquitetura (Como as camadas conversam)", level=1
)
doc.add_paragraph("Analogia do restaurante profissional:")
camadas = [
    "1. Cliente (Frontend / Navegador / App Mobile): Faz um pedido pelo cardápio.",
    "2. Garçom (routers/ — Controller): Anota o pedido, verifica o formato básico e leva para a cozinha. Ele não cozinha.",
    "3. Ficha de Pedido (schemas.py — DTO / Validação): Garante que o pedido veio preenchido corretamente.",
    "4. Chef de Cozinha (service.py — Regra de Negócio): Aplica as regras e calcula o resultado (ex: confere o gabarito).",
    "5. Despensa / Estoquista (repository.py — Model / Acesso a Dados): Único que acessa o SQLite para executar o CRUD.",
    "6. Cofre / Estrutura Física (database.py): Liga e configura a conexão com o banco de dados.",
]
for item in camadas:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("Fluxo de uma Requisição na Prática", level=2)
adicionar_codigo(
    doc,
    """[ Cliente HTTP ]
       │  (Envia JSON / Pedido)
       ▼
[ routers/questoes.py ]  ──► Valida formato com ──► [ schemas.py ]
       │
       ▼
[ service.py ]  (Aplica regras de negócio e trata erros HTTP)
       │
       ▼
[ repository.py ]  (Executa SQL: SELECT, INSERT, UPDATE, DELETE)
       │
       ▼
[ database.py ]  ──► [ banco_questoes.db (SQLite) ]""",
)

doc.add_heading("Estrutura de Pastas do Projeto", level=2)
adicionar_codigo(
    doc,
    """seu_projeto/
├── app/
│   ├── __init__.py          # Torna a pasta "app" um pacote Python
│   ├── database.py          # Conexão e criação das tabelas
│   ├── schemas.py           # Contratos de entrada e saída (Pydantic)
│   ├── repository.py        # Operações CRUD (SQL puro)
│   ├── service.py           # Regras de negócio
│   ├── routers/
│   │   ├── __init__.py      # Torna a pasta "routers" um pacote Python
│   │   └── questoes.py      # Endereços web (endpoints FastAPI)
│   └── main.py              # Ponto de entrada enxuto
└── banco_questoes.db        # Criado automaticamente ao rodar o servidor""",
)

# Capítulo 3
doc.add_heading(
    "Capítulo 3: Passo a Passo da Construção (Mão na Massa)", level=1
)
passos = [
    (
        "Passo 1: Preparar o Ambiente",
        "Crie a pasta do projeto, ative o ambiente virtual (venv) e instale as dependências com: pip install fastapi uvicorn pydantic",
    ),
    (
        "Passo 2: Construir a Base — database.py",
        "Centraliza a função conectar() (com PRAGMA foreign_keys = ON;) e inicializar_banco(), criando as tabelas Questoes, Alternativas e Historico_Resolucao com ON DELETE CASCADE.",
    ),
    (
        "Passo 3: Definir os Contratos — schemas.py",
        "Usa o Pydantic (BaseModel) para criar moldes de validação dos dados de entrada e saída da API.",
    ),
    (
        "Passo 4: Isolar o CRUD — repository.py",
        "Contém apenas as operações SQL (Create, Read, Update, Delete), sem depender do FastAPI ou de HTTP.",
    ),
    (
        "Passo 5: Aplicar a Inteligência — service.py",
        "Recebe os dados da rota, aplica regras de negócio, trata erros (404, 400) e chama o repository.py.",
    ),
    (
        "Passo 6: Expor os Endpoints — routers/questoes.py",
        "Agrupa as rotas HTTP com APIRouter(prefix='/questoes', tags=['Questões']): GET, POST, PUT, DELETE e POST /responder.",
    ),
    (
        "Passo 7: Montar o Ponto de Entrada — main.py",
        "Inicializa o banco, cria o app FastAPI, configura o CORS e inclui o roteador questoes.router.",
    ),
]
for titulo, desc in passos:
    doc.add_heading(titulo, level=2)
    doc.add_paragraph(desc)

# Capítulo 4
doc.add_heading("Capítulo 4: Executando e Testando a API", level=1)
doc.add_paragraph(
    "No terminal, a partir da pasta raiz do projeto (fora da pasta app/), execute:"
)
adicionar_codigo(doc, "uvicorn app.main:app --reload")
doc.add_paragraph(
    "Depois, acesse http://127.0.0.1:8000/docs no navegador para testar todos os endpoints na interface interativa (Swagger UI)."
)

# Capítulo 5
doc.add_heading(
    "Capítulo 5: Todos os Arquivos do Projeto (Separados)", level=1
)

doc.add_heading("Arquivo 1: app/__init__.py", level=2)
adicionar_codigo(
    doc, "# Arquivo vazio: indica ao Python que a pasta 'app' é um pacote."
)

doc.add_heading("Arquivo 2: app/routers/__init__.py", level=2)
adicionar_codigo(
    doc,
    "# Arquivo vazio: indica ao Python que a pasta 'routers' é um pacote.",
)

doc.add_heading("Arquivo 3: app/database.py", level=2)
adicionar_codigo(
    doc,
    '''import sqlite3

ARQUIVO_DB = "banco_questoes.db"

def conectar():
    conn = sqlite3.connect(ARQUIVO_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def inicializar_banco():
    conn = conectar()
    cursor = conn.cursor()
    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS Questoes (
        id_questao INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_externo TEXT UNIQUE NOT NULL,
        origem_tipo TEXT NOT NULL,
        banca TEXT NOT NULL,
        orgao_ou_exame TEXT,
        ano INTEGER NOT NULL,
        disciplina TEXT NOT NULL,
        assunto_principal TEXT NOT NULL,
        enunciado TEXT NOT NULL,
        comando_questao TEXT NOT NULL,
        status_validade TEXT DEFAULT 'Valida'
    );

    CREATE TABLE IF NOT EXISTS Alternativas (
        id_alternativa INTEGER PRIMARY KEY AUTOINCREMENT,
        id_questao INTEGER NOT NULL,
        letra_ou_ordem TEXT NOT NULL,
        texto_afirmativa TEXT NOT NULL,
        is_gabarito_oficial INTEGER NOT NULL DEFAULT 0,
        justificativa TEXT,
        base_legal TEXT,
        FOREIGN KEY (id_questao) REFERENCES Questoes(id_questao) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Historico_Resolucao (
        id_resolucao INTEGER PRIMARY KEY AUTOINCREMENT,
        id_questao INTEGER NOT NULL,
        data_resolucao TEXT NOT NULL,
        alternativa_marcada TEXT,
        acertou INTEGER NOT NULL,
        FOREIGN KEY (id_questao) REFERENCES Questoes(id_questao) ON DELETE CASCADE
    );
    """)

    cursor.execute("SELECT COUNT(*) FROM Questoes;")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "OAB-40-01", "OAB", "FGV", "XL Exame de Ordem", 2024,
            "Direito Processual Civil", "Recursos",
            "O juiz indeferiu o pedido de tutela provisória de urgência formulado pelo autor. Qual o recurso cabível?",
            "Correta", "Valida"
        ))
        id_q = cursor.lastrowid
        alts = [
            (id_q, "A", "Agravo de instrumento, no prazo de 15 dias úteis.", 1, "Correta. Cabe agravo contra decisão sobre tutela provisória.", "Art. 1.015, I, CPC"),
            (id_q, "B", "Apelação, no prazo de 15 dias úteis.", 0, "Incorreta. Apelação é contra sentença.", "Art. 1.009 CPC"),
            (id_q, "C", "Agravo interno, no prazo de 15 dias úteis.", 0, "Incorreta. Cabe contra decisão de relator.", "Art. 1.021 CPC"),
            (id_q, "D", "Embargos de declaração para reforma do mérito.", 0, "Incorreta. Embargos servem para sanar vícios formais.", "Art. 1.022 CPC"),
        ]
        cursor.executemany("""
            INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
            VALUES (?, ?, ?, ?, ?, ?)
        """, alts)

    conn.commit()
    conn.close()''',
)

doc.add_heading("Arquivo 4: app/schemas.py", level=2)
adicionar_codigo(
    doc,
    """from typing import List, Optional
from pydantic import BaseModel, Field

class AlternativaInput(BaseModel):
    letra_ou_ordem: str
    texto_afirmativa: str
    is_gabarito_oficial: int = Field(..., ge=0, le=1)
    justificativa: Optional[str] = None
    base_legal: Optional[str] = None

class QuestaoCreate(BaseModel):
    codigo_externo: str
    origem_tipo: str
    banca: str
    orgao_ou_exame: Optional[str] = None
    ano: int
    disciplina: str
    assunto_principal: str
    enunciado: str
    comando_questao: str = "Correta"
    alternativas: List[AlternativaInput]

class QuestaoUpdate(BaseModel):
    codigo_externo: Optional[str] = None
    origem_tipo: Optional[str] = None
    banca: Optional[str] = None
    orgao_ou_exame: Optional[str] = None
    ano: Optional[int] = None
    disciplina: Optional[str] = None
    assunto_principal: Optional[str] = None
    enunciado: Optional[str] = None
    comando_questao: Optional[str] = None
    status_validade: Optional[str] = None
    alternativas: Optional[List[AlternativaInput]] = None

class RespostaInput(BaseModel):
    alternativa_marcada: str""",
)

doc.add_heading("Arquivo 5: app/repository.py", level=2)
adicionar_codigo(
    doc,
    '''from datetime import date
from typing import Optional
from app.database import conectar
from app.schemas import QuestaoCreate, QuestaoUpdate

def listar_questoes(
    disciplina: Optional[str] = None,
    banca: Optional[str] = None,
    origem_tipo: Optional[str] = None,
    incluir_inativas: bool = False
):
    conn = conectar()
    query = "SELECT * FROM Questoes WHERE 1=1"
    params = []

    if not incluir_inativas:
        query += " AND status_validade = 'Valida'"
    if disciplina:
        query += " AND disciplina LIKE ?"
        params.append(f"%{disciplina}%")
    if banca:
        query += " AND banca LIKE ?"
        params.append(f"%{banca}%")
    if origem_tipo:
        query += " AND origem_tipo = ?"
        params.append(origem_tipo)

    query += " ORDER BY id_questao DESC"
    questoes = [dict(row) for row in conn.execute(query, params).fetchall()]

    for q in questoes:
        alts = conn.execute(
            "SELECT id_alternativa, letra_ou_ordem, texto_afirmativa FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
            (q["id_questao"],)
        ).fetchall()
        q["alternativas"] = [dict(a) for a in alts]

    conn.close()
    return questoes

def buscar_questao_por_id(id_questao: int):
    conn = conectar()
    questao = conn.execute("SELECT * FROM Questoes WHERE id_questao = ?", (id_questao,)).fetchone()
    if not questao:
        conn.close()
        return None

    q_dict = dict(questao)
    alts = conn.execute(
        "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
        (id_questao,)
    ).fetchall()
    q_dict["alternativas"] = [dict(a) for a in alts]
    conn.close()
    return q_dict

def criar_questao(dados: QuestaoCreate):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Valida')
        """, (
            dados.codigo_externo.strip(), dados.origem_tipo, dados.banca.strip(),
            dados.orgao_ou_exame, dados.ano, dados.disciplina.strip(),
            dados.assunto_principal.strip(), dados.enunciado.strip(), dados.comando_questao
        ))
        id_q = cursor.lastrowid

        for alt in dados.alternativas:
            cursor.execute("""
                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (id_q, alt.letra_ou_ordem.upper(), alt.texto_afirmativa, alt.is_gabarito_oficial, alt.justificativa, alt.base_legal))

        conn.commit()
        return id_q
    finally:
        conn.close()

def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    conn = conectar()
    cursor = conn.cursor()
    existente = cursor.execute("SELECT id_questao FROM Questoes WHERE id_questao = ?", (id_questao,)).fetchone()
    if not existente:
        conn.close()
        return False

    dados_dict = dados.model_dump(exclude={"alternativas"}, exclude_none=True)
    if dados_dict:
        set_clause = ", ".join([f"{col} = ?" for col in dados_dict.keys()])
        valores = list(dados_dict.values()) + [id_questao]
        cursor.execute(f"UPDATE Questoes SET {set_clause} WHERE id_questao = ?", valores)

    if dados.alternativas is not None:
        cursor.execute("DELETE FROM Alternativas WHERE id_questao = ?", (id_questao,))
        for alt in dados.alternativas:
            cursor.execute("""
                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (id_questao, alt.letra_ou_ordem.upper(), alt.texto_afirmativa, alt.is_gabarito_oficial, alt.justificativa, alt.base_legal))

    conn.commit()
    conn.close()
    return True

def excluir_questao(id_questao: int):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Questoes WHERE id_questao = ?", (id_questao,))
    removido = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return removido

def buscar_alternativas(id_questao: int):
    conn = conectar()
    alts = conn.execute("SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem", (id_questao,)).fetchall()
    conn.close()
    return [dict(a) for a in alts]

def registrar_resolucao(id_questao: int, letra: str, acertou: int):
    conn = conectar()
    conn.execute(
        "INSERT INTO Historico_Resolucao (id_questao, data_resolucao, alternativa_marcada, acertou) VALUES (?, ?, ?, ?)",
        (id_questao, str(date.today()), letra, acertou)
    )
    conn.commit()
    conn.close()''',
)

doc.add_heading("Arquivo 6: app/service.py", level=2)
adicionar_codigo(
    doc,
    """import sqlite3
from typing import Optional
from fastapi import HTTPException
from app import repository
from app.schemas import QuestaoCreate, QuestaoUpdate, RespostaInput

def listar_questoes(disciplina: Optional[str], banca: Optional[str], origem_tipo: Optional[str], incluir_inativas: bool):
    questoes = repository.listar_questoes(disciplina, banca, origem_tipo, incluir_inativas)
    return {"total": len(questoes), "questoes": questoes}

def obter_questao(id_questao: int):
    questao = repository.buscar_questao_por_id(id_questao)
    if not questao:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    return questao

def criar_questao(dados: QuestaoCreate):
    try:
        id_q = repository.criar_questao(dados)
        return {"mensagem": "Questão criada com sucesso!", "id_questao": id_q}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail=f"Já existe uma questão com o código '{dados.codigo_externo}'.")

def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    sucesso = repository.atualizar_questao(id_questao, dados)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    return {"mensagem": "Questão atualizada com sucesso!"}

def excluir_questao(id_questao: int):
    sucesso = repository.excluir_questao(id_questao)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    return {"mensagem": "Questão excluída com sucesso."}

def responder_questao(id_questao: int, resposta: RespostaInput):
    alts = repository.buscar_alternativas(id_questao)
    if not alts:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")

    letra = resposta.alternativa_marcada.strip().upper()
    escolhida = next((a for a in alts if a["letra_ou_ordem"] == letra), None)
    if not escolhida:
        raise HTTPException(status_code=400, detail="Alternativa inválida.")

    gabarito = next((a for a in alts if a["is_gabarito_oficial"] == 1), None)
    acertou = int(escolhida["is_gabarito_oficial"])

    repository.registrar_resolucao(id_questao, letra, acertou)

    return {
        "acertou": bool(acertou),
        "alternativa_marcada": letra,
        "gabarito_oficial": gabarito["letra_ou_ordem"] if gabarito else None,
        "detalhes_alternativas": [
            {
                "letra": a["letra_ou_ordem"],
                "correta": bool(a["is_gabarito_oficial"]),
                "justificativa": a["justificativa"],
                "base_legal": a["base_legal"]
            }
            for a in alts
        ]
    }""",
)

doc.add_heading("Arquivo 7: app/routers/questoes.py", level=2)
adicionar_codigo(
    doc,
    """from typing import Optional
from fastapi import APIRouter, Query
from app import service
from app.schemas import QuestaoCreate, QuestaoUpdate, RespostaInput

router = APIRouter(prefix="/questoes", tags=["Questões"])

@router.get("")
def listar_questoes(
    disciplina: Optional[str] = Query(None),
    banca: Optional[str] = Query(None),
    origem_tipo: Optional[str] = Query(None),
    incluir_inativas: bool = Query(False)
):
    return service.listar_questoes(disciplina, banca, origem_tipo, incluir_inativas)

@router.get("/{id_questao}")
def obter_questao(id_questao: int):
    return service.obter_questao(id_questao)

@router.post("", status_code=201)
def criar_questao(dados: QuestaoCreate):
    return service.criar_questao(dados)

@router.put("/{id_questao}")
def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    return service.atualizar_questao(id_questao, dados)

@router.delete("/{id_questao}")
def excluir_questao(id_questao: int):
    return service.excluir_questao(id_questao)

@router.post("/{id_questao}/responder")
def responder_questao(id_questao: int, resposta: RespostaInput):
    return service.responder_questao(id_questao, resposta)""",
)

doc.add_heading("Arquivo 8: app/main.py", level=2)
adicionar_codigo(
    doc,
    """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import inicializar_banco
from app.routers import questoes

inicializar_banco()

app = FastAPI(
    title="API Sistema de Questões Pro",
    description="Backend RESTful completo para gestão e simulados de questões.",
    version="2.0.0"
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
    return {"status": "online", "versao": "2.0.0"}""",
)

nome_arquivo = "Apostila_Backend_Arquitetura_Camadas.docx"
doc.save(nome_arquivo)
print(f"Apostila gerada com sucesso: {nome_arquivo}")