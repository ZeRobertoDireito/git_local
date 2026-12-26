import sqlite3
from datetime import date
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ARQUIVO_DB = "banco_questoes.db"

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
    conn.close()

inicializar_banco()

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

@app.get("/")
def status_api():
    return {"status": "online", "versao": "2.0.0"}

@app.get("/questoes")
def listar_questoes(
    disciplina: Optional[str] = Query(None),
    banca: Optional[str] = Query(None),
    origem_tipo: Optional[str] = Query(None),
    incluir_inativas: bool = Query(False)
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
    return {"total": len(questoes), "questoes": questoes}

@app.get("/questoes/{id_questao}")
def obter_questao(id_questao: int):
    conn = conectar()
    questao = conn.execute("SELECT * FROM Questoes WHERE id_questao = ?", (id_questao,)).fetchone()
    if not questao:
        conn.close()
        raise HTTPException(status_code=404, detail="Questão não encontrada.")

    q_dict = dict(questao)
    alts = conn.execute(
        "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
        (id_questao,)
    ).fetchall()
    q_dict["alternativas"] = [dict(a) for a in alts]
    conn.close()
    return q_dict

@app.post("/questoes", status_code=201)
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
        return {"mensagem": "Questão criada com sucesso!", "id_questao": id_q}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail=f"Já existe uma questão com o código '{dados.codigo_externo}'.")
    finally:
        conn.close()

@app.put("/questoes/{id_questao}")
def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    conn = conectar()
    cursor = conn.cursor()
    existente = cursor.execute("SELECT * FROM Questoes WHERE id_questao = ?", (id_questao,)).fetchone()
    if not existente:
        conn.close()
        raise HTTPException(status_code=404, detail="Questão não encontrada.")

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
    return {"mensagem": "Questão atualizada com sucesso!"}

@app.delete("/questoes/{id_questao}")
def excluir_questao(id_questao: int):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Questoes WHERE id_questao = ?", (id_questao,))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    conn.commit()
    conn.close()
    return {"mensagem": "Questão excluída com sucesso."}

@app.post("/questoes/{id_questao}/responder")
def responder_questao(id_questao: int, resposta: RespostaInput):
    conn = conectar()
    cursor = conn.cursor()
    alts = cursor.execute("SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem", (id_questao,)).fetchall()
    if not alts:
        conn.close()
        raise HTTPException(status_code=404, detail="Questão não encontrada.")

    letra = resposta.alternativa_marcada.strip().upper()
    escolhida = next((a for a in alts if a["letra_ou_ordem"] == letra), None)
    if not escolhida:
        conn.close()
        raise HTTPException(status_code=400, detail="Alternativa inválida.")

    gabarito = next((a for a in alts if a["is_gabarito_oficial"] == 1), None)
    acertou = int(escolhida["is_gabarito_oficial"])

    cursor.execute(
        "INSERT INTO Historico_Resolucao (id_questao, data_resolucao, alternativa_marcada, acertou) VALUES (?, ?, ?, ?)",
        (id_questao, str(date.today()), letra, acertou)
    )
    conn.commit()
    conn.close()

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
    }
