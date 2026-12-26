import { useState, useEffect } from 'react';

const API_URL = 'http://localhost:8000';

const styles = {
  page: {
    minHeight: '100vh',
    backgroundColor: '#f1f5f9',
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    color: '#1e293b',
    display: 'flex',
    flexDirection: 'column',
  },
  topSection: {
    background: 'linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%)',
    color: '#ffffff',
    padding: '24px 32px 0 32px',
    boxShadow: '0 4px 20px rgba(15, 23, 42, 0.15)',
  },
  topContainer: {
    maxWidth: '1200px',
    margin: '0 auto',
  },
  headerRow: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: '16px',
    paddingBottom: '24px',
  },
  titleGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  appTitle: {
    margin: 0,
    fontSize: '24px',
    fontWeight: '700',
    letterSpacing: '-0.5px',
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
  },
  appSubtitle: {
    margin: 0,
    fontSize: '14px',
    color: '#cbd5e1',
  },
  statsBadge: {
    backgroundColor: 'rgba(255, 255, 255, 0.12)',
    border: '1px solid rgba(255, 255, 255, 0.2)',
    padding: '8px 16px',
    borderRadius: '999px',
    fontSize: '13px',
    fontWeight: '600',
  },
  navBar: {
    display: 'flex',
    gap: '8px',
    borderBottom: '1px solid rgba(255,255,255,0.1)',
  },
  navBtn: (active) => ({
    padding: '12px 22px',
    fontSize: '14px',
    fontWeight: '600',
    border: 'none',
    borderTopLeftRadius: '10px',
    borderTopRightRadius: '10px',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
    backgroundColor: active ? '#f1f5f9' : 'transparent',
    color: active ? '#0f172a' : '#e2e8f0',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  }),
  bottomSection: {
    flex: 1,
    padding: '32px',
    maxWidth: '1200px',
    width: '100%',
    margin: '0 auto',
    boxSizing: 'border-box',
  },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 1px 3px rgba(0,0,0,0.06), 0 4px 12px rgba(0,0,0,0.03)',
    border: '1px solid #e2e8f0',
    marginBottom: '20px',
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '20px',
    flexWrap: 'wrap',
    gap: '12px',
  },
  sectionTitle: {
    margin: 0,
    fontSize: '20px',
    fontWeight: '700',
    color: '#0f172a',
  },
  tableWrapper: {
    overflowX: 'auto',
    borderRadius: '8px',
    border: '1px solid #e2e8f0',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
    textAlign: 'left',
    fontSize: '14px',
  },
  th: {
    backgroundColor: '#f8fafc',
    color: '#475569',
    fontWeight: '600',
    padding: '14px 16px',
    borderBottom: '2px solid #e2e8f0',
    whiteSpace: 'nowrap',
  },
  td: {
    padding: '14px 16px',
    borderBottom: '1px solid #f1f5f9',
    color: '#334155',
    verticalAlign: 'middle',
  },
  badge: (tipo) => {
    const map = {
      OAB: { bg: '#dbeafe', color: '#1e40af' },
      Concurso: { bg: '#fef3c7', color: '#92400e' },
      Faculdade: { bg: '#dcfce7', color: '#166534' },
    };
    const style = map[tipo] || { bg: '#e2e8f0', color: '#334155' };
    return {
      backgroundColor: style.bg,
      color: style.color,
      padding: '4px 10px',
      borderRadius: '999px',
      fontSize: '12px',
      fontWeight: '600',
      display: 'inline-block',
    };
  },
  label: {
    display: 'block',
    fontSize: '13px',
    fontWeight: '600',
    color: '#475569',
    marginBottom: '4px',
  },
  input: {
    padding: '10px 14px',
    borderRadius: '8px',
    border: '1px solid #cbd5e1',
    fontSize: '14px',
    outline: 'none',
    width: '100%',
    boxSizing: 'border-box',
    backgroundColor: '#ffffff',
  },
  btnPrimary: {
    backgroundColor: '#1e3a8a',
    color: '#ffffff',
    border: 'none',
    padding: '10px 18px',
    borderRadius: '8px',
    fontSize: '14px',
    fontWeight: '600',
    cursor: 'pointer',
  },
  btnEdit: {
    backgroundColor: '#eff6ff',
    color: '#1d4ed8',
    border: '1px solid #bfdbfe',
    padding: '6px 12px',
    borderRadius: '6px',
    fontSize: '13px',
    fontWeight: '600',
    cursor: 'pointer',
    marginRight: '6px',
  },
  btnDelete: {
    backgroundColor: '#fef2f2',
    color: '#dc2626',
    border: '1px solid #fecaca',
    padding: '6px 12px',
    borderRadius: '6px',
    fontSize: '13px',
    fontWeight: '600',
    cursor: 'pointer',
  },
  btnSecondary: {
    backgroundColor: '#e2e8f0',
    color: '#334155',
    border: 'none',
    padding: '10px 18px',
    borderRadius: '8px',
    fontSize: '14px',
    fontWeight: '600',
    cursor: 'pointer',
  },
};

