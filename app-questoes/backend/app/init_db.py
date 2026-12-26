from .database import conectar
#Arqiuivo para criação de uma banco de dados NOVO.


def criar_tabelas() -> None:
    """Cria a estrutura inicial de tabelas e índices no banco de dados."""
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

    CREATE TABLE IF NOT EXISTS dicionario (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tabela TEXT NOT NULL,
        coluna TEXT NOT NULL,
        tipo_esperado TEXT,
        obrigatorio INTEGER DEFAULT 0,
        descricao TEXT,
        exemplo TEXT,
        UNIQUE(tabela, coluna)
    );

    CREATE INDEX IF NOT EXISTS idx_questoes_filtro ON Questoes(disciplina, banca, origem_tipo);
    CREATE INDEX IF NOT EXISTS idx_alternativas_questao ON Alternativas(id_questao);
    """)

    conn.commit()
    conn.close()
    print("Estrutura do banco de dados verificada/criada com sucesso!")


if __name__ == "__main__":
    criar_tabelas()
