from typing import Any, Dict, List, Optional
from app.repositories import QuestaoRepository
from app.schemas import AlternativaInput, QuestaoCreate, QuestaoUpdate


class QuestaoService:
    """Camada de regras de negócio para gestão do acervo de questões."""

    def __init__(self, repository: Optional[QuestaoRepository] = None):
        self.repo = repository or QuestaoRepository()

    def _validar_gabarito_unico(self, alternativas: List[AlternativaInput]) -> None:
        """Garante que exista exatamente uma alternativa marcada como gabarito oficial."""
        qtd_corretas = sum(1 for alt in alternativas if alt.is_gabarito_oficial == 1)
        if qtd_corretas == 0:
            raise ValueError("A questão deve possuir exatamente 1 alternativa marcada como gabarito oficial.")
        if qtd_corretas > 1:
            raise ValueError("A questão não pode possuir mais de 1 alternativa marcada como gabarito oficial.")

        letras = [alt.letra_ou_ordem.strip().upper() for alt in alternativas]
        if len(letras) != len(set(letras)):
            raise ValueError("Existem letras ou ordens de alternativas duplicadas na mesma questão.")

    def listar_questoes(
        self,
        disciplina: Optional[str] = None,
        banca: Optional[str] = None,
        origem_tipo: Optional[str] = None,
        incluir_inativas: bool = False,
    ) -> List[Dict[str, Any]]:
        """Retorna a lista de questões aplicando filtros opcionais."""
        return self.repo.listar(
            disciplina=disciplina,
            banca=banca,
            origem_tipo=origem_tipo,
            incluir_inativas=incluir_inativas,
        )

    def obter_questao_detalhada(self, id_questao: int) -> Dict[str, Any]:
        """Busca uma questão completa pelo ID ou lança erro caso não exista."""
        questao = self.repo.buscar_por_id(id_questao)
        if not questao:
            raise LookupError(f"Questão com ID {id_questao} não encontrada.")
        return questao

    def criar_questao(self, dados: QuestaoCreate) -> Dict[str, Any]:
        """Valida regras de negócio (unicidade e gabarito) e cria uma nova questão."""
        codigo_limpo = dados.codigo_externo.strip()
        existente = self.repo.buscar_por_codigo(codigo_limpo)
        if existente:
            raise ValueError(f"Já existe uma questão cadastrada com o código '{codigo_limpo}'.")

        self._validar_gabarito_unico(dados.alternativas)

        id_criado = self.repo.criar(dados)
        return {
            "mensagem": "Questão criada com sucesso!",
            "id_questao": id_criado,
            "codigo_externo": codigo_limpo,
        }

    def atualizar_questao(self, id_questao: int, dados: QuestaoUpdate) -> Dict[str, str]:
        """Valida existência, código único e gabarito antes de atualizar a questão."""
        questao_atual = self.repo.buscar_por_id(id_questao)
        if not questao_atual:
            raise LookupError(f"Questão com ID {id_questao} não encontrada.")

        if dados.codigo_externo is not None:
            codigo_limpo = dados.codigo_externo.strip()
            outra = self.repo.buscar_por_codigo(codigo_limpo)
            if outra and outra["id_questao"] != id_questao:
                raise ValueError(f"O código '{codigo_limpo}' já está em uso por outra questão.")

        if dados.alternativas is not None:
            if len(dados.alternativas) < 2:
                raise ValueError("A questão deve conter pelo menos 2 alternativas.")
            self._validar_gabarito_unico(dados.alternativas)

        atualizado = self.repo.atualizar(id_questao, dados)
        if not atualizado:
            raise ValueError("Nenhum campo válido foi informado para atualização.")

        return {"mensagem": f"Questão {id_questao} atualizada com sucesso!"}

    def excluir_questao(self, id_questao: int) -> Dict[str, str]:
        """Remove uma questão existente do banco de dados."""
        excluido = self.repo.excluir(id_questao)
        if not excluido:
            raise LookupError(f"Questão com ID {id_questao} não encontrada.")
        return {"mensagem": f"Questão {id_questao} excluída definitivamente."}
