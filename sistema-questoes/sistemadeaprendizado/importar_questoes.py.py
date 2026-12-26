import sqlite3
from datetime import datetime
import openpyxl

ARQUIVO_EXCEL = "modelo_banco_questoes_sqlite.xlsx"
ARQUIVO_DB = "banco_questoes.db"


def inicializar_banco(cursor):
    """Cria as tabelas e índices no SQLite caso o arquivo .db ainda não exista."""
    cursor.executescript("""
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS Questoes (
        id_questao INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_externo TEXT UNIQUE NOT NULL,
        origem_tipo TEXT NOT NULL CHECK (origem_tipo IN ('Concurso', 'OAB', 'Faculdade')),
        banca TEXT NOT NULL,
        orgao_ou_exame TEXT,
        cargo_ou_semestre TEXT,
        ano INTEGER NOT NULL,
        disciplina TEXT NOT NULL,
        assunto_principal TEXT NOT NULL,
        subassunto TEXT,
        enunciado TEXT NOT NULL,
        tipo_questao TEXT NOT NULL CHECK (tipo_questao IN ('Multipla_Escolha_4', 'Multipla_Escolha_5', 'Certo_Errado', 'Discursiva')),
        comando_questao TEXT NOT NULL CHECK (comando_questao IN ('Correta', 'Incorreta', 'Julgue', 'Discursiva')),
        incidencia_cobranca TEXT CHECK (incidencia_cobranca IN ('Letra de Lei', 'Jurisprudencia', 'Doutrina', 'Caso Pratico', 'Mista')),
        nivel_dificuldade TEXT CHECK (nivel_dificuldade IN ('Facil', 'Medio', 'Dificil')),
        status_validade TEXT DEFAULT 'Valida' CHECK (status_validade IN ('Valida', 'Anulada', 'Desatualizada'))
    );

    CREATE TABLE IF NOT EXISTS Alternativas (
        id_alternativa INTEGER PRIMARY KEY AUTOINCREMENT,
        id_questao INTEGER NOT NULL,
        letra_ou_ordem TEXT NOT NULL,
        texto_afirmativa TEXT NOT NULL,
        is_correta INTEGER NOT NULL CHECK (is_correta IN (0, 1)),
        is_gabarito_oficial INTEGER NOT NULL CHECK (is_gabarito_oficial IN (0, 1)),
        justificativa TEXT,
        base_legal_jurisprudencia TEXT,
        FOREIGN KEY (id_questao) REFERENCES Questoes(id_questao) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Historico_Resolucao (
        id_resolucao INTEGER PRIMARY KEY AUTOINCREMENT,
        id_questao INTEGER NOT NULL,
        data_resolucao TEXT NOT NULL,
        alternativa_marcada TEXT,
        acertou INTEGER NOT NULL CHECK (acertou IN (0, 1)),
        motivo_erro TEXT,
        UNIQUE(id_questao, data_resolucao, alternativa_marcada),
        FOREIGN KEY (id_questao) REFERENCES Questoes(id_questao) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_questoes_filtro ON Questoes(disciplina, assunto_principal, banca, ano);
    CREATE INDEX IF NOT EXISTS idx_alternativas_questao ON Alternativas(id_questao);
    """)


def limpar_texto(valor):
    """Converte células vazias em None e remove espaços extras."""
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto if texto != "" else None


def formatar_data(valor):
    """Garante que a data seja salva no formato ISO YYYY-MM-DD."""
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d")
    return limpar_texto(valor)


