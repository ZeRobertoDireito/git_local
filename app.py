import sqlite3
from datetime import date
import pandas as pd
import streamlit as st

ARQUIVO_DB = "banco_questoes.db"

st.set_page_config(page_title="Banco de Questões Jurídicas", layout="wide")


def conectar():
    conn = sqlite3.connect(ARQUIVO_DB)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


st.title("📚 Sistema de Questões (Concursos, OAB e Faculdade)")

# --- BARRA LATERAL (FILTROS E BACKUP) ---
st.sidebar.header("Filtros de Estudo")
conn = conectar()

df_questoes = pd.read_sql_query("SELECT * FROM Questoes WHERE status_validade = 'Valida'", conn)

if df_questoes.empty:
    st.warning("Nenhuma questão válida encontrada no banco. Rode o script de importação primeiro.")
    st.stop()

disciplinas = ["Todas"] + sorted(df_questoes["disciplina"].dropna().unique().tolist())
bancas = ["Todas"] + sorted(df_questoes["banca"].dropna().unique().tolist())
origens = ["Todas"] + sorted(df_questoes["origem_tipo"].dropna().unique().tolist())

disc_sel = st.sidebar.selectbox("Disciplina", disciplinas)
banca_sel = st.sidebar.selectbox("Banca", bancas)
origem_sel = st.sidebar.selectbox("Origem", origens)

# Aplica filtros
df_filtrado = df_questoes.copy()
if disc_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado["disciplina"] == disc_sel]
if banca_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado["banca"] == banca_sel]
if origem_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado["origem_tipo"] == origem_sel]

st.sidebar.markdown("---")
st.sidebar.metric("Questões encontradas", len(df_filtrado))

# Botão para baixar o .db atualizado (protege seus registros na nuvem)
with open(ARQUIVO_DB, "rb") as f:
    st.sidebar.download_button(
        label="⬇️ Baixar banco (.db) atualizado",
        data=f,
        file_name="banco_questoes_atualizado.db",
        mime="application/octet-stream"
    )

# --- EXIBIÇÃO DAS QUESTÕES ---
if df_filtrado.empty:
    st.info("Nenhuma questão corresponde aos filtros selecionados.")
else:
    opcoes_q = df_filtrado.apply(
        lambda r: f"{r['codigo_externo']} | {r['banca']} ({r['ano']}) - {r['assunto_principal']}", axis=1
    ).tolist()

    escolha = st.selectbox("Selecione a questão:", opcoes_q)
    cod_selecionado = escolha.split(" | ")[0]
    questao = df_filtrado[df_filtrado["codigo_externo"] == cod_selecionado].iloc[0]

    st.subheader(f"{questao['codigo_externo']} • {questao['disciplina']} ({questao['assunto_principal']})")
    st.caption(f"Banca: {questao['banca']} | Órgão/Exame: {questao['orgao_ou_exame']} | Ano: {questao['ano']} | Comando: {questao['comando_questao']}")
    st.write(questao["enunciado"])

    # Busca alternativas da questão
    df_alts = pd.read_sql_query(
        "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
        conn,
        params=(int(questao["id_questao"]),)
    )

    if not df_alts.empty:
        lista_radio = [
            f"{row['letra_ou_ordem']}) {row['texto_afirmativa']}" for _, row in df_alts.iterrows()
        ]
        resposta_usuario = st.radio("Escolha sua resposta:", lista_radio, index=None)

        if st.button("Responder e Salvar"):
            if resposta_usuario is None:
                st.warning("Selecione uma alternativa antes de confirmar.")
            else:
                letra_marcada = resposta_usuario.split(")")[0]
                alt_escolhida = df_alts[df_alts["letra_ou_ordem"] == letra_marcada].iloc[0]
                acertou = int(alt_escolhida["is_gabarito_oficial"])

                # Salva no Historico_Resolucao
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO Historico_Resolucao (id_questao, data_resolucao, alternativa_marcada, acertou)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(id_questao, data_resolucao, alternativa_marcada) DO UPDATE SET acertou = excluded.acertou;
                """, (int(questao["id_questao"]), str(date.today()), letra_marcada, acertou))
                conn.commit()

                if acertou == 1:
                    st.success("✅ Resposta Correta!")
                else:
                    gabarito = df_alts[df_alts["is_gabarito_oficial"] == 1].iloc[0]
                    st.error(f"❌ Resposta Incorreta. O gabarito oficial é a letra **{gabarito['letra_ou_ordem']}**.")

                with st.expander("Ver Justificativas e Base Legal", expanded=True):
                    for _, alt in df_alts.iterrows():
                        status_icon = "🟢" if alt["is_gabarito_oficial"] == 1 else "🔴"
                        st.markdown(f"**{status_icon} {alt['letra_ou_ordem']})** {alt['justificativa'] or 'Sem justificativa cadastrada.'}")
                        if alt["base_legal_jurisprudencia"]:
                            st.caption(f"📖 Base Legal: {alt['base_legal_jurisprudencia']}")

conn.close()
