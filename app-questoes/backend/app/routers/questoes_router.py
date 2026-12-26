from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas import QuestaoCreate, QuestaoUpdate
from app.services import QuestaoService

router = APIRouter(prefix="/questoes", tags=["Questões (CRUD)"])
service = QuestaoService()

@router.get("")
def listar_questoes(
    disciplina: Optional[str] = Query(None, description="Filtrar por disciplina"),
    banca: Optional[str] = Query(None, description="Filtrar por banca"),
    origem_tipo: Optional[str] = Query(None, description="Concurso, OAB ou Faculdade"),
    incluir_inativas: bool = Query(False, description="Incluir questões desatualizadas ou anuladas")
):
    questoes = service.listar_questoes(
        disciplina=disciplina,
        banca=banca,
        origem_tipo=origem_tipo,
        incluir_inativas=incluir_inativas
    )
    return {"total": len(questoes), "questoes": questoes}

@router.get("/{id_questao}")
def obter_questao(id_questao: int):
    try:
        return service.obter_questao_detalhada(id_questao)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("", status_code=201)
def criar_questao(dados: QuestaoCreate):
    try:
        id_q = service.criar_questao(dados)
        return {"mensagem": "Questão criada com sucesso!", "id_questao": id_q}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{id_questao}")
def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    try:
        service.atualizar_questao(id_questao, dados)
        return {"mensagem": "Questão atualizada com sucesso!"}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{id_questao}")
def excluir_questao(id_questao: int):
    try:
        service.excluir_questao(id_questao)
        return {"mensagem": "Questão excluída com sucesso."}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