def sincronizar_excel_para_sqlite():
    wb = openpyxl.load_workbook(ARQUIVO_EXCEL, data_only=True)
    conn = sqlite3.connect(ARQUIVO_DB)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    inicializar_banco(cursor)

    # ---------------------------------------------------------
    # 1. IMPORTAR / ATUALIZAR QUESTOES (UPSERT)
    # ---------------------------------------------------------
    ws_q = wb["Questoes"]
    questoes_processadas = 0

    for row in ws_q.iter_rows(min_row=2, values_only=True):
        codigo = limpar_texto(row[0])
        if not codigo:
            continue  # Pula linhas em branco

        dados_q = (
            codigo,
            limpar_texto(row[1]),   # origem_tipo
            limpar_texto(row[2]),   # banca
            limpar_texto(row[3]),   # orgao_ou_exame
            limpar_texto(row[4]),   # cargo_ou_semestre
            int(row[5]),            # ano
            limpar_texto(row[6]),   # disciplina
            limpar_texto(row[7]),   # assunto_principal
            limpar_texto(row[8]),   # subassunto
            limpar_texto(row[9]),   # enunciado
            limpar_texto(row[10]),  # tipo_questao
            limpar_texto(row[11]),  # comando_questao
            limpar_texto(row[12]),  # incidencia_cobranca
            limpar_texto(row[13]),  # nivel_dificuldade
            limpar_texto(row[14]) or "Valida"  # status_validade
        )

        cursor.execute("""
            INSERT INTO Questoes (
                codigo_externo, origem_tipo, banca, orgao_ou_exame, cargo_ou_semestre,
                ano, disciplina, assunto_principal, subassunto, enunciado,
                tipo_questao, comando_questao, incidencia_cobranca, nivel_dificuldade, status_validade
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(codigo_externo) DO UPDATE SET
                origem_tipo = excluded.origem_tipo,
                banca = excluded.banca,
                orgao_ou_exame = excluded.orgao_ou_exame,
                cargo_ou_semestre = excluded.cargo_ou_semestre,
                ano = excluded.ano,
                disciplina = excluded.disciplina,
                assunto_principal = excluded.assunto_principal,
                subassunto = excluded.subassunto,
                enunciado = excluded.enunciado,
                tipo_questao = excluded.tipo_questao,
                comando_questao = excluded.comando_questao,
                incidencia_cobranca = excluded.incidencia_cobranca,
                nivel_dificuldade = excluded.nivel_dificuldade,
                status_validade = excluded.status_validade;
        """, dados_q)
        questoes_processadas += 1

    # Mapeia codigo_externo -> id_questao gerado no SQLite
    cursor.execute("SELECT codigo_externo, id_questao FROM Questoes;")
    mapa_ids = dict(cursor.fetchall())

    # ---------------------------------------------------------
    # 2. IMPORTAR / ATUALIZAR ALTERNATIVAS
    # ---------------------------------------------------------
    ws_a = wb["Alternativas"]
    alternativas_por_questao = {}

    for row in ws_a.iter_rows(min_row=2, values_only=True):
        codigo = limpar_texto(row[0])
        if not codigo or codigo not in mapa_ids:
            continue

        id_q = mapa_ids[codigo]
        alternativas_por_questao.setdefault(id_q, []).append((
            id_q,
            limpar_texto(row[1]),   # letra_ou_ordem
            limpar_texto(row[2]),   # texto_afirmativa
            int(row[3]),            # is_correta
            int(row[4]),            # is_gabarito_oficial
            limpar_texto(row[5]),   # justificativa
            limpar_texto(row[6])    # base_legal_jurisprudencia
        ))

    alternativas_inseridas = 0
    for id_q, lista_alts in alternativas_por_questao.items():
        # Remove as alternativas antigas dessa questão para reinserir atualizadas
        cursor.execute("DELETE FROM Alternativas WHERE id_questao = ?;", (id_q,))
        cursor.executemany("""
            INSERT INTO Alternativas (
                id_questao, letra_ou_ordem, texto_afirmativa, is_correta,
                is_gabarito_oficial, justificativa, base_legal_jurisprudencia
            ) VALUES (?, ?, ?, ?, ?, ?, ?);
        """, lista_alts)
        alternativas_inseridas += len(lista_alts)

    # ---------------------------------------------------------
    # 3. IMPORTAR HISTORICO DE RESOLUCAO
    # ---------------------------------------------------------
    ws_h = wb["Historico_Resolucao"]
    historicos_processados = 0

    for row in ws_h.iter_rows(min_row=2, values_only=True):
        codigo = limpar_texto(row[0])
        if not codigo or codigo not in mapa_ids:
            continue

        id_q = mapa_ids[codigo]
        dados_h = (
            id_q,
            formatar_data(row[1]),  # data_resolucao
            limpar_texto(row[2]),   # alternativa_marcada
            int(row[3]),            # acertou
            limpar_texto(row[4])    # motivo_erro
        )

        cursor.execute("""
            INSERT INTO Historico_Resolucao (
                id_questao, data_resolucao, alternativa_marcada, acertou, motivo_erro
            ) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(id_questao, data_resolucao, alternativa_marcada) DO UPDATE SET
                acertou = excluded.acertou,
                motivo_erro = excluded.motivo_erro;
        """, dados_h)
        historicos_processados += 1

    conn.commit()
    conn.close()

    print("Sincronização concluída com sucesso!")
    print(f"- Questões processadas: {questoes_processadas}")
    print(f"- Alternativas sincronizadas: {alternativas_inseridas}")
    print(f"- Registros de histórico processados: {historicos_processados}")


if __name__ == "__main__":
    sincronizar_excel_para_sqlite()
