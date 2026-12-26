from typing import List, Optional
from pydantic import BaseModel, Field


class AlternativaInput(BaseModel):
    """Contrato de entrada para cadastrar ou editar uma alternativa."""
    letra_ou_ordem: str = Field(..., min_length=1, max_length=10, examples=["A"])
    texto_afirmativa: str = Field(..., min_length=1, examples=["Texto da alternativa"])
    is_gabarito_oficial: int = Field(..., ge=0, le=1, examples=[1])
    justificativa: Optional[str] = Field(None, examples=["Explicação fundamentada"])
    base_legal: Optional[str] = Field(None, examples=["Art. 5º, XI, CF/88"])


class AlternativaSimuladoOut(BaseModel):
    """Contrato de saída para exibir alternativas no simulado (oculta o gabarito)."""
    id_alternativa: int
    letra_ou_ordem: str
    texto_afirmativa: str


class AlternativaDetalheOut(BaseModel):
    """Contrato de saída completo (usado após responder ou na tela de edição)."""
    id_alternativa: Optional[int] = None
    letra_ou_ordem: str
    texto_afirmativa: str
    is_gabarito_oficial: int
    justificativa: Optional[str] = None
    base_legal: Optional[str] = None


class QuestaoCreate(BaseModel):
    """Contrato de entrada para criar uma nova questão."""
    codigo_externo: str = Field(..., min_length=2, examples=["OAB-42-01"])
    origem_tipo: str = Field(..., examples=["OAB", "Concurso", "Faculdade"])
    banca: str = Field(..., min_length=2, examples=["FGV"])
    orgao_ou_exame: Optional[str] = Field(None, examples=["XLII Exame de Ordem"])
    ano: int = Field(..., ge=1980, le=2050, examples=[2025])
    disciplina: str = Field(..., min_length=2, examples=["Direito Constitucional"])
    assunto_principal: str = Field(..., min_length=2, examples=["Direitos Fundamentais"])
    enunciado: str = Field(..., min_length=5, examples=["Enunciado completo da questão..."])
    comando_questao: str = Field("Correta", examples=["Correta", "Incorreta", "Julgue"])
    alternativas: List[AlternativaInput] = Field(..., min_length=2)


class QuestaoUpdate(BaseModel):
    """Contrato de entrada para atualizar uma questão existente."""
    codigo_externo: Optional[str] = None
    origem_tipo: Optional[str] = None
    banca: Optional[str] = None
    orgao_ou_exame: Optional[str] = None
    ano: Optional[int] = Field(None, ge=1980, le=2050)
    disciplina: Optional[str] = None
    assunto_principal: Optional[str] = None
    enunciado: Optional[str] = None
    comando_questao: Optional[str] = None
    status_validade: Optional[str] = None
    alternativas: Optional[List[AlternativaInput]] = None
