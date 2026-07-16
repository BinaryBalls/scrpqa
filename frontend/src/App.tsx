import { useState } from 'react';
import axios from 'axios';
import { QueryResponse } from './types';
import { QueryPanel } from './components/QueryPanel';
import { VerseCard } from './components/VerseCard';
import { ConfidenceBar } from './components/ConfidenceBar';
import { DiagnosticsPanel } from './components/DiagnosticsPanel';
import LoginPage from './LoginPage';
import Dashboard from './Dashboard';
import Recommendations from './Recommendations';
import { HighlightedText } from './Glossary';
import DidYouKnow from './DidYouKnow';
import P5Loader from './P5Loader';

interface GoogleUser {
  name: string;
  email: string;
  picture: string;
  given_name: string;
}

type AppView = 'login' | 'dashboard' | 'app';

export default function App() {
  const [view, setView] = useState<AppView>('login');
  const [user, setUser] = useState<GoogleUser | null>(null);
  const [queryHistory, setQueryHistory] = useState<QueryResponse[]>([]);
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showVerses, setShowVerses] = useState(true);
  const [simpleMode, setSimpleMode] = useState(false);

  const handleLogin = (googleUser: GoogleUser) => {
    setUser(googleUser);
    setView('dashboard');
  };

  const handleLogout = () => {
    setUser(null);
    setView('login');
    setQueryHistory([]);
    setResult(null);
    const w = window as any;
    if (w.google?.accounts?.id) {
      w.google.accounts.id.disableAutoSelect();
    }
  };

  const handleQuery = async (query: string, topK: number, useArr: boolean) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await axios.post<QueryResponse>('/query', {
        query,
        top_k: topK,
        use_arr: useArr,
      });
      setResult(res.data);
      setQueryHistory(prev => [...prev, res.data]);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || 'Request failed');
    } finally {
      setLoading(false);
    }
  };

  if (view === 'login') return <LoginPage onLogin={handleLogin} />;
  if (view === 'dashboard') return (
    <Dashboard user={user!} onEnterApp={() => setView('app')} onLogout={handleLogout} queryHistory={queryHistory} />
  );

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #0d0d1a 0%, #1a1a2e 50%, #0d0d1a 100%)',
      color: '#e0e0f0',
      fontFamily: "'Inter', system-ui, -apple-system, sans-serif",
      padding: '40px 20px',
    }}>
      <style>{`@keyframes fadeIn { from{opacity:0} to{opacity:1} }`}</style>
      <div style={{ maxWidth: '860px', margin: '0 auto' }}>

        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: '40px' }}>
          <div style={{ fontSize: '28px', marginBottom: '8px' }}>🕉</div>
          <h1 style={{
            margin: '0 0 8px 0', fontSize: '28px', fontWeight: '800',
            background: 'linear-gradient(90deg, #d4a843, #e8c875)',
            WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
            letterSpacing: '-0.5px',
          }}>SCRPQA</h1>
          <p style={{ color: '#6060a0', margin: 0, fontSize: '14px' }}>
            Sanskrit Compound Resolver & Philosophical QA · Bhagavad Gita
          </p>
        </div>

        {/* User bar */}
        {user && (
          <div style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '10px', marginBottom: '24px', flexWrap: 'wrap' }}>
            <img src={user.picture} alt={user.name} style={{ width: '28px', height: '28px', borderRadius: '50%', border: '1px solid rgba(212,168,67,0.4)' }} />
            <span style={{ fontSize: '13px', color: 'rgba(212,168,67,0.7)' }}>{user.name}</span>

            {/* Simple mode toggle */}
            <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer', fontSize: '12px', color: simpleMode ? '#d4a843' : 'rgba(150,150,200,0.5)' }}>
              <div
                onClick={() => setSimpleMode(v => !v)}
                style={{
                  width: '36px', height: '20px', borderRadius: '10px',
                  background: simpleMode ? 'rgba(212,168,67,0.3)' : 'rgba(100,100,150,0.2)',
                  border: `1px solid ${simpleMode ? 'rgba(212,168,67,0.5)' : 'rgba(100,100,150,0.3)'}`,
                  position: 'relative', cursor: 'pointer', transition: 'all 0.2s',
                }}
              >
                <div style={{
                  position: 'absolute', top: '2px',
                  left: simpleMode ? '17px' : '2px',
                  width: '14px', height: '14px', borderRadius: '50%',
                  background: simpleMode ? '#d4a843' : 'rgba(150,150,200,0.5)',
                  transition: 'left 0.2s',
                }} />
              </div>
              Simple Mode
            </label>

            <button onClick={() => setView('dashboard')} style={{ background: 'transparent', border: '1px solid rgba(212,168,67,0.2)', color: 'rgba(212,168,67,0.5)', padding: '4px 12px', borderRadius: '14px', fontSize: '11px', cursor: 'pointer', fontFamily: 'inherit' }}>
              Dashboard
            </button>
            <button onClick={handleLogout} style={{ background: 'transparent', border: '1px solid rgba(100,100,150,0.3)', color: 'rgba(150,150,200,0.5)', padding: '4px 12px', borderRadius: '14px', fontSize: '11px', cursor: 'pointer', fontFamily: 'inherit' }}>
              Sign out
            </button>
          </div>
        )}

        {/* Simple mode banner */}
        {simpleMode && (
          <div style={{
            background: 'rgba(212,168,67,0.08)', border: '1px solid rgba(212,168,67,0.2)',
            borderRadius: '8px', padding: '10px 16px', marginBottom: '20px',
            display: 'flex', alignItems: 'center', gap: '8px',
            fontSize: '13px', color: 'rgba(212,168,67,0.7)',
          }}>
            <span>💡</span>
            <span>Simple Mode is on — Sanskrit hidden, hover over <span style={{ borderBottom: '1px dashed rgba(212,168,67,0.5)', color: '#d4a843' }}>golden terms</span> for explanations.</span>
          </div>
        )}

        <QueryPanel onSubmit={handleQuery} loading={loading} />

        {loading && <P5Loader />}

        {error && (
          <div style={{ background: 'rgba(224,90,90,0.1)', border: '1px solid #e05a5a', borderRadius: '8px', padding: '16px', color: '#e05a5a', marginBottom: '20px' }}>
            ⚠ {error}
          </div>
        )}

        {result && (
          <div>
            <div style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid #2a2a3e', borderRadius: '12px', padding: '24px', marginBottom: '20px' }}>
              <div style={{ fontSize: '12px', color: '#6060a0', marginBottom: '12px', textTransform: 'uppercase', letterSpacing: '1px' }}>Answer</div>
              <p style={{ fontSize: '16px', lineHeight: '1.75', color: '#e0e0f0', margin: 0, whiteSpace: 'pre-wrap' }}>
                <HighlightedText text={result.answer} simpleMode={simpleMode} />
              </p>
              {result.cited_verses.length > 0 && (
                <div style={{ marginTop: '16px', display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {result.cited_verses.map(vid => (
                    <span key={vid} style={{ background: 'rgba(212,168,67,0.15)', border: '1px solid rgba(212,168,67,0.4)', color: '#d4a843', padding: '3px 10px', borderRadius: '10px', fontSize: '12px', fontWeight: '600' }}>
                      {vid.replace('BG_CH', 'BG ').replace('_V', ':')}
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* Did You Know — only in simple mode */}
            <DidYouKnow visible={simpleMode} />

            <ConfidenceBar scores={result.ragas_scores} arrTriggered={result.arr_triggered} passes={result.passes} />

            <div>
              <div
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px', cursor: 'pointer' }}
                onClick={() => setShowVerses(v => !v)}
              >
                <span style={{ fontSize: '13px', color: '#9090b0', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '1px' }}>
                  Retrieved Verses ({result.retrieved_verses.length})
                </span>
                <span style={{ color: '#6060a0', fontSize: '12px' }}>{showVerses ? '▲ collapse' : '▼ expand'}</span>
              </div>

              {showVerses && result.retrieved_verses.map(verse => (
                <VerseCard
                  key={verse.verse_id}
                  verse={verse}
                  isCited={result.cited_verses.includes(verse.verse_id)}
                  userEmail={user?.email}
                  userName={user?.name}
                  simpleMode={simpleMode}
                />
              ))}
            </div>

            <DiagnosticsPanel result={result} />
            <Recommendations queryHistory={queryHistory.map(q => q.query)} />
          </div>
        )}
      </div>
    </div>
  );
}