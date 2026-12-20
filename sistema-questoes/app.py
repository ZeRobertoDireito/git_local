import sqlite3
from datetime import date
import pandas as pd
import streamlit as st

ARQUIVO_DB = "banco_questoes.db"

st.set_page_config(page_title="Sistema de Questões CRUD", page_icon="⚖️", layout="wide")


# ==========================================
# BANCO DE DADOS (INICIALIZAÇÃO AUTOMÁTICA)
# ==========================================
def conectar():
    conn = sqlite3.connect(ARQUIVO_DB)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def inicializar_banco():
    conn = conectar()
    cursor = conn.cursor()
    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS Questoes (
        id_questao INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_externo TEXT UNIQUE NOT NULL,
        origem_tipo TEXT NOT NULL,
        banca TEXT NOT NULL,
        orgao_ou_exame TEXT,
        ano INTEGER NOT NULL,
        disciplina TEXT NOT NULL,
        assunto_principal TEXT NOT NULL,
        enunciado TEXT NOT NULL,
        comando_questao TEXT NOT NULL,
        status_validade TEXT DEFAULT 'Valida'
    );

    CREATE TABLE IF NOT EXISTS Alternativas (
        id_alternativa INTEGER PRIMARY KEY AUTOINCREMENT,
        id_questao INTEGER NOT NULL,
        letra_ou_ordem TEXT NOT NULL,
        texto_afirmativa TEXT NOT NULL,
        is_gabarito_oficial INTEGER NOT NULL DEFAULT 0,
        justificativa TEXT,
        base_legal TEXT,
        FOREIGN KEY (id_questao) REFERENCES Questoes(id_questao) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Historico_Resolucao (
        id_resolucao INTEGER PRIMARY KEY AUTOINCREMENT,
        id_questao INTEGER NOT NULL,
        data_resolucao TEXT NOT NULL,
        alternativa_marcada TEXT,
        acertou INTEGER NOT NULL,
        FOREIGN KEY (id_questao) REFERENCES Questoes(id_questao) ON DELETE CASCADE
    );
    """)

    # Insere 1 questão de exemplo se o banco estiver vazio
    cursor.execute("SELECT COUNT(*) FROM Questoes;")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "OAB-40-01", "OAB", "FGV", "XL Exame de Ordem", 2024,
            "Direito Processual Civil", "Recursos",
            "O juiz indeferiu o pedido de tutela provisória de urgência formulado pelo autor. Qual o recurso cabível?",
            "Correta", "Valida"
        ))
        id_q = cursor.lastrowid
        alts_exemplo = [
            (id_q, "A", "Agravo de instrumento, no prazo de 15 dias úteis.", 1, "Correta. Cabe agravo contra decisão sobre tutela provisória.", "Art. 1.015, I, CPC"),
            (id_q, "B", "Apelação, no prazo de 15 dias úteis.", 0, "Incorreta. Apelação é contra sentença.", "Art. 1.009 CPC"),
            (id_q, "C", "Agravo interno, no prazo de 15 dias úteis.", 0, "Incorreta. Cabe contra decisão de relator.", "Art. 1.021 CPC"),
            (id_q, "D", "Embargos de declaração para reforma do mérito.", 0, "Incorreta. Embargos servem para sanar vícios formais.", "Art. 1.022 CPC"),
        ]
        cursor.executemany("""
            INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
            VALUES (?, ?, ?, ?, ?, ?)
        """, alts_exemplo)

    conn.commit()
    conn.close()


inicializar_banco()

# ==========================================
# BARRA LATERAL (BACKUP DO BANCO)
# ==========================================
st.sidebar.title("⚖️ Gestão do Banco")
st.sidebar.info("Como servidores gratuitos reiniciam periodicamente, baixe seu arquivo .db após cadastrar ou resolver questões.")

with open(ARQUIVO_DB, "rb") as f:
    st.sidebar.download_button(
        label="⬇️ Baixar Backup (.db)",
        data=f,
        file_name="banco_questoes.db",
        mime="application/octet-stream"
    )

# ==========================================
# NAVEGAÇÃO PRINCIPAL (CRUD + ESTUDO)
# ==========================================
st.title("📚 Sistema Web de Questões Jurídicas")
aba_resolver, aba_criar, aba_gerenciar = st.tabs([
    "📝 Resolver Questões (Read)",
    "➕ Nova Questão (Create)",
    "⚙️ Editar ou Excluir (Update / Delete)"
])

# ------------------------------------------
# ABA 1: READ & RESOLVER QUESTÕES
# ------------------------------------------
with aba_resolver:
    conn = conectar()
    df_q = pd.read_sql_query("SELECT * FROM Questoes WHERE status_validade = 'Valida'", conn)

    if df_q.empty:
        st.warning("Nenhuma questão válida cadastrada. Use a aba 'Nova Questão' para adicionar.")
    else:
        col1, col2, col3 = st.columns(3)
        disc_sel = col1.selectbox("Disciplina", ["Todas"] + sorted(df_q["disciplina"].unique().tolist()))
        banca_sel = col2.selectbox("Banca", ["Todas"] + sorted(df_q["banca"].unique().tolist()))
        origem_sel = col3.selectbox("Origem", ["Todas"] + sorted(df_q["origem_tipo"].unique().tolist()))

        df_filt = df_q.copy()
        if disc_sel != "Todas":
            df_filt = df_filt[df_filt["disciplina"] == disc_sel]
        if banca_sel != "Todas":
            df_filt = df_filt[df_filt["banca"] == banca_sel]
        if origem_sel != "Todas":
            df_filt = df_filt[df_filt["origem_tipo"] == origem_sel]

        if df_filt.empty:
            st.info("Nenhuma questão encontrada com esses filtros.")
        else:
            opcoes = df_filt.apply(lambda r: f"{r['codigo_externo']} | {r['banca']} ({r['ano']}) - {r['assunto_principal']}", axis=1).tolist()
            escolha = st.selectbox("Escolha a questão:", opcoes)
            cod = escolha.split(" | ")[0]
            q_atual = df_filt[df_filt["codigo_externo"] == cod].iloc[0]

            st.markdown("---")
            st.subheader(f"{q_atual['codigo_externo']} — {q_atual['disciplina']} ({q_atual['assunto_principal']})")
            st.caption(f"Banca: {q_atual['banca']} | Exame/Órgão: {q_atual['orgao_ou_exame']} | Ano: {q_atual['ano']} | Comando: {q_atual['comando_questao']}")
            st.write(q_atual["enunciado"])

            df_alts = pd.read_sql_query(
                "SELECT * FROM Alternativas WHERE id_questao = ? ORDER BY letra_ou_ordem",
                conn, params=(int(q_atual["id_questao"]),)
            )

            if not df_alts.empty:
                lista_opcoes = [f"{r['letra_ou_ordem']}) {r['texto_afirmativa']}" for _, r in df_alts.iterrows()]
                resp = st.radio("Selecione a alternativa:", lista_opcoes, index=None)

                if st.button("Confirmar Resposta", type="primary"):
                    if resp is None:
                        st.warning("Marque uma opção antes de confirmar.")
                    else:
                        letra = resp.split(")")[0]
                        alt_marcada = df_alts[df_alts["letra_ou_ordem"] == letra].iloc[0]
                        acertou = int(alt_marcada["is_gabarito_oficial"])

                        cursor = conn.cursor()
                        cursor.execute(
                            "INSERT INTO Historico_Resolucao (id_questao, data_resolucao, alternativa_marcada, acertou) VALUES (?, ?, ?, ?)",
                            (int(q_atual["id_questao"]), str(date.today()), letra, acertou)
                        )
                        conn.commit()

                        if acertou == 1:
                            st.success("✅ Você acertou!")
                        else:
                            gab = df_alts[df_alts["is_gabarito_oficial"] == 1].iloc[0]
                            st.error(f"❌ Você errou. O gabarito oficial é a letra **{gab['letra_ou_ordem']}**.")

                        with st.expander("Ver Justificativas e Base Legal", expanded=True):
                            for _, a in df_alts.iterrows():
                                icone = "🟢" if a["is_gabarito_oficial"] == 1 else "🔴"
                                st.markdown(f"**{icone} {a['letra_ou_ordem']})** {a['justificativa'] or 'Sem justificativa.'}")
                                if a["base_legal"]:
                                    st.caption(f"📖 {a['base_legal']}")
    conn.close()

# ------------------------------------------
# ABA 2: CREATE (CADASTRAR NOVA QUESTÃO)
# ------------------------------------------
with aba_criar:
    st.subheader("Cadastrar Nova Questão")
    with st.form("form_nova_questao", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        codigo_novo = c1.text_input("Código Único *", placeholder="Ex: OAB-41-05")
        origem_nova = c2.selectbox("Origem *", ["Concurso", "OAB", "Faculdade"])
        banca_nova = c3.text_input("Banca / Instituição *", placeholder="Ex: FGV, Cebraspe")
        ano_novo = c4.number_input("Ano *", min_value=1990, max_value=2035, value=2026)

        c5, c6, c7, c8 = st.columns(4)
        orgao_novo = c5.text_input("Órgão ou Exame", placeholder="Ex: TJ-PE, Exame XLI")
        disc_nova = c6.text_input("Disciplina *", placeholder="Ex: Direito Penal")
        assunto_novo = c7.text_input("Assunto Principal *", placeholder="Ex: Crimes contra a Pessoa")
        comando_novo = c8.selectbox("Comando *", ["Correta", "Incorreta", "Julgue"])

        enunciado_novo = st.text_area("Enunciado da Questão *", height=120)

        st.markdown("#### Alternativas (Deixe em branco as letras que não usar, ex: E na OAB)")
        letras = ["A", "B", "C", "D", "E"]
        dados_alts = []
        gabarito_letra = st.selectbox("Qual letra é o Gabarito Oficial? *", letras)

        for l in letras:
            with st.expander(f"Alternativa {l}", expanded=(l in ["A", "B", "C", "D"])):
                txt = st.text_input(f"Texto da alternativa {l}", key=f"txt_{l}")
                just = st.text_input(f"Justificativa da {l}", key=f"just_{l}")
                lei = st.text_input(f"Base legal/Súmula da {l}", key=f"lei_{l}")
                dados_alts.append((l, txt, just, lei))

        salvar = st.form_submit_button("💾 Salvar Questão no Banco", type="primary")

        if salvar:
            if not codigo_novo or not banca_nova or not disc_nova or not assunto_novo or not enunciado_novo:
                st.error("Preencha todos os campos obrigatórios marcados com *.")
            else:
                try:
                    conn = conectar()
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO Questoes (codigo_externo, origem_tipo, banca, orgao_ou_exame, ano, disciplina, assunto_principal, enunciado, comando_questao, status_validade)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Valida')
                    """, (codigo_novo.strip(), origem_nova, banca_nova.strip(), orgao_novo.strip(), int(ano_novo), disc_nova.strip(), assunto_novo.strip(), enunciado_novo.strip(), comando_novo))
                    id_inserido = cursor.lastrowid

                    for l, txt, just, lei in dados_alts:
                        if txt.strip():
                            eh_gab = 1 if l == gabarito_letra else 0
                            cursor.execute("""
                                INSERT INTO Alternativas (id_questao, letra_ou_ordem, texto_afirmativa, is_gabarito_oficial, justificativa, base_legal)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (id_inserido, l, txt.strip(), eh_gab, just.strip(), lei.strip()))

                    conn.commit()
                    conn.close()
                    st.success(f"Questão **{codigo_novo}** salva com sucesso!")
                except sqlite3.IntegrityError:
                    st.error(f"Já existe uma questão com o código **{codigo_novo}**. Use outro código.")

# ------------------------------------------
# ABA 3: UPDATE & DELETE (EDITAR / EXCLUIR)
# ------------------------------------------
with aba_gerenciar:
    st.subheader("Gerenciar Questões Existentes")
    conn = conectar()
    df_todas = pd.read_sql_query("SELECT * FROM Questoes ORDER BY id_questao DESC", conn)

    if df_todas.empty:
        st.info("Nenhuma questão cadastrada no banco.")
    else:
        st.dataframe(
            df_todas[["id_questao", "codigo_externo", "origem_tipo", "banca", "ano", "disciplina", "assunto_principal", "status_validade"]],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")
        cods_disponiveis = df_todas["codigo_externo"].tolist()
        cod_edit = st.selectbox("Selecione o Código da Questão para Editar ou Excluir:", cods_disponiveis)
        reg = df_todas[df_todas["codigo_externo"] == cod_edit].iloc[0]

        col_edit, col_del = st.columns(2)

        with col_edit:
            st.markdown("#### ✏️ Atualizar Dados da Questão")
            with st.form("form_editar"):
                e_banca = st.text_input("Banca", value=reg["banca"])
                e_disc = st.text_input("Disciplina", value=reg["disciplina"])
                e_assunto = st.text_input("Assunto Principal", value=reg["assunto_principal"])
                e_enunciado = st.text_area("Enunciado", value=reg["enunciado"], height=100)
                status_opcoes = ["Valida", "Anulada", "Desatualizada"]
                idx_status = status_opcoes.index(reg["status_validade"]) if reg["status_validade"] in status_opcoes else 0
                e_status = st.selectbox("Status de Validade", status_opcoes, index=idx_status)

                if st.form_submit_button("Atualizar Questão"):
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE Questoes
                        SET banca = ?, disciplina = ?, assunto_principal = ?, enunciado = ?, status_validade = ?
                        WHERE id_questao = ?
                    """, (e_banca.strip(), e_disc.strip(), e_assunto.strip(), e_enunciado.strip(), e_status, int(reg["id_questao"])))
                    conn.commit()
                    st.success("Questão atualizada! Recarregue a página para ver na tabela.")

        with col_del:
            st.markdown("#### 🗑️ Excluir Questão")
            st.warning("Esta ação apaga a questão e suas alternativas permanentemente.")
            if st.button("Excluir Definitivamente", type="primary"):
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Questoes WHERE id_questao = ?", (int(reg["id_questao"]),))
                conn.commit()
                st.success(f"Questão {cod_edit} excluída!")
                st.rerun()

    conn.close()
