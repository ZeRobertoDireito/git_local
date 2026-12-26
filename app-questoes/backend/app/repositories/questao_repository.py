import sqlite3
from typing import Any, Dict, List, Optional
from app.database import conectar
from app.schemas import QuestaoCreate, QuestaoUpdate


class QuestaoRepository:
    """Camada de acesso a dados (CRUD) para as tabelas Questoes e Alternativas."""

    def listar(
        self,
        disciplina: Optional[str] = None,
        banca: Optional[str] = None,
        origem_tipo: Optional[str] = None,
        incluir_inativas: bool = False,
    ) -> List[Dict[str, Any]]:
        conn = conectar()
        try:
            query = "SELECT * FROM Questoes WHERE 1=1"
            params: List[Any] = []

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
                    """
                    SELECT id_alternativa, letra_ou_ordem, texto_afirmativa
                    FROM Alternativas
                    WHERE id_questao = ?
                    ORDER BY letra_ou_ordem
                    """,
                    (q["id_questao"],),
                ).fetchall()
                q["alternativas"] = [dict(a) for a in alts]

            return questoes
        finally:
            conn.close()

    def buscar_por_id(self, id_questao: int) -> Optional[Dict[str, Any]]:
        conn = conectar()
        try:
            row = conn.execute(
                "SELECT * FROM Questoes WHERE id_questao = ?", (id_questao,)
            ).fetchone()
            if not row:
                return None

            questao = dict(row)
            alts = conn.execute(
                "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
                (id_questao,),
            ).fetchall()
            questao["alternativas"] = [dict(a) for a in alts]
            return questao
        finally:
            conn.close()

    def buscar_por_codigo(self, codigo_externo: str) -> Optional[Dict[str, Any]]:
        conn = conectar()
        try:
            row = conn.execute(
                "SELECT * FROM Questoes WHERE codigo_externo = ?",
                (codigo_externo.strip(),),
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def criar(self, dados: QuestaoCreate) -> int:
        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO Questoes (
                    codigo_externo, origem_tipo, banca, orgao_ou_exame, ano,
                    disciplina, assunto_principal, enunciado, comando_questao, status_validade
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Valida')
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
                    INSERT INTO Alternativas (
                        id_questao, letra_ou_ordem, texto_afirmativa,
                        is_gabarito_oficial, justificativa, base_legal
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        id_q,
                        alt.letra_ou_ordem.strip().upper(),
                        alt.texto_afirmativa,
                        alt.is_gabarito_oficial,
                        alt.justificativa,
                        alt.base_legal,
                    ),
                )

            conn.commit()
            return int(id_q)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def atualizar(self, id_questao: int, dados: QuestaoUpdate) -> bool:
        conn = conectar()
        cursor = conn.cursor()
        try:
            existente = cursor.execute(
                "SELECT id_questao FROM Questoes WHERE id_questao = ?", (id_questao,)
            ).fetchone()
            if not existente:
                return False

            campos_questao = dados.model_dump(exclude={"alternativas"}, exclude_none=True)
            if campos_questao:
                set_clause = ", ".join([f"{col} = ?" for col in campos_questao.keys()])
                valores = list(campos_questao.values()) + [id_questao]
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
                        INSERT INTO Alternativas (
                            id_questao, letra_ou_ordem, texto_afirmativa,
                            is_gabarito_oficial, justificativa, base_legal
                        ) VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            id_questao,
                            alt.letra_ou_ordem.strip().upper(),
                            alt.texto_afirmativa,
                            alt.is_gabarito_oficial,
                            alt.justificativa,
                            alt.base_legal,
                        ),
                    )

            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def excluir(self, id_questao: int) -> bool:
        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM Questoes WHERE id_questao = ?", (id_questao,))
            afetados = cursor.rowcount
            conn.commit()
            return afetados > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
