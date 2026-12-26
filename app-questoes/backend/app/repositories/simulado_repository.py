from datetime import date
from typing import Any, Dict, List
from app.database import conectar


class SimuladoRepository:
    """Camada de acesso a dados para resolução de questões e histórico de estudo."""

    def buscar_alternativas_completas(self, id_questao: int) -> List[Dict[str, Any]]:
        conn = conectar()
        try:
            rows = conn.execute(
                """
                SELECT * FROM Alternativas
                WHERE id_questao = ?
                ORDER BY letra_ou_ordem
                """,
                (id_questao,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def registrar_resolucao(
        self, id_questao: int, alternativa_marcada: str, acertou: int
    ) -> int:
        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO Historico_Resolucao (
                    id_questao, data_resolucao, alternativa_marcada, acertou
                ) VALUES (?, ?, ?, ?)
                """,
                (id_questao, str(date.today()), alternativa_marcada, acertou),
            )
            id_res = cursor.lastrowid
            conn.commit()
            return int(id_res)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def obter_estatisticas(self) -> Dict[str, Any]:
        conn = conectar()
        try:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_respondidas,
                    COALESCE(SUM(acertou), 0) AS total_acertos
                FROM Historico_Resolucao
                """
            ).fetchone()
            total = int(row["total_respondidas"])
            acertos = int(row["total_acertos"])
            erros = total - acertos
            percentual = round((acertos / total) * 100, 1) if total > 0 else 0.0
            return {
                "total_respondidas": total,
                "total_acertos": acertos,
                "total_erros": erros,
                "percentual_acerto": percentual,
            }
        finally:
            conn.close()
