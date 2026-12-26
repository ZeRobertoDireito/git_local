from datetime import date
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
            """
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Valida')
        """,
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
                """
                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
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
                """
                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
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
