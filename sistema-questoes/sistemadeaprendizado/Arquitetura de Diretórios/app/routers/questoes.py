from typing import Optional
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
