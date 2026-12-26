from typing import List, Optional
from pydantic import BaseModel, Field


class RespostaInput(BaseModel):
    """Contrato de entrada quando o usuário responde uma questão."""
    alternativa_marcada: str = Field(..., min_length=1, max_length=10, examples=["A"])


class DetalheAlternativaResposta(BaseModel):
    """Detalhes individuais de cada alternativa na correção do simulado."""
    letra: str
    correta: bool
    justificativa: Optional[str] = None
    base_legal: Optional[str] = None


class RespostaResultadoOut(BaseModel):
    """Contrato de saída após o usuário confirmar a resposta no simulado."""
    acertou: bool
    alternativa_marcada: str
    gabarito_oficial: Optional[str] = None
    detalhes_alternativas: List[DetalheAlternativaResposta]
