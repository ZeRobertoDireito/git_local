from typing import List, Optional
from pydantic import BaseModel, Field


class AlternativaInput(BaseModel):
    letra_ou_ordem: str
    texto_afirmativa: str
    is_gabarito_oficial: int = Field(..., ge=0, le=1)
    justificativa: Optional[str] = None
    base_legal: Optional[str] = None


class QuestaoCreate(BaseModel):
    codigo_externo: str
    origem_tipo: str
    banca: str
    orgao_ou_exame: Optional[str] = None
    ano: int
    disciplina: str
    assunto_principal: str
    enunciado: str
    comando_questao: str = "Correta"
    alternativas: List[AlternativaInput]


class QuestaoUpdate(BaseModel):
    codigo_externo: Optional[str] = None
    origem_tipo: Optional[str] = None
    banca: Optional[str] = None
    orgao_ou_exame: Optional[str] = None
    ano: Optional[int] = None
    disciplina: Optional[str] = None
    assunto_principal: Optional[str] = None
    enunciado: Optional[str] = None
    comando_questao: Optional[str] = None
    status_validade: Optional[str] = None
    alternativas: Optional[List[AlternativaInput]] = None


class RespostaInput(BaseModel):
    alternativa_marcada: str
