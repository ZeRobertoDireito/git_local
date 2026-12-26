from typing import Any, Dict, Optional
from app.repositories import QuestaoRepository, SimuladoRepository
from app.schemas import RespostaInput


class SimuladoService:
    """Camada de regras de negócio para resolução de simulados e estatísticas."""

    def __init__(
        self,
        simulado_repo: Optional[SimuladoRepository] = None,
        questao_repo: Optional[QuestaoRepository] = None,
    ):
        self.simulado_repo = simulado_repo or SimuladoRepository()
        self.questao_repo = questao_repo or QuestaoRepository()

    def responder_questao(self, id_questao: int, resposta: RespostaInput) -> Dict[str, Any]:
        """Confere o gabarito oficial, registra no histórico e retorna o boletim comentado."""
        questao = self.questao_repo.buscar_por_id(id_questao)
        if not questao:
            raise LookupError(f"Questão com ID {id_questao} não encontrada.")

        alternativas = self.simulado_repo.buscar_alternativas_completas(id_questao)
        if not alternativas:
            raise LookupError("Esta questão não possui alternativas cadastradas.")

        letra_marcada = resposta.alternativa_marcada.strip().upper()
        escolhida = next(
            (alt for alt in alternativas if alt["letra_ou_ordem"].strip().upper() == letra_marcada),
            None,
        )
        if not escolhida:
            opcoes_validas = ", ".join(alt["letra_ou_ordem"] for alt in alternativas)
            raise ValueError(f"Alternativa '{letra_marcada}' inválida. Opções disponíveis: {opcoes_validas}.")

        gabarito = next((alt for alt in alternativas if alt["is_gabarito_oficial"] == 1), None)
        acertou = bool(escolhida["is_gabarito_oficial"] == 1)

        self.simulado_repo.registrar_resolucao(
            id_questao=id_questao,
            alternativa_marcada=letra_marcada,
            acertou=1 if acertou else 0,
        )

        return {
            "acertou": acertou,
            "alternativa_marcada": letra_marcada,
            "gabarito_oficial": gabarito["letra_ou_ordem"] if gabarito else None,
            "detalhes_alternativas": [
                {
                    "letra": alt["letra_ou_ordem"],
                    "correta": bool(alt["is_gabarito_oficial"] == 1),
                    "justificativa": alt["justificativa"],
                    "base_legal": alt["base_legal"],
                }
                for alt in alternativas
            ],
        }

    def consultar_estatisticas(self) -> Dict[str, Any]:
        """Retorna o resumo de desempenho acumulado no histórico de resoluções."""
        return self.simulado_repo.obter_estatisticas()
