import sqlite3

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
        cursor.execute(
            """
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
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
            """
            INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            alts,
        )

    conn.commit()
    conn.close()
