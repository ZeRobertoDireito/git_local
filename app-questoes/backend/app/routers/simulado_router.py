from fastapi import APIRouter, HTTPException
from app.schemas import RespostaInput, RespostaResultadoOut
from app.services import SimuladoService

router = APIRouter(tags=["Simulado & Estatísticas"])
service = SimuladoService()

@router.post("/questoes/{id_questao}/responder", response_model=RespostaResultadoOut)
def responder_questao(id_questao: int, resposta: RespostaInput):
    try:
        return service.responder_questao(id_questao, resposta)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/simulado/estatisticas")
def obter_estatisticas():
    return service.consultar_estatisticas()