function App() {
  const [telaAtiva, setTelaAtiva] = useState('lista');
  const [questoes, setQuestoes] = useState([]);
  const [carregando, setCarregando] = useState(false);

  const [filtroDisciplina, setFiltroDisciplina] = useState('');
  const [filtroBanca, setFiltroBanca] = useState('');
  const [filtroOrigem, setFiltroOrigem] = useState('');

  const [respostasMarcadas, setRespostasMarcadas] = useState({});
  const [resultados, setResultados] = useState({});

  const estadoInicialForm = {
    codigo_externo: '',
    origem_tipo: 'OAB',
    banca: '',
    orgao_ou_exame: '',
    ano: 2026,
    disciplina: '',
    assunto_principal: '',
    enunciado: '',
    comando_questao: 'Correta',
    gabarito: 'A',
    altA: '', justA: '', leiA: '',
    altB: '', justB: '', leiB: '',
    altC: '', justC: '', leiC: '',
    altD: '', justD: '', leiD: '',
  };
  const [formCriar, setFormCriar] = useState(estadoInicialForm);
  const [formEditar, setFormEditar] = useState(null);

  const carregarQuestoes = async () => {
    setCarregando(true);
    try {
      const params = new URLSearchParams();
      if (filtroDisciplina) params.append('disciplina', filtroDisciplina);
      if (filtroBanca) params.append('banca', filtroBanca);
      if (filtroOrigem) params.append('origem_tipo', filtroOrigem);
      if (telaAtiva === 'lista') params.append('incluir_inativas', 'true');

      const response = await fetch(`${API_URL}/questoes?${params.toString()}`);
      const data = await response.json();
      setQuestoes(data.questoes || []);
    } catch (error) {
      alert('Não foi possível conectar ao servidor Python (http://localhost:8000). Verifique se o Uvicorn está ativo.');
    } finally {
      setCarregando(false);
    }
  };

  useEffect(() => {
    if (telaAtiva === 'lista' || telaAtiva === 'simulado') {
      carregarQuestoes();
    }
  }, [telaAtiva]);

  const abrirTelaEdicao = async (idQuestao) => {
    try {
      const res = await fetch(`${API_URL}/questoes/${idQuestao}`);
      if (!res.ok) throw new Error('Erro ao carregar questão');
      const q = await res.json();

      const mapaAlts = {};
      let letraGab = 'A';
      (q.alternativas || []).forEach((a) => {
        mapaAlts[a.letra_ou_ordem] = a;
        if (a.is_gabarito_oficial === 1) letraGab = a.letra_ou_ordem;
      });

      setFormEditar({
        id_questao: q.id_questao,
        codigo_externo: q.codigo_externo,
        origem_tipo: q.origem_tipo,
        banca: q.banca,
        orgao_ou_exame: q.orgao_ou_exame || '',
        ano: q.ano,
        disciplina: q.disciplina,
        assunto_principal: q.assunto_principal,
        enunciado: q.enunciado,
        comando_questao: q.comando_questao,
        status_validade: q.status_validade || 'Valida',
        gabarito: letraGab,
        altA: mapaAlts.A?.texto_afirmativa || '',
        justA: mapaAlts.A?.justificativa || '',
        leiA: mapaAlts.A?.base_legal || '',
        altB: mapaAlts.B?.texto_afirmativa || '',
        justB: mapaAlts.B?.justificativa || '',
        leiB: mapaAlts.B?.base_legal || '',
        altC: mapaAlts.C?.texto_afirmativa || '',
        justC: mapaAlts.C?.justificativa || '',
        leiC: mapaAlts.C?.base_legal || '',
        altD: mapaAlts.D?.texto_afirmativa || '',
        justD: mapaAlts.D?.justificativa || '',
        leiD: mapaAlts.D?.base_legal || '',
      });
      setTelaAtiva('editar');
    } catch (err) {
      alert('Erro ao abrir os dados para edição.');
    }
  };

  const handleCriar = async (e) => {
    e.preventDefault();
    const alternativas = ['A', 'B', 'C', 'D']
      .filter((l) => formCriar[`alt${l}`].trim() !== '')
      .map((l) => ({
        letra_ou_ordem: l,
        texto_afirmativa: formCriar[`alt${l}`],
        is_gabarito_oficial: formCriar.gabarito === l ? 1 : 0,
        justificativa: formCriar[`just${l}`],
        base_legal: formCriar[`lei${l}`],
      }));

    const payload = {
      codigo_externo: formCriar.codigo_externo,
      origem_tipo: formCriar.origem_tipo,
      banca: formCriar.banca,
      orgao_ou_exame: formCriar.orgao_ou_exame,
      ano: Number(formCriar.ano),
      disciplina: formCriar.disciplina,
      assunto_principal: formCriar.assunto_principal,
      enunciado: formCriar.enunciado,
      comando_questao: formCriar.comando_questao,
      alternativas,
    };

    const res = await fetch(`${API_URL}/questoes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (res.ok) {
      alert('✅ Questão cadastrada com sucesso!');
      setFormCriar(estadoInicialForm);
      setTelaAtiva('lista');
    } else {
      const err = await res.json();
      alert(`Erro ao salvar: ${err.detail}`);
    }
  };

  const handleAtualizar = async (e) => {
    e.preventDefault();
    const alternativas = ['A', 'B', 'C', 'D']
      .filter((l) => formEditar[`alt${l}`].trim() !== '')
      .map((l) => ({
        letra_ou_ordem: l,
        texto_afirmativa: formEditar[`alt${l}`],
        is_gabarito_oficial: formEditar.gabarito === l ? 1 : 0,
        justificativa: formEditar[`just${l}`],
        base_legal: formEditar[`lei${l}`],
      }));

    const payload = {
      codigo_externo: formEditar.codigo_externo,
      origem_tipo: formEditar.origem_tipo,
      banca: formEditar.banca,
      orgao_ou_exame: formEditar.orgao_ou_exame,
      ano: Number(formEditar.ano),
      disciplina: formEditar.disciplina,
      assunto_principal: formEditar.assunto_principal,
      enunciado: formEditar.enunciado,
      comando_questao: formEditar.comando_questao,
      status_validade: formEditar.status_validade,
      alternativas,
    };

    const res = await fetch(`${API_URL}/questoes/${formEditar.id_questao}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (res.ok) {
      alert('✅ Questão atualizada com sucesso!');
      setFormEditar(null);
      setTelaAtiva('lista');
    } else {
      alert('Erro ao atualizar a questão.');
    }
  };

  const handleExcluir = async (idQuestao, codigo) => {
    if (!window.confirm(`Deseja realmente excluir a questão ${codigo}?`)) return;
    await fetch(`${API_URL}/questoes/${idQuestao}`, { method: 'DELETE' });
    carregarQuestoes();
  };

  const handleResponder = async (idQuestao) => {
    const letra = respostasMarcadas[idQuestao];
    if (!letra) {
      alert('Selecione uma alternativa antes de confirmar.');
      return;
    }
    const res = await fetch(`${API_URL}/questoes/${idQuestao}/responder`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ alternativa_marcada: letra }),
    });
    const data = await res.json();
    setResultados({ ...resultados, [idQuestao]: data });
  };

  return (
    <div style={styles.page}>
      {/* PARTE SUPERIOR: TELA PRINCIPAL E MENU DE NAVEGAÇÃO */}
      <header style={styles.topSection}>
        <div style={styles.topContainer}>
          <div style={styles.headerRow}>
            <div style={styles.titleGroup}>
              <h1 style={styles.appTitle}>⚖️ JurisQuest Pro</h1>
              <p style={styles.appSubtitle}>
                Plataforma Inteligente de Gestão e Simulados — Concursos, OAB &amp; Faculdade
              </p>
            </div>
            <div style={styles.statsBadge}>
              📚 {questoes.length} {questoes.length === 1 ? 'questão no banco' : 'questões no banco'}
            </div>
          </div>

          <nav style={styles.navBar}>
            <button
              style={styles.navBtn(telaAtiva === 'lista' || telaAtiva === 'editar')}
              onClick={() => setTelaAtiva('lista')}
            >
              📋 Lista de Questões
            </button>
            <button
              style={styles.navBtn(telaAtiva === 'simulado')}
              onClick={() => setTelaAtiva('simulado')}
            >
              🎯 Simulado
            </button>
            <button
              style={styles.navBtn(telaAtiva === 'adicionar')}
              onClick={() => setTelaAtiva('adicionar')}
            >
              ➕ Adicionar Questões
            </button>
          </nav>
        </div>
      </header>

      {/* PARTE INFERIOR: EXIBIÇÃO DINÂMICA DAS TELAS */}
      <main style={styles.bottomSection}>
        {/* TELA B: LISTA DE QUESTÕES (TABELA) */}
        {telaAtiva === 'lista' && (
          <div style={styles.card}>
            <div style={styles.sectionHeader}>
              <h2 style={styles.sectionTitle}>Acervo de Questões Cadastradas</h2>
              <button style={styles.btnPrimary} onClick={() => setTelaAtiva('adicionar')}>
                + Nova Questão
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr auto', gap: '12px', marginBottom: '20px' }}>
              <select
                style={styles.input}
                value={filtroOrigem}
                onChange={(e) => setFiltroOrigem(e.target.value)}
              >
                <option value="">Todas as Origens</option>
                <option value="OAB">OAB</option>
                <option value="Concurso">Concurso</option>
                <option value="Faculdade">Faculdade</option>
              </select>
              <input
                style={styles.input}
                placeholder="Filtrar por Banca (ex: FGV)..."
                value={filtroBanca}
                onChange={(e) => setFiltroBanca(e.target.value)}
              />
              <input
                style={styles.input}
                placeholder="Filtrar por Disciplina..."
                value={filtroDisciplina}
                onChange={(e) => setFiltroDisciplina(e.target.value)}
              />
              <button style={styles.btnPrimary} onClick={carregarQuestoes}>
                🔍 Buscar
              </button>
            </div>

            <div style={styles.tableWrapper}>
              <table style={styles.table}>
                <thead>
                  <tr>
                    <th style={styles.th}>Origem</th>
                    <th style={styles.th}>Banca</th>
                    <th style={styles.th}>Disciplina</th>
                    <th style={styles.th}>Assunto Principal</th>
                    <th style={styles.th}>Enunciado</th>
                    <th style={styles.th}>Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {carregando ? (
                    <tr>
                      <td colSpan="6" style={{ ...styles.td, textAlign: 'center', padding: '32px' }}>
                        Carregando questões...
                      </td>
                    </tr>
                  ) : questoes.length === 0 ? (
                    <tr>
                      <td colSpan="6" style={{ ...styles.td, textAlign: 'center', padding: '32px', color: '#64748b' }}>
                        Nenhuma questão encontrada. Clique em &quot;Adicionar Questões&quot; para cadastrar.
                      </td>
                    </tr>
                  ) : (
                    questoes.map((q) => (
                      <tr key={q.id_questao}>
                        <td style={styles.td}>
                          <span style={styles.badge(q.origem_tipo)}>{q.origem_tipo}</span>
                        </td>
                        <td style={{ ...styles.td, fontWeight: '600' }}>{q.banca}</td>
                        <td style={styles.td}>{q.disciplina}</td>
                        <td style={styles.td}>{q.assunto_principal}</td>
                        <td style={{ ...styles.td, maxWidth: '360px', color: '#475569' }}>
                          {q.enunciado.length > 110 ? `${q.enunciado.substring(0, 110)}...` : q.enunciado}
                        </td>
                        <td style={{ ...styles.td, whiteSpace: 'nowrap' }}>
                          <button style={styles.btnEdit} onClick={() => abrirTelaEdicao(q.id_questao)}>
                            ✏️ Edição
                          </button>
                          <button
                            style={styles.btnDelete}
                            onClick={() => handleExcluir(q.id_questao, q.codigo_externo)}
                          >
                            🗑️
                          </button>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* TELA D: SIMULADO (RESPONDER QUESTÕES) */}
        {telaAtiva === 'simulado' && (
          <div>
            <div style={styles.card}>
              <div style={styles.sectionHeader}>
                <h2 style={styles.sectionTitle}>🎯 Modo Simulado — Resolução de Questões</h2>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr auto', gap: '12px' }}>
                <select style={styles.input} value={filtroOrigem} onChange={(e) => setFiltroOrigem(e.target.value)}>
                  <option value="">Todas as Origens</option>
                  <option value="OAB">OAB</option>
                  <option value="Concurso">Concurso</option>
                  <option value="Faculdade">Faculdade</option>
                </select>
                <input style={styles.input} placeholder="Banca..." value={filtroBanca} onChange={(e) => setFiltroBanca(e.target.value)} />
                <input style={styles.input} placeholder="Disciplina..." value={filtroDisciplina} onChange={(e) => setFiltroDisciplina(e.target.value)} />
                <button style={styles.btnPrimary} onClick={carregarQuestoes}>Filtrar Caderno</button>
              </div>
            </div>

            {questoes.map((q, index) => {
              const res = resultados[q.id_questao];
              return (
                <div key={q.id_questao} style={styles.card}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <span style={{ backgroundColor: '#0f172a', color: '#fff', padding: '4px 10px', borderRadius: '6px', fontSize: '12px', fontWeight: '700' }}>
                        Questão #{index + 1} • {q.codigo_externo}
                      </span>
                      <span style={styles.badge(q.origem_tipo)}>{q.origem_tipo}</span>
                      <span style={{ fontSize: '13px', color: '#64748b', fontWeight: '600' }}>
                        {q.banca} ({q.ano}) • {q.disciplina}
                      </span>
                    </div>
                    <span style={{ fontSize: '12px', color: '#475569', backgroundColor: '#f1f5f9', padding: '4px 10px', borderRadius: '6px' }}>
                      Comando: <strong>{q.comando_questao}</strong>
                    </span>
                  </div>

                  <p style={{ fontSize: '15px', lineHeight: '1.6', color: '#1e293b', marginBottom: '18px' }}>
                    {q.enunciado}
                  </p>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginBottom: '18px' }}>
                    {q.alternativas.map((alt) => {
                      const selecionada = respostasMarcadas[q.id_questao] === alt.letra_ou_ordem;
                      return (
                        <label
                          key={alt.id_alternativa}
                          style={{
                            display: 'flex',
                            alignItems: 'flex-start',
                            gap: '10px',
                            padding: '12px 16px',
                            borderRadius: '8px',
                            border: selecionada ? '2px solid #1e3a8a' : '1px solid #cbd5e1',
                            backgroundColor: selecionada ? '#eff6ff' : '#ffffff',
                            cursor: 'pointer',
                            fontSize: '14px',
                          }}
                        >
                          <input
                            type="radio"
                            name={`simulado-${q.id_questao}`}
                            checked={selecionada}
                            onChange={() => setRespostasMarcadas({ ...respostasMarcadas, [q.id_questao]: alt.letra_ou_ordem })}
                            style={{ marginTop: '3px' }}
                          />
                          <span>
                            <strong>{alt.letra_ou_ordem})</strong> {alt.texto_afirmativa}
                          </span>
                        </label>
                      );
                    })}
                  </div>

                  <button style={styles.btnPrimary} onClick={() => handleResponder(q.id_questao)}>
                    ✔️ Confirmar Resposta
                  </button>

                  {res && (
                    <div
                      style={{
                        marginTop: '20px',
                        padding: '16px',
                        borderRadius: '8px',
                        backgroundColor: res.acertou ? '#f0fdf4' : '#fef2f2',
                        border: res.acertou ? '1px solid #bbf7d0' : '1px solid #fecaca',
                      }}
                    >
                      <div style={{ fontSize: '16px', fontWeight: '700', color: res.acertou ? '#166534' : '#991b1b', marginBottom: '10px' }}>
                        {res.acertou
                          ? '✅ Excelente! Resposta Correta.'
                          : `❌ Resposta Incorreta. O gabarito oficial é a letra ${res.gabarito_oficial}.`}
                      </div>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                        {res.detalhes_alternativas.map((det) => (
                          <div key={det.letra} style={{ fontSize: '13.5px', color: '#334155' }}>
                            {det.correta ? '🟢' : '🔴'} <strong>{det.letra})</strong> {det.justificativa || 'Sem justificativa cadastrada.'}{' '}
                            {det.base_legal && <span style={{ color: '#1e3a8a', fontWeight: '600' }}>[{det.base_legal}]</span>}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* TELA C: ADICIONAR QUESTÕES (CREATE) */}
        {telaAtiva === 'adicionar' && (
          <div style={styles.card}>
            <div style={styles.sectionHeader}>
              <h2 style={styles.sectionTitle}>➕ Cadastrar Nova Questão</h2>
              <button style={styles.btnSecondary} onClick={() => setTelaAtiva('lista')}>
                Cancelar e Voltar
              </button>
            </div>

            <form onSubmit={handleCriar} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
                <div>
                  <label style={styles.label}>Código Único *</label>
                  <input required style={styles.input} placeholder="Ex: OAB-42-01" value={formCriar.codigo_externo} onChange={(e) => setFormCriar({ ...formCriar, codigo_externo: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Origem *</label>
                  <select style={styles.input} value={formCriar.origem_tipo} onChange={(e) => setFormCriar({ ...formCriar, origem_tipo: e.target.value })}>
                    <option value="OAB">OAB</option>
                    <option value="Concurso">Concurso</option>
                    <option value="Faculdade">Faculdade</option>
                  </select>
                </div>
                <div>
                  <label style={styles.label}>Banca *</label>
                  <input required style={styles.input} placeholder="Ex: FGV, Cebraspe" value={formCriar.banca} onChange={(e) => setFormCriar({ ...formCriar, banca: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Ano *</label>
                  <input required type="number" style={styles.input} value={formCriar.ano} onChange={(e) => setFormCriar({ ...formCriar, ano: e.target.value })} />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '12px' }}>
                <div>
                  <label style={styles.label}>Disciplina *</label>
                  <input required style={styles.input} placeholder="Ex: Direito Penal" value={formCriar.disciplina} onChange={(e) => setFormCriar({ ...formCriar, disciplina: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Assunto Principal *</label>
                  <input required style={styles.input} placeholder="Ex: Teoria do Crime" value={formCriar.assunto_principal} onChange={(e) => setFormCriar({ ...formCriar, assunto_principal: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Comando *</label>
                  <select style={styles.input} value={formCriar.comando_questao} onChange={(e) => setFormCriar({ ...formCriar, comando_questao: e.target.value })}>
                    <option value="Correta">Assinale a Correta</option>
                    <option value="Incorreta">Assinale a Incorreta</option>
                    <option value="Julgue">Julgue o Item</option>
                  </select>
                </div>
              </div>

              <div>
                <label style={styles.label}>Enunciado Completo *</label>
                <textarea required rows={4} style={styles.input} placeholder="Digite o texto ou caso prático da questão..." value={formCriar.enunciado} onChange={(e) => setFormCriar({ ...formCriar, enunciado: e.target.value })} />
              </div>

              <div style={{ backgroundColor: '#f8fafc', padding: '16px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <strong>Alternativas e Fundamentação</strong>
                  <div>
                    <label style={{ fontSize: '13px', fontWeight: '600', marginRight: '8px' }}>Gabarito Oficial:</label>
                    <select style={{ ...styles.input, width: '80px', display: 'inline-block' }} value={formCriar.gabarito} onChange={(e) => setFormCriar({ ...formCriar, gabarito: e.target.value })}>
                      <option value="A">A</option>
                      <option value="B">B</option>
                      <option value="C">C</option>
                      <option value="D">D</option>
                    </select>
                  </div>
                </div>

                {['A', 'B', 'C', 'D'].map((letra) => (
                  <div key={letra} style={{ backgroundColor: '#fff', padding: '12px', borderRadius: '8px', border: '1px solid #cbd5e1', marginBottom: '10px' }}>
                    <div style={{ fontWeight: '700', marginBottom: '6px', color: formCriar.gabarito === letra ? '#166534' : '#334155' }}>
                      Alternativa {letra} {formCriar.gabarito === letra && '✅ (Gabarito)'}
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '2fr 2fr 1fr', gap: '8px' }}>
                      <input style={styles.input} placeholder={`Texto da alternativa ${letra}`} value={formCriar[`alt${letra}`]} onChange={(e) => setFormCriar({ ...formCriar, [`alt${letra}`]: e.target.value })} />
                      <input style={styles.input} placeholder="Justificativa fundamentada..." value={formCriar[`just${letra}`]} onChange={(e) => setFormCriar({ ...formCriar, [`just${letra}`]: e.target.value })} />
                      <input style={styles.input} placeholder="Artigo / Súmula" value={formCriar[`lei${letra}`]} onChange={(e) => setFormCriar({ ...formCriar, [`lei${letra}`]: e.target.value })} />
                    </div>
                  </div>
                ))}
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button type="button" style={styles.btnSecondary} onClick={() => setTelaAtiva('lista')}>Cancelar</button>
                <button type="submit" style={styles.btnPrimary}>💾 Salvar Questão no Banco</button>
              </div>
            </form>
          </div>
        )}

        {/* TELA E: EDIÇÃO DE QUESTÃO (UPDATE) */}
        {telaAtiva === 'editar' && formEditar && (
          <div style={styles.card}>
            <div style={styles.sectionHeader}>
              <h2 style={styles.sectionTitle}>✏️ Editar Questão — {formEditar.codigo_externo}</h2>
              <button style={styles.btnSecondary} onClick={() => setTelaAtiva('lista')}>
                Voltar para Lista
              </button>
            </div>

            <form onSubmit={handleAtualizar} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
                <div>
                  <label style={styles.label}>Código Único</label>
                  <input required style={styles.input} value={formEditar.codigo_externo} onChange={(e) => setFormEditar({ ...formEditar, codigo_externo: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Origem</label>
                  <select style={styles.input} value={formEditar.origem_tipo} onChange={(e) => setFormEditar({ ...formEditar, origem_tipo: e.target.value })}>
                    <option value="OAB">OAB</option>
                    <option value="Concurso">Concurso</option>
                    <option value="Faculdade">Faculdade</option>
                  </select>
                </div>
                <div>
                  <label style={styles.label}>Banca</label>
                  <input required style={styles.input} value={formEditar.banca} onChange={(e) => setFormEditar({ ...formEditar, banca: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Status de Validade</label>
                  <select style={styles.input} value={formEditar.status_validade} onChange={(e) => setFormEditar({ ...formEditar, status_validade: e.target.value })}>
                    <option value="Valida">Válida</option>
                    <option value="Desatualizada">Desatualizada</option>
                    <option value="Anulada">Anulada</option>
                  </select>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '12px' }}>
                <div>
                  <label style={styles.label}>Disciplina</label>
                  <input required style={styles.input} value={formEditar.disciplina} onChange={(e) => setFormEditar({ ...formEditar, disciplina: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Assunto Principal</label>
                  <input required style={styles.input} value={formEditar.assunto_principal} onChange={(e) => setFormEditar({ ...formEditar, assunto_principal: e.target.value })} />
                </div>
                <div>
                  <label style={styles.label}>Ano</label>
                  <input required type="number" style={styles.input} value={formEditar.ano} onChange={(e) => setFormEditar({ ...formEditar, ano: e.target.value })} />
                </div>
              </div>

              <div>
                <label style={styles.label}>Enunciado</label>
                <textarea required rows={4} style={styles.input} value={formEditar.enunciado} onChange={(e) => setFormEditar({ ...formEditar, enunciado: e.target.value })} />
              </div>

              <div style={{ backgroundColor: '#f8fafc', padding: '16px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <strong>Editar Alternativas e Gabarito</strong>
                  <div>
                    <label style={{ fontSize: '13px', fontWeight: '600', marginRight: '8px' }}>Gabarito Oficial:</label>
                    <select style={{ ...styles.input, width: '80px', display: 'inline-block' }} value={formEditar.gabarito} onChange={(e) => setFormEditar({ ...formEditar, gabarito: e.target.value })}>
                      <option value="A">A</option>
                      <option value="B">B</option>
                      <option value="C">C</option>
                      <option value="D">D</option>
                    </select>
                  </div>
                </div>

                {['A', 'B', 'C', 'D'].map((letra) => (
                  <div key={letra} style={{ backgroundColor: '#fff', padding: '12px', borderRadius: '8px', border: '1px solid #cbd5e1', marginBottom: '10px' }}>
                    <div style={{ fontWeight: '700', marginBottom: '6px', color: formEditar.gabarito === letra ? '#166534' : '#334155' }}>
                      Alternativa {letra} {formEditar.gabarito === letra && '✅ (Gabarito)'}
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '2fr 2fr 1fr', gap: '8px' }}>
                      <input style={styles.input} placeholder={`Texto da alternativa ${letra}`} value={formEditar[`alt${letra}`]} onChange={(e) => setFormEditar({ ...formEditar, [`alt${letra}`]: e.target.value })} />
                      <input style={styles.input} placeholder="Justificativa..." value={formEditar[`just${letra}`]} onChange={(e) => setFormEditar({ ...formEditar, [`just${letra}`]: e.target.value })} />
                      <input style={styles.input} placeholder="Base Legal" value={formEditar[`lei${letra}`]} onChange={(e) => setFormEditar({ ...formEditar, [`lei${letra}`]: e.target.value })} />
                    </div>
                  </div>
                ))}
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button type="button" style={styles.btnSecondary} onClick={() => setTelaAtiva('lista')}>Cancelar</button>
                <button type="submit" style={styles.btnPrimary}>💾 Salvar Alterações</button>
              </div>
            </form>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
