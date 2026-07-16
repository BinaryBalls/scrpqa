import { useState, useEffect } from "react";
import { QueryResponse } from "./types";
import axios from "axios";
import VisualInsights from "./VisualInsights";
import P5Mandala from "./P5Mandala";

interface GoogleUser {
  name: string;
  email: string;
  picture: string;
  given_name: string;
}

interface Note {
  note_id: string;
  verse_id: string;
  chapter: string;
  verse: string;
  note_text: string;
  english: string;
  created_at: string;
}

interface DashboardProps {
  user: GoogleUser;
  onEnterApp: () => void;
  onLogout: () => void;
  queryHistory: QueryResponse[];
}

export default function Dashboard({ user, onEnterApp, onLogout, queryHistory }: DashboardProps) {
  const [visible, setVisible] = useState(false);
  const [notes, setNotes] = useState<Note[]>([]);
  const [activeTab, setActiveTab] = useState<'queries' | 'notes' | 'insights'>('queries');

  useEffect(() => {
    setTimeout(() => setVisible(true), 100);
    fetchNotes();
  }, []);

  const fetchNotes = async () => {
    try {
      const res = await axios.get(`/notes/${user.email}`);
      const data = Array.isArray(res.data) ? res.data : [];
      setNotes(data);
    } catch (e) {
      console.error('Failed to fetch notes:', e);
      setNotes([]);
    }
  };

  const handleDeleteNote = async (noteId: string) => {
    try {
      await axios.delete(`/notes/${noteId}`);
      setNotes(prev => prev.filter(n => n.note_id !== noteId));
    } catch (e) {
      console.error('Failed to delete note:', e);
    }
  };

  const avgFaithfulness = queryHistory.length
    ? (queryHistory.reduce((s, q) => s + (q.ragas_scores?.faithfulness || 0), 0) / queryHistory.length).toFixed(3)
    : "—";

  const arrCount = queryHistory.filter(q => q.arr_triggered).length;

  const stats = [
    { label: "Queries Asked", value: queryHistory.length || 0, icon: "🔍", color: "#d4a843" },
    { label: "Avg Faithfulness", value: avgFaithfulness, icon: "✦", color: "#4caf87" },
    { label: "ARR Triggered", value: arrCount, icon: "⟳", color: "#5b9bd5" },
    { label: "Notes Saved", value: notes.length, icon: "✎", color: "#9b7fd4" },
  ];

  return (
    <div style={{ minHeight: "100vh", background: "linear-gradient(135deg, #0a0a0f 0%, #0d0d1a 50%, #0a0a0f 100%)", fontFamily: "'Georgia', serif", color: "#e0d5c0", overflow: "hidden", position: "relative" }}>

      {/* Animated mandala background */}
      <P5Mandala />

      <style>{`
        @keyframes fadeUp { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
        @keyframes fadeIn { from{opacity:0} to{opacity:1} }
        .stat-card:hover { transform: translateY(-4px) !important; border-color: rgba(212,168,67,0.4) !important; }
        .query-row:hover { background: rgba(212,168,67,0.05) !important; }
        .btn-enter:hover { background: #d4a843 !important; color: #0a0a0f !important; transform: scale(1.02); }
        .btn-logout:hover { border-color: rgba(212,168,67,0.4) !important; color: #d4a843 !important; }
        .note-card:hover { border-color: rgba(212,168,67,0.3) !important; transform: translateY(-2px); }
        .note-card { transition: all 0.2s; }
      `}</style>

      <div style={{ position: "fixed", inset: 0, pointerEvents: "none", backgroundImage: "radial-gradient(circle, rgba(212,168,67,0.03) 1px, transparent 1px)", backgroundSize: "40px 40px", zIndex: 1 }} />
      <div style={{ position: "fixed", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse 60% 40% at 50% 0%, rgba(180,130,40,0.1) 0%, transparent 60%)", zIndex: 1 }} />

      {/* Nav */}
      <nav style={{ position: "sticky", top: 0, zIndex: 100, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "16px 40px", background: "rgba(10,10,15,0.8)", backdropFilter: "blur(20px)", borderBottom: "1px solid rgba(212,168,67,0.1)", animation: "fadeIn 0.5s ease both" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
          <span style={{ fontSize: "24px" }}>🕉</span>
          <div>
            <div style={{ fontSize: "16px", fontWeight: "900", letterSpacing: "2px", background: "linear-gradient(90deg, #d4a843, #f0cc70)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>SCRPQA</div>
            <div style={{ fontSize: "10px", color: "rgba(212,168,67,0.4)", letterSpacing: "1px" }}>DASHBOARD</div>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
          <img src={user.picture} alt={user.name} style={{ width: "36px", height: "36px", borderRadius: "50%", border: "2px solid rgba(212,168,67,0.4)" }} />
          <div>
            <div style={{ fontSize: "13px", fontWeight: "600", color: "#e0d5c0" }}>{user.name}</div>
            <div style={{ fontSize: "11px", color: "rgba(212,168,67,0.5)" }}>{user.email}</div>
          </div>
          <button className="btn-logout" onClick={onLogout} style={{ background: "transparent", border: "1px solid rgba(212,168,67,0.2)", color: "rgba(212,168,67,0.5)", padding: "6px 14px", borderRadius: "20px", fontSize: "12px", cursor: "pointer", transition: "all 0.2s", fontFamily: "inherit" }}>
            Sign out
          </button>
        </div>
      </nav>

      <div style={{ maxWidth: "1000px", margin: "0 auto", padding: "48px 24px", position: "relative", zIndex: 2 }}>

        {/* Welcome */}
        <div style={{ marginBottom: "48px", animation: visible ? "fadeUp 0.6s ease both" : "none" }}>
          <p style={{ fontSize: "13px", color: "rgba(212,168,67,0.5)", letterSpacing: "3px", margin: "0 0 8px", textTransform: "uppercase" }}>Welcome back</p>
          <h1 style={{ fontSize: "42px", fontWeight: "900", margin: "0 0 12px", background: "linear-gradient(135deg, #e0d5c0, #d4a843)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            {user.given_name} 🙏
          </h1>
          <p style={{ fontSize: "15px", color: "rgba(200,180,140,0.5)", margin: "0 0 32px", fontStyle: "italic" }}>
            "Yogaḥ karmasu kauśalam" — Excellence in action is yoga.
          </p>
          <button className="btn-enter" onClick={onEnterApp} style={{ background: "rgba(212,168,67,0.1)", border: "1px solid rgba(212,168,67,0.5)", color: "#d4a843", padding: "14px 36px", borderRadius: "12px", fontSize: "14px", fontWeight: "700", cursor: "pointer", letterSpacing: "1px", transition: "all 0.2s", fontFamily: "inherit", textTransform: "uppercase" }}>
            ✦ Enter the Gita Oracle
          </button>
        </div>

        {/* Stats */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "16px", marginBottom: "48px", animation: visible ? "fadeUp 0.6s ease 0.1s both" : "none" }}>
          {stats.map((stat, i) => (
            <div key={stat.label} className="stat-card" style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(212,168,67,0.12)", borderRadius: "16px", padding: "24px", transition: "all 0.2s", animation: visible ? `fadeUp 0.6s ease ${0.15 + i * 0.05}s both` : "none" }}>
              <div style={{ fontSize: "24px", marginBottom: "12px" }}>{stat.icon}</div>
              <div style={{ fontSize: "28px", fontWeight: "900", color: stat.color, marginBottom: "4px" }}>{stat.value}</div>
              <div style={{ fontSize: "11px", color: "rgba(200,180,140,0.4)", letterSpacing: "1px", textTransform: "uppercase" }}>{stat.label}</div>
            </div>
          ))}
        </div>

        {/* Tabs */}
        <div style={{ display: "flex", gap: "24px", marginBottom: "24px", borderBottom: "1px solid rgba(212,168,67,0.1)", animation: visible ? "fadeUp 0.6s ease 0.25s both" : "none" }}>
          {(['queries', 'notes', 'insights'] as const).map(tab => (
            <button key={tab} onClick={() => setActiveTab(tab)} style={{
              background: "transparent", border: "none",
              color: activeTab === tab ? "#d4a843" : "rgba(200,180,140,0.4)",
              fontSize: "13px", fontWeight: "600", letterSpacing: "1px",
              textTransform: "uppercase", cursor: "pointer",
              paddingBottom: "12px", fontFamily: "inherit",
              borderBottom: activeTab === tab ? "2px solid #d4a843" : "2px solid transparent",
              marginBottom: "-1px", transition: "all 0.2s",
            }}>
              {tab === 'queries' ? `Queries (${queryHistory.length})` : tab === 'notes' ? `My Notes (${notes.length})` : `Insights`}
            </button>
          ))}
        </div>

        {/* Queries tab */}
        {activeTab === 'queries' && (
          <div style={{ animation: "fadeUp 0.4s ease both" }}>
            {queryHistory.length === 0 ? (
              <div style={{ textAlign: "center", padding: "60px 20px", background: "rgba(255,255,255,0.02)", border: "1px dashed rgba(212,168,67,0.15)", borderRadius: "16px" }}>
                <div style={{ fontSize: "36px", marginBottom: "12px", opacity: 0.3 }}>🕉</div>
                <p style={{ color: "rgba(200,180,140,0.3)", fontSize: "14px", margin: 0, fontStyle: "italic" }}>No queries yet. Enter the oracle to begin your journey.</p>
              </div>
            ) : (
              <div style={{ background: "rgba(255,255,255,0.02)", border: "1px solid rgba(212,168,67,0.1)", borderRadius: "16px", overflow: "hidden" }}>
                {queryHistory.slice().reverse().slice(0, 10).map((q, i) => (
                  <div key={q.query_id} className="query-row" style={{ padding: "16px 20px", borderBottom: i < Math.min(queryHistory.length, 10) - 1 ? "1px solid rgba(212,168,67,0.06)" : "none", display: "grid", gridTemplateColumns: "1fr auto auto auto", gap: "16px", alignItems: "center", transition: "background 0.15s" }}>
                    <div>
                      <div style={{ fontSize: "13px", color: "#e0d5c0", marginBottom: "3px", lineHeight: "1.4" }}>{q.query.length > 70 ? q.query.slice(0, 70) + "…" : q.query}</div>
                      <div style={{ fontSize: "11px", color: "rgba(200,180,140,0.3)" }}>{q.cited_verses?.length || 0} verses cited · {q.latency_ms}ms</div>
                    </div>
                    <div style={{ fontSize: "12px", fontWeight: "700", color: (q.ragas_scores?.faithfulness || 0) >= 0.7 ? "#4caf87" : (q.ragas_scores?.faithfulness || 0) >= 0.5 ? "#d4a843" : "#e05a5a" }}>
                      {q.ragas_scores?.faithfulness?.toFixed(2) || "—"}
                    </div>
                    {q.arr_triggered && (
                      <span style={{ background: "rgba(212,168,67,0.1)", border: "1px solid rgba(212,168,67,0.3)", color: "#d4a843", padding: "2px 8px", borderRadius: "10px", fontSize: "10px" }}>ARR</span>
                    )}
                    <div style={{ fontSize: "10px", color: "rgba(200,180,140,0.25)" }}>{new Date(q.timestamp).toLocaleTimeString()}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Notes tab */}
        {activeTab === 'notes' && (
          <div style={{ animation: "fadeUp 0.4s ease both" }}>
            {notes.length === 0 ? (
              <div style={{ textAlign: "center", padding: "60px 20px", background: "rgba(255,255,255,0.02)", border: "1px dashed rgba(212,168,67,0.15)", borderRadius: "16px" }}>
                <div style={{ fontSize: "36px", marginBottom: "12px", opacity: 0.3 }}>✎</div>
                <p style={{ color: "rgba(200,180,140,0.3)", fontSize: "14px", margin: 0, fontStyle: "italic" }}>No notes yet. Add reflections on verses while querying.</p>
              </div>
            ) : (
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: "16px" }}>
                {notes.map(note => (
                  <div key={note.note_id} className="note-card" style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(212,168,67,0.12)", borderRadius: "12px", padding: "20px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
                      <span style={{ background: "rgba(212,168,67,0.15)", border: "1px solid rgba(212,168,67,0.3)", color: "#d4a843", padding: "3px 10px", borderRadius: "10px", fontSize: "11px", fontWeight: "700" }}>
                        BG {note.chapter}:{note.verse}
                      </span>
                      <button onClick={() => handleDeleteNote(note.note_id)} style={{ background: "transparent", border: "none", color: "rgba(224,90,90,0.3)", fontSize: "12px", cursor: "pointer" }}>✕</button>
                    </div>
                    {note.english && (
                      <p style={{ fontSize: "11px", color: "rgba(200,180,140,0.4)", margin: "0 0 10px", fontStyle: "italic", lineHeight: "1.5" }}>
                        "{note.english.slice(0, 80)}…"
                      </p>
                    )}
                    <p style={{ fontSize: "13px", color: "#e0d5c0", margin: "0 0 12px", lineHeight: "1.6" }}>{note.note_text}</p>
                    <p style={{ fontSize: "10px", color: "rgba(200,180,140,0.2)", margin: 0 }}>
                      {new Date(note.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Insights tab */}
        {activeTab === 'insights' && (
          <div style={{ animation: "fadeUp 0.4s ease both" }}>
            <VisualInsights queryHistory={queryHistory} />
          </div>
        )}

        <p style={{ textAlign: "center", marginTop: "60px", fontSize: "11px", color: "rgba(200,180,140,0.15)", letterSpacing: "1px" }}>
          SCRPQA · Sanskrit Compound Resolver & Philosophical QA · Medicaps University 2025–26
        </p>
      </div>
    </div>
  );
}