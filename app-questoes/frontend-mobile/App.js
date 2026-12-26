import React, { useState, useEffect } from 'react';
import {
  StyleSheet, Text, View, ScrollView, TouchableOpacity,
  ActivityIndicator, Alert, StatusBar, TextInput, Platform, Modal
} from 'react-native';

const API_URL = 'https://cached-omaha-highways-geek.trycloudflare.com';

const OPCOES_ORIGEM = [
  { label: 'Todas as origens', val: '' },
  { label: 'OAB', val: 'OAB' },
  { label: 'Concurso', val: 'Concurso' },
  { label: 'Faculdade', val: 'Faculdade' }
];

export default function App() {
  const [abaAtiva, setAbaAtiva] = useState('simulado');
  const [questoes, setQuestoes] = useState([]);
  const [estatisticas, setEstatisticas] = useState(null);
  const [carregando, setCarregando] = useState(false);
  const [filtroAplicado, setFiltroAplicado] = useState(false);
  const [respostasMarcadas, setRespostasMarcadas] = useState({});
  const [resultados, setResultados] = useState({});

  const [filtroOrigem, setFiltroOrigem] = useState('');
  const [filtroDisciplina, setFiltroDisciplina] = useState('');
  const [filtroBanca, setFiltroBanca] = useState('');
  const [mostrarFiltros, setMostrarFiltros] = useState(true);
  const [modalOrigemVisivel, setModalOrigemVisivel] = useState(false);

  const labelOrigemAtual =
    OPCOES_ORIGEM.find((item) => item.val === filtroOrigem)?.label || 'Todas as origens';

  const carregarEstatisticas = async () => {
    try {
      const resEst = await fetch(`${API_URL}/simulado/estatisticas`);
      const dataEst = await resEst.json();
      setEstatisticas(dataEst);
    } catch (error) {
      // Falha silenciosa no carregamento inicial das estatísticas
    }
  };

  const carregarDados = async (origem = filtroOrigem, disciplina = filtroDisciplina, banca = filtroBanca) => {
    setCarregando(true);
    try {
      const params = new URLSearchParams();
      if (origem) params.append('origem_tipo', origem);
      if (disciplina.trim()) params.append('disciplina', disciplina.trim());
      if (banca.trim()) params.append('banca', banca.trim());

      const queryString = params.toString();
      const urlQuestoes = queryString ? `${API_URL}/questoes?${queryString}` : `${API_URL}/questoes`;

      const [resQ, resEst] = await Promise.all([
        fetch(urlQuestoes),
        fetch(`${API_URL}/simulado/estatisticas`)
      ]);

      const dataQ = await resQ.json();
      const dataEst = await resEst.json();

      setQuestoes(dataQ.questoes || []);
      setEstatisticas(dataEst);
    } catch (error) {
      Alert.alert(
        'Erro de Conexão',
        'Não foi possível conectar ao Backend. Verifique se o Uvicorn e o script iniciar_tunel.py estão ativos.'
      );
    } finally {
      setCarregando(false);
    }
  };

  // No início, carrega apenas as estatísticas (questões só após clicar em "Aplicar Filtros")
  useEffect(() => {
    carregarEstatisticas();
  }, []);

  const aplicarFiltros = () => {
    setFiltroAplicado(true);
    carregarDados(filtroOrigem, filtroDisciplina, filtroBanca);
  };

  const limparFiltros = () => {
    setFiltroOrigem('');
    setFiltroDisciplina('');
    setFiltroBanca('');
    setQuestoes([]);
    setRespostasMarcadas({});
    setResultados({});
    setFiltroAplicado(false);
  };

  const selecionarOrigem = (novaOrigem) => {
    setFiltroOrigem(novaOrigem);
    setModalOrigemVisivel(false);
  };

  const responderQuestao = async (idQuestao) => {
    const letra = respostasMarcadas[idQuestao];
    if (!letra) {
      Alert.alert('Atenção', 'Selecione uma alternativa antes de confirmar.');
      return;
    }

    try {
      const response = await fetch(`${API_URL}/questoes/${idQuestao}/responder`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ alternativa_marcada: letra }),
      });
      const data = await response.json();

      if (!response.ok) {
        Alert.alert('Aviso', data.detail || 'Erro ao processar resposta.');
        return;
      }

      setResultados({ ...resultados, [idQuestao]: data });

      const resEst = await fetch(`${API_URL}/simulado/estatisticas`);
      setEstatisticas(await resEst.json());
    } catch (error) {
      Alert.alert('Erro', 'Falha ao enviar resposta para o servidor.');
    }
  };

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#0f172a" />

      <View style={styles.header}>
        <Text style={styles.headerTitle}>⚖️ JurisQuest Mobile</Text>
        <Text style={styles.headerSubtitle}>Simulados OAB, Concursos & Faculdade</Text>

        <View style={styles.tabBar}>
          <TouchableOpacity
            style={[styles.tabBtn, abaAtiva === 'simulado' && styles.tabBtnActive]}
            onPress={() => setAbaAtiva('simulado')}
          >
            <Text style={[styles.tabText, abaAtiva === 'simulado' && styles.tabTextActive]}>
              🎯 Simulado {filtroAplicado ? `(${questoes.length})` : ''}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.tabBtn, abaAtiva === 'estatisticas' && styles.tabBtnActive]}
            onPress={() => setAbaAtiva('estatisticas')}
          >
            <Text style={[styles.tabText, abaAtiva === 'estatisticas' && styles.tabTextActive]}>
              📊 Desempenho
            </Text>
          </TouchableOpacity>
        </View>
      </View>

      {abaAtiva === 'simulado' ? (
        <ScrollView style={styles.content} contentContainerStyle={{ paddingBottom: 35 }}>
          <View style={styles.filterCard}>
            <TouchableOpacity
              style={styles.filterHeader}
              onPress={() => setMostrarFiltros(!mostrarFiltros)}
            >
              <Text style={styles.filterTitle}>🔍 Filtrar Questões</Text>
              <Text style={styles.filterToggle}>{mostrarFiltros ? '▲ Ocultar' : '▼ Exibir'}</Text>
            </TouchableOpacity>

            {mostrarFiltros && (
              <View style={styles.filterBody}>
                <Text style={styles.filterLabel}>Origem:</Text>
                <TouchableOpacity
                  style={styles.selectBox}
                  onPress={() => setModalOrigemVisivel(true)}
                >
                  <Text style={styles.selectBoxText}>{labelOrigemAtual}</Text>
                  <Text style={styles.selectArrow}>▼</Text>
                </TouchableOpacity>

                <View style={styles.inputRow}>
                  <TextInput
                    style={[styles.input, { flex: 1 }]}
                    placeholder="Disciplina (ex: Penal)"
                    placeholderTextColor="#94a3b8"
                    value={filtroDisciplina}
                    onChangeText={setFiltroDisciplina}
                  />
                  <TextInput
                    style={[styles.input, { flex: 1 }]}
                    placeholder="Banca (ex: FGV)"
                    placeholderTextColor="#94a3b8"
                    value={filtroBanca}
                    onChangeText={setFiltroBanca}
                  />
                </View>

                <View style={styles.filterActionRow}>
                  <TouchableOpacity style={styles.btnFilterApply} onPress={aplicarFiltros}>
                    <Text style={styles.btnFilterApplyText}>Aplicar Filtros</Text>
                  </TouchableOpacity>
                  <TouchableOpacity style={styles.btnFilterClear} onPress={limparFiltros}>
                    <Text style={styles.btnFilterClearText}>Limpar</Text>
                  </TouchableOpacity>
                </View>
              </View>
            )}
          </View>

          {carregando ? (
            <View style={styles.center}>
              <ActivityIndicator size="large" color="#1e3a8a" />
              <Text style={{ marginTop: 10, color: '#475569' }}>Carregando questões...</Text>
            </View>
          ) : !filtroAplicado ? (
            <View style={styles.emptyBox}>
              <Text style={styles.emptyText}>
                Selecione os filtros desejados acima e toque em "Aplicar Filtros" para exibir as questões.
              </Text>
            </View>
          ) : questoes.length === 0 ? (
            <View style={styles.emptyBox}>
              <Text style={styles.emptyText}>Nenhuma questão encontrada para os filtros selecionados.</Text>
              <TouchableOpacity style={[styles.btnFilterApply, { marginTop: 12 }]} onPress={limparFiltros}>
                <Text style={styles.btnFilterApplyText}>Limpar Filtros</Text>
              </TouchableOpacity>
            </View>
          ) : (
            questoes.map((q, index) => {
              const res = resultados[q.id_questao];
              return (
                <View key={q.id_questao} style={styles.card}>
                  <View style={styles.badgeRow}>
                    <Text style={styles.badgeOrigin}>{q.origem_tipo}</Text>
                    <Text style={styles.badgeInfo}>{q.banca} • {q.ano} • {q.disciplina}</Text>
                  </View>

                  <Text style={styles.enunciado}>{index + 1}. {q.enunciado}</Text>

                  {q.alternativas.map((alt) => {
                    const selecionada = respostasMarcadas[q.id_questao] === alt.letra_ou_ordem;
                    return (
                      <TouchableOpacity
                        key={alt.id_alternativa}
                        style={[styles.altBtn, selecionada && styles.altBtnSelected]}
                        onPress={() => setRespostasMarcadas({ ...respostasMarcadas, [q.id_questao]: alt.letra_ou_ordem })}
                      >
                        <Text style={[styles.altLetter, selecionada && styles.altTextSelected]}>
                          {alt.letra_ou_ordem})
                        </Text>
                        <Text style={[styles.altText, selecionada && styles.altTextSelected]}>
                          {alt.texto_afirmativa}
                        </Text>
                      </TouchableOpacity>
                    );
                  })}

                  <TouchableOpacity
                    style={styles.confirmBtn}
                    onPress={() => responderQuestao(q.id_questao)}
                  >
                    <Text style={styles.confirmBtnText}>✔️ Confirmar Resposta</Text>
                  </TouchableOpacity>

                  {res && (
                    <View style={[styles.feedbackBox, res.acertou ? styles.feedbackSuccess : styles.feedbackError]}>
                      <Text style={[styles.feedbackTitle, { color: res.acertou ? '#166534' : '#991b1b' }]}>
                        {res.acertou ? '✅ Resposta Correta!' : `❌ Incorreta! Gabarito: ${res.gabarito_oficial}`}
                      </Text>
                      {res.detalhes_alternativas.map((det) => (
                        <Text key={det.letra} style={styles.justificativaText}>
                          {det.correta ? '🟢' : '🔴'} <Text style={{ fontWeight: 'bold' }}>{det.letra})</Text> {det.justificativa || 'Sem comentário.'} {det.base_legal ? `[${det.base_legal}]` : ''}
                        </Text>
                      ))}
                    </View>
                  )}
                </View>
              );
            })
          )}
        </ScrollView>
      ) : (
        <View style={styles.content}>
          <View style={styles.card}>
            <Text style={styles.statsHeader}>📊 Resumo de Rendimento</Text>
            {estatisticas && (
              <View style={styles.statsGrid}>
                <View style={styles.statBox}>
                  <Text style={styles.statNumber}>{estatisticas.total_respondidas}</Text>
                  <Text style={styles.statLabel}>Respondidas</Text>
                </View>
                <View style={styles.statBox}>
                  <Text style={[styles.statNumber, { color: '#16a34a' }]}>{estatisticas.acertos}</Text>
                  <Text style={styles.statLabel}>Acertos</Text>
                </View>
                <View style={styles.statBox}>
                  <Text style={[styles.statNumber, { color: '#1e3a8a' }]}>{estatisticas.percentual_acerto}%</Text>
                  <Text style={styles.statLabel}>Aproveitamento</Text>
                </View>
              </View>
            )}
            <TouchableOpacity style={[styles.confirmBtn, { marginTop: 20 }]} onPress={carregarEstatisticas}>
              <Text style={styles.confirmBtnText}>🔄 Atualizar Dados</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Modal da Caixa de Seleção de Origem */}
      <Modal
        visible={modalOrigemVisivel}
        transparent
        animationType="fade"
        onRequestClose={() => setModalOrigemVisivel(false)}
      >
        <TouchableOpacity
          style={styles.modalOverlay}
          activeOpacity={1}
          onPress={() => setModalOrigemVisivel(false)}
        >
          <View style={styles.modalContent}>
            <Text style={styles.modalTitle}>Selecione a Origem</Text>
            {OPCOES_ORIGEM.map((item) => {
              const ativo = filtroOrigem === item.val;
              return (
                <TouchableOpacity
                  key={item.label}
                  style={[styles.modalOption, ativo && styles.modalOptionActive]}
                  onPress={() => selecionarOrigem(item.val)}
                >
                  <Text style={[styles.modalOptionText, ativo && styles.modalOptionTextActive]}>
                    {ativo ? '✔️ ' : ''}{item.label}
                  </Text>
                </TouchableOpacity>
              );
            })}
            <TouchableOpacity
              style={styles.modalCloseBtn}
              onPress={() => setModalOrigemVisivel(false)}
            >
              <Text style={styles.modalCloseBtnText}>Cancelar</Text>
            </TouchableOpacity>
          </View>
        </TouchableOpacity>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f1f5f9',
    paddingTop: Platform.OS === 'android' ? StatusBar.currentHeight : 44,
  },
  center: { paddingVertical: 40, justifyContent: 'center', alignItems: 'center' },
  header: { backgroundColor: '#0f172a', paddingTop: 14, paddingHorizontal: 16 },
  headerTitle: { color: '#fff', fontSize: 22, fontWeight: 'bold' },
  headerSubtitle: { color: '#cbd5e1', fontSize: 13, marginTop: 2, marginBottom: 14 },
  tabBar: { flexDirection: 'row', gap: 8 },
  tabBtn: { paddingVertical: 10, paddingHorizontal: 16, borderTopLeftRadius: 8, borderTopRightRadius: 8 },
  tabBtnActive: { backgroundColor: '#f1f5f9' },
  tabText: { color: '#cbd5e1', fontWeight: '600', fontSize: 14 },
  tabTextActive: { color: '#0f172a' },
  content: { flex: 1, padding: 14 },

  filterCard: { backgroundColor: '#fff', borderRadius: 12, padding: 12, marginBottom: 14, elevation: 2 },
  filterHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  filterTitle: { fontSize: 15, fontWeight: 'bold', color: '#0f172a' },
  filterToggle: { fontSize: 12, color: '#1e3a8a', fontWeight: '600' },
  filterBody: { marginTop: 10, borderTopWidth: 1, borderTopColor: '#e2e8f0', paddingTop: 10 },
  filterLabel: { fontSize: 12, fontWeight: '600', color: '#475569', marginBottom: 6 },

  selectBox: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#f8fafc',
    borderWidth: 1,
    borderColor: '#cbd5e1',
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    marginBottom: 10,
  },
  selectBoxText: { fontSize: 13, color: '#0f172a', fontWeight: '500' },
  selectArrow: { fontSize: 12, color: '#64748b' },

  inputRow: { flexDirection: 'row', gap: 8, marginBottom: 10 },
  input: { backgroundColor: '#f8fafc', borderWidth: 1, borderColor: '#cbd5e1', borderRadius: 8, paddingHorizontal: 10, paddingVertical: 8, fontSize: 13, color: '#0f172a' },
  filterActionRow: { flexDirection: 'row', gap: 8 },
  btnFilterApply: { flex: 2, backgroundColor: '#0f172a', paddingVertical: 9, borderRadius: 8, alignItems: 'center' },
  btnFilterApplyText: { color: '#fff', fontWeight: 'bold', fontSize: 13 },
  btnFilterClear: { flex: 1, backgroundColor: '#e2e8f0', paddingVertical: 9, borderRadius: 8, alignItems: 'center' },
  btnFilterClearText: { color: '#334155', fontWeight: '600', fontSize: 13 },

  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(15, 23, 42, 0.5)',
    justifyContent: 'center',
    padding: 24,
  },
  modalContent: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    elevation: 5,
  },
  modalTitle: { fontSize: 16, fontWeight: 'bold', color: '#0f172a', marginBottom: 12 },
  modalOption: {
    paddingVertical: 12,
    paddingHorizontal: 12,
    borderRadius: 8,
    marginBottom: 6,
    backgroundColor: '#f8fafc',
  },
  modalOptionActive: {
    backgroundColor: '#eff6ff',
    borderWidth: 1,
    borderColor: '#1e3a8a',
  },
  modalOptionText: { fontSize: 14, color: '#334155', fontWeight: '500' },
  modalOptionTextActive: { color: '#1e3a8a', fontWeight: 'bold' },
  modalCloseBtn: { marginTop: 8, paddingVertical: 10, alignItems: 'center' },
  modalCloseBtnText: { color: '#64748b', fontWeight: '600', fontSize: 14 },

  emptyBox: { backgroundColor: '#fff', padding: 24, borderRadius: 12, alignItems: 'center' },
  emptyText: { color: '#64748b', textAlign: 'center', fontSize: 14 },

  card: { backgroundColor: '#fff', borderRadius: 12, padding: 16, marginBottom: 16, elevation: 2 },
  badgeRow: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 10, flexWrap: 'wrap' },
  badgeOrigin: { backgroundColor: '#dbeafe', color: '#1e40af', paddingHorizontal: 8, paddingVertical: 3, borderRadius: 12, fontSize: 12, fontWeight: 'bold' },
  badgeInfo: { color: '#64748b', fontSize: 12, fontWeight: '600' },
  enunciado: { fontSize: 15, lineHeight: 22, color: '#1e293b', marginBottom: 14 },
  altBtn: { flexDirection: 'row', padding: 12, borderRadius: 8, borderWidth: 1, borderColor: '#cbd5e1', marginBottom: 8, gap: 8 },
  altBtnSelected: { borderColor: '#1e3a8a', backgroundColor: '#eff6ff', borderWidth: 2 },
  altLetter: { fontWeight: 'bold', color: '#334155', fontSize: 14 },
  altText: { flex: 1, color: '#334155', fontSize: 14, lineHeight: 20 },
  altTextSelected: { color: '#1e3a8a', fontWeight: '600' },
  confirmBtn: { backgroundColor: '#1e3a8a', padding: 12, borderRadius: 8, alignItems: 'center', marginTop: 6 },
  confirmBtnText: { color: '#fff', fontWeight: 'bold', fontSize: 14 },
  feedbackBox: { marginTop: 14, padding: 12, borderRadius: 8, borderWidth: 1 },
  feedbackSuccess: { backgroundColor: '#f0fdf4', borderColor: '#bbf7d0' },
  feedbackError: { backgroundColor: '#fef2f2', borderColor: '#fecaca' },
  feedbackTitle: { fontWeight: 'bold', fontSize: 15, marginBottom: 8 },
  justificativaText: { fontSize: 13, color: '#334155', marginBottom: 4, lineHeight: 18 },
  statsHeader: { fontSize: 18, fontWeight: 'bold', color: '#0f172a', marginBottom: 16 },
  statsGrid: { flexDirection: 'row', justifyContent: 'space-between', gap: 8 },
  statBox: { flex: 1, backgroundColor: '#f8fafc', padding: 14, borderRadius: 8, alignItems: 'center', borderWidth: 1, borderColor: '#e2e8f0' },
  statNumber: { fontSize: 22, fontWeight: 'bold', color: '#0f172a' },
  statLabel: { fontSize: 12, color: '#64748b', marginTop: 4 },
});