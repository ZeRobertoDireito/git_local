import sqlite3
from typing import Optional
from fastapi import HTTPException
from app import repository
from app.schemas import QuestaoCreate, QuestaoUpdate, RespostaInput


def listar_questoes(
    disciplina: Optional[str],
    banca: Optional[str],
    origem_tipo: Optional[str],
    incluir_inativas: bool,
):
    questoes = repository.listar_questoes(
        disciplina, banca, origem_tipo, incluir_inativas
    )
    return {"total": len(questoes), "questoes": questoes}


def obter_questao(id_questao: int):
    questao = repository.buscar_questao_por_id(id_questao)
    if not questao:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    return questao


def criar_questao(dados: QuestaoCreate):
    try:
        id_q = repository.criar_questao(dados)
        return {"mensagem": "Questão criada com sucesso!", "id_questao": id_q}
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail=f"Já existe uma questão com o código '{dados.codigo_externo}'.",
        )


def atualizar_questao(id_questao: int, dados: QuestaoUpdate):
    sucesso = repository.atualizar_questao(id_questao, dados)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    return {"mensagem": "Questão atualizada com sucesso!"}


def excluir_questao(id_questao: int):
    sucesso = repository.excluir_questao(id_questao)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")
    return {"mensagem": "Questão excluída com sucesso."}


def responder_questao(id_questao: int, resposta: RespostaInput):
    alts = repository.buscar_alternativas(id_questao)
    if not alts:
        raise HTTPException(status_code=404, detail="Questão não encontrada.")

    letra = resposta.alternativa_marcada.strip().upper()
    escolhida = next((a for a in alts if a["letra_ou_ordem"] == letra), None)
    if not escolhida:
        raise HTTPException(status_code=400, detail="Alternativa inválida.")

    gabarito = next((a for a in alts if a["is_gabarito_oficial"] == 1), None)
    acertou = int(escolhida["is_gabarito_oficial"])

    repository.registrar_resolucao(id_questao, letra, acertou)

    return {
        "acertou": bool(acertou),
        "alternativa_marcada": letra,
        "gabarito_oficial": gabarito["letra_ou_ordem"] if gabarito else None,
        "detalhes_alternativas": [
            {
                "letra": a["letra_ou_ordem"],
                "correta": bool(a["is_gabarito_oficial"]),
                "justificativa": a["justificativa"],
                "base_legal": a["base_legal"],
            }
            for a in alts
        ],
    }
