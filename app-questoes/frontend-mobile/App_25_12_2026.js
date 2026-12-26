import React, { useState, useEffect } from 'react';
import {
  StyleSheet, Text, View, ScrollView, TouchableOpacity,
  ActivityIndicator, Alert, StatusBar
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

// SUBSTITUA PELO SEU ENDEREÇO IPv4 DO COMPUTADOR (comando ipconfig)
const API_URL = 'https://programmes-directly-explaining-labour.trycloudflare.com';
//const API_URL = 'http:// 172.20.10.2:8000'; // IP do Iphone
//const API_URL = 'https://filed-phi-amplifier-monetary.trycloudflare.com';

export default function App() {
  const [abaAtiva, setAbaAtiva] = useState('simulado'); // 'simulado' | 'estatisticas'
  const [questoes, setQuestoes] = useState([]);
  const [estatisticas, setEstatisticas] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [respostasMarcadas, setRespostasMarcadas] = useState({});
  const [resultados, setResultados] = useState({});

  const carregarDados = async () => {
    setCarregando(true);
    try {
      const [resQ, resEst] = await Promise.all([
        fetch(`${API_URL}/questoes`),
        fetch(`${API_URL}/simulado/estatisticas`)
      ]);
      const dataQ = await resQ.json();
      const dataEst = await resEst.json();
      setQuestoes(dataQ.questoes || []);
      setEstatisticas(dataEst);
    } catch (error) {
      Alert.alert(
        'Erro de Conexão',
        'Não foi possível conectar ao Backend. Verifique se o Uvicorn está rodando com --host 0.0.0.0 e se o IP está correto.'
      );
    } finally {
      setCarregando(false);
    }
  };

  useEffect(() => {
    carregarDados();
  }, []);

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
      setResultados({ ...resultados, [idQuestao]: data });
      const resEst = await fetch(`${API_URL}/simulado/estatisticas`);
      setEstatisticas(await resEst.json());
    } catch (error) {
      Alert.alert('Erro', 'Falha ao enviar resposta.');
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#0f172a" />

      <View style={styles.header}>
        <Text style={styles.headerTitle}>JurisQuest Mobile</Text>
        <Text style={styles.headerSubtitle}>Simulados OAB, Concursos & Faculdade</Text>

        <View style={styles.tabBar}>
          <TouchableOpacity
            style={[styles.tabBtn, abaAtiva === 'simulado' && styles.tabBtnActive]}
            onPress={() => setAbaAtiva('simulado')}
          >
            <Text style={[styles.tabText, abaAtiva === 'simulado' && styles.tabTextActive]}>
              Simulado ({questoes.length})
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.tabBtn, abaAtiva === 'estatisticas' && styles.tabBtnActive]}
            onPress={() => setAbaAtiva('estatisticas')}
          >
            <Text style={[styles.tabText, abaAtiva === 'estatisticas' && styles.tabTextActive]}>
              Desempenho
            </Text>
          </TouchableOpacity>
        </View>
      </View>

      {carregando ? (
        <View style={styles.center}>
          <ActivityIndicator size="large" color="#1e3a8a" />
          <Text style={{ marginTop: 10, color: '#475569' }}>Carregando questões da API...</Text>
        </View>
      ) : abaAtiva === 'simulado' ? (
        <ScrollView style={styles.content} contentContainerStyle={{ paddingBottom: 30 }}>
          {questoes.map((q, index) => {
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
                  <Text style={styles.confirmBtnText}>Confirmar Resposta</Text>
                </TouchableOpacity>

                {res && (
                  <View style={[styles.feedbackBox, res.acertou ? styles.feedbackSuccess : styles.feedbackError]}>
                    <Text style={[styles.feedbackTitle, { color: res.acertou ? '#166534' : '#991b1b' }]}>
                      {res.acertou ? 'Resposta Correta!' : `Incorreta! Gabarito: ${res.gabarito_oficial}`}
                    </Text>
                    {res.detalhes_alternativas.map((det) => (
                      <Text key={det.letra} style={styles.justificativaText}>
                        [{det.correta ? 'OK' : 'X'}] <Text style={{ fontWeight: 'bold' }}>{det.letra})</Text> {det.justificativa || 'Sem comentário.'} {det.base_legal ? `[${det.base_legal}]` : ''}
                      </Text>
                    ))}
                  </View>
                )}
              </View>
            );
          })}
        </ScrollView>
      ) : (
        <View style={styles.content}>
          <View style={styles.card}>
            <Text style={styles.statsHeader}>Resumo de Rendimento</Text>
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
            <TouchableOpacity style={[styles.confirmBtn, { marginTop: 20 }]} onPress={carregarDados}>
              <Text style={styles.confirmBtnText}>Atualizar Dados</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f1f5f9' },
  center: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  header: { backgroundColor: '#0f172a', paddingTop: 18, paddingHorizontal: 16 },
  headerTitle: { color: '#fff', fontSize: 22, fontWeight: 'bold' },
  headerSubtitle: { color: '#cbd5e1', fontSize: 13, marginTop: 2, marginBottom: 14 },
  tabBar: { flexDirection: 'row', gap: 8 },
  tabBtn: { paddingVertical: 10, paddingHorizontal: 16, borderTopLeftRadius: 8, borderTopRightRadius: 8 },
  tabBtnActive: { backgroundColor: '#f1f5f9' },
  tabText: { color: '#cbd5e1', fontWeight: '600', fontSize: 14 },
  tabTextActive: { color: '#0f172a' },
  content: { flex: 1, padding: 14 },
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
)};
