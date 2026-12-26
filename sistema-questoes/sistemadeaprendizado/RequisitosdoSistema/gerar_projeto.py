import os
import zipfile

PASTA_PROJETO = "sistema_questoes_backend"
NOME_ZIP = f"{PASTA_PROJETO}.zip"

arquivos = {
    "requirements.txt": """fastapi
uvicorn
pydantic
""",
    "app/__init__.py": "# Torna a pasta app um pacote Python.\n",
    "app/routers/__init__.py": "# Torna a pasta routers um pacote Python.\n",
    "app/database.py": """import sqlite3

ARQUIVO_DB = "banco_questoes.db"


def conectar():
    conn = sqlite3.connect(ARQUIVO_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def inicializar_banco():
    conn = conectar()
    cursor = conn.cursor()
    cursor.executescript(\"\"\"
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
    \"\"\")

    cursor.execute("SELECT COUNT(*) FROM Questoes;")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            \"\"\"
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        \"\"\",
            (
                "OAB-40-01",
                "OAB",
                "FGV",
                "XL Exame de Ordem",
                2024,
                "Direito Processual Civil",
                "Recursos",
                "O juiz indeferiu o pedido de tutela provisória de urgência formulado pelo autor. Qual o recurso cabível?",
                "Correta",
                "Valida",
            ),
        )
        id_q = cursor.lastrowid
        alts = [
            (
                id_q,
                "A",
                "Agravo de instrumento, no prazo de 15 dias úteis.",
                1,
                "Correta. Cabe agravo contra decisão sobre tutela provisória.",
                "Art. 1.015, I, CPC",
            ),
            (
                id_q,
                "B",
                "Apelação, no prazo de 15 dias úteis.",
                0,
                "Incorreta. Apelação é contra sentença.",
                "Art. 1.009 CPC",
            ),
            (
                id_q,
                "C",
                "Agravo interno, no prazo de 15 dias úteis.",
                0,
                "Incorreta. Cabe contra decisão de relator.",
                "Art. 1.021 CPC",
            ),
            (
                id_q,
                "D",
                "Embargos de declaração para reforma do mérito.",
                0,
                "Incorreta. Embargos servem para sanar vícios formais.",
                "Art. 1.022 CPC",
            ),
        ]
        cursor.executemany(
            \"\"\"
            INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
            VALUES (?, ?, ?, ?, ?, ?)
        \"\"\",
            alts,
        )

    conn.commit()
    conn.close()
""",
    "app/schemas.py": """from typing import List, Optional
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
    alternativa_marcada: str
""",
    "app/repository.py": """from datetime import date
from typing import Optional
from app.database import conectar
from app.schemas import QuestaoCreate, QuestaoUpdate


def listar_questoes(
    disciplina: Optional[str] = None,
    banca: Optional[str] = None,
    origem_tipo: Optional[str] = None,
    incluir_inativas: bool = False,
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
            (q["id_questao"],),
        ).fetchall()
        q["alternativas"] = [dict(a) for a in alts]

    conn.close()
    return questoes


def buscar_questao_por_id(id_questao: int):
    conn = conectar()
    questao = conn.execute(
        "SELECT * FROM Questoes WHERE id_questao = ?", (id_questao,)
    ).fetchone()
    if not questao:
        conn.close()
        return None

    q_dict = dict(questao)
    alts = conn.execute(
        "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
        (id_questao,),
    ).fetchall()
    q_dict["alternativas"] = [dict(a) for a in alts]
    conn.close()
    return q_dict


def criar_questao(dados: QuestaoCreate):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            \"\"\"
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Valida')
        \"\"\",
            (
                dados.codigo_externo.strip(),
                dados.origem_tipo,
                dados.banca.strip(),
                dados.orgao_ou_exame,
                dados.ano,
                dados.disciplina.strip(),
                dados.assunto_principal.strip(),
                dados.enunciado.strip(),
                dados.comando_questao,
            ),
        )
        id_q = cursor.lastrowid

        for alt in dados.alternativas:
            cursor.execute(
                \"\"\"
                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                VALUES (?, ?, ?, ?, ?, ?)
            \"\"\",
                (
                    id_q,
                    alt.letra_ou_ordem.upper(),
                    alt.texto_afirmativa,
                    alt.is_gabarito_oficial,
                    alt.justificativa,
                    alt.base_legal,
                ),
            )

        conn.commit()
        return id_q
    finally:
        conn.close()


def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    conn = conectar()
    cursor = conn.cursor()
    existente = cursor.execute(
        "SELECT id_questao FROM Questoes WHERE id_questao = ?", (id_questao,)
    ).fetchone()
    if not existente:
        conn.close()
        return False

    dados_dict = dados.model_dump(exclude={"alternativas"}, exclude_none=True)
    if dados_dict:
        set_clause = ", ".join([f"{col} = ?" for col in dados_dict.keys()])
        valores = list(dados_dict.values()) + [id_questao]
        cursor.execute(
            f"UPDATE Questoes SET {set_clause} WHERE id_questao = ?", valores
        )

    if dados.alternativas is not None:
        cursor.execute(
            "DELETE FROM Alternativas WHERE id_questao = ?", (id_questao,)
        )
        for alt in dados.alternativas:
            cursor.execute(
                \"\"\"
                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                VALUES (?, ?, ?, ?, ?, ?)
            \"\"\",
                (
                    id_questao,
                    alt.letra_ou_ordem.upper(),
                    alt.texto_afirmativa,
                    alt.is_gabarito_oficial,
                    alt.justificativa,
                    alt.base_legal,
                ),
            )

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
    alts = conn.execute(
        "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
        (id_questao,),
    ).fetchall()
    conn.close()
    return [dict(a) for a in alts]


def registrar_resolucao(id_questao: int, letra: str, acertou: int):
    conn = conectar()
    conn.execute(
        "INSERT INTO Historico_Resolucao (id_questao, data_resolucao, alternativa_marcada, acertou) VALUES (?, ?, ?, ?)",
        (id_questao, str(date.today()), letra, acertou),
    )
    conn.commit()
    conn.close()
""",
    "app/service.py": """import sqlite3
from typing import Optional
from fastapi import HTTPException
from app import repository
from app.schemas import QuestaoCreate, QuestaoUpdate, RespostaInput


def listar_questoes(
    disciplina: Optional[str],
    banca: Optional[str],
    origem_tipo: Optional[str],
    incluir_inativas: bool,
):
    questoes = repository.listar_questoes(
        disciplina, banca, origem_tipo, incluir_inativas
    )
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
        raise HTTPException(
            status_code=400,
            detail=f"Já existe uma questão com o código '{dados.codigo_externo}'.",
        )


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
                "base_legal": a["base_legal"],
            }
            for a in alts
        ],
    }
""",
    "app/routers/questoes.py": """from typing import Optional
from fastapi import APIRouter, Query
from app import service
from app.schemas import QuestaoCreate, QuestaoUpdate, RespostaInput

router = APIRouter(prefix="/questoes", tags=["Questões"])


@router.get("")
def listar_questoes(
    disciplina: Optional[str] = Query(None),
    banca: Optional[str] = Query(None),
    origem_tipo: Optional[str] = Query(None),
    incluir_inativas: bool = Query(False),
):
    return service.listar_questoes(
        disciplina, banca, origem_tipo, incluir_inativas
    )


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
    return service.responder_questao(id_questao, resposta)
""",
    "app/main.py": """from fastapi import FastAPI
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
""",
}

# 1. Cria as pastas e grava todos os arquivos
for caminho_relativo, conteudo in arquivos.items():
    caminho_completo = os.path.join(PASTA_PROJETO, caminho_relativo)
    os.makedirs(os.path.dirname(caminho_completo), exist_ok=True)
    with open(caminho_completo, "w", encoding="utf-8") as f:
        f.write(conteudo)

# 2. Compacta tudo no arquivo .zip
with zipfile.ZipFile(NOME_ZIP, "w", zipfile.ZIP_DEFLATED) as zipf:
    for raiz, _, nomes_arquivos in os.walk(PASTA_PROJETO):
        for nome in nomes_arquivos:
            caminho_arquivo = os.path.join(raiz, nome)
            arcname = os.path.relpath(caminho_arquivo, start=".")
            zipf.write(caminho_arquivo, arcname=arcname)

print(f"✅ Pasta '{PASTA_PROJETO}/' criada com sucesso!")
print(f"📦 Arquivo '{NOME_ZIP}' gerado e pronto para envio aos alunos!")