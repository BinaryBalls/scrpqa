import { useState, useEffect } from 'react';
import axios from 'axios';

interface RecommendedVerse {
  verse_id: string;
  chapter: number;
  verse: number;
  sanskrit_raw: string;
  english_gloss: string;
  similarity_score: number;
  reason: string;
}

interface Props {
  queryHistory: string[];  // list of recent query strings
}

export default function Recommendations({ queryHistory }: Props) {
  const [recs, setRecs] = useState<RecommendedVerse[]>([]);
  const [loading, setLoading] = useState(false);
  const [expanded, setExpanded] = useState<string | null>(null);

  useEffect(() => {
    if (queryHistory.length === 0) return;
    fetchRecommendations();
  }, [queryHistory.length]);

  const fetchRecommendations = async () => {
    setLoading(true);
    try {
      const res = await axios.post('/recommendations', {
        recent_queries: queryHistory.slice(-5),
        top_k: 3,
      });
      setRecs(res.data);
    } catch (e) {
      console.error('Failed to fetch recommendations:', e);
    } finally {
      setLoading(false);
    }
  };

  if (queryHistory.length === 0) return null;

  return (
    <div style={{
      marginTop: '32px',
      border: '1px solid rgba(212,168,67,0.15)',
      borderRadius: '12px',
      overflow: 'hidden',
      background: 'rgba(212,168,67,0.03)',
    }}>
      {/* Header */}
      <div style={{
        padding: '14px 20px',
        borderBottom: '1px solid rgba(212,168,67,0.1)',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '14px' }}>✨</span>
          <span style={{
            fontSize: '12px', fontWeight: '700', letterSpacing: '1.5px',
            textTransform: 'uppercase', color: 'rgba(212,168,67,0.7)',
          }}>
            You Might Also Explore
          </span>
        </div>
        <button
          onClick={fetchRecommendations}
          disabled={loading}
          style={{
            background: 'transparent',
            border: '1px solid rgba(212,168,67,0.2)',
            color: 'rgba(212,168,67,0.5)',
            padding: '3px 10px', borderRadius: '10px',
            fontSize: '11px', cursor: 'pointer', fontFamily: 'inherit',
          }}
        >
          {loading ? '...' : '↻ Refresh'}
        </button>
      </div>

      {/* Recommendations */}
      {loading ? (
        <div style={{ padding: '20px', textAlign: 'center', color: 'rgba(212,168,67,0.3)', fontSize: '13px' }}>
          Finding related verses…
        </div>
      ) : recs.length === 0 ? (
        <div style={{ padding: '20px', textAlign: 'center', color: 'rgba(200,180,140,0.3)', fontSize: '13px' }}>
          No recommendations yet.
        </div>
      ) : (
        <div>
          {recs.map((rec, i) => (
            <div
              key={rec.verse_id}
              style={{
                borderBottom: i < recs.length - 1 ? '1px solid rgba(212,168,67,0.06)' : 'none',
                padding: '16px 20px',
                cursor: 'pointer',
                transition: 'background 0.15s',
                background: expanded === rec.verse_id ? 'rgba(212,168,67,0.04)' : 'transparent',
              }}
              onClick={() => setExpanded(expanded === rec.verse_id ? null : rec.verse_id)}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '12px' }}>
                <div style={{ flex: 1 }}>
                  {/* Verse badge + reason */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                    <span style={{
                      background: 'rgba(212,168,67,0.12)',
                      border: '1px solid rgba(212,168,67,0.25)',
                      color: '#d4a843', padding: '2px 8px',
                      borderRadius: '8px', fontSize: '11px', fontWeight: '700',
                    }}>
                      BG {rec.chapter}:{rec.verse}
                    </span>
                    <span style={{ fontSize: '11px', color: 'rgba(200,180,140,0.4)', fontStyle: 'italic' }}>
                      {rec.reason}
                    </span>
                  </div>

                  {/* Sanskrit */}
                  {rec.sanskrit_raw && (
                    <p style={{
                      fontFamily: 'serif', fontSize: '13px', color: '#c8a060',
                      margin: '0 0 4px', lineHeight: '1.5',
                    }}>
                      {rec.sanskrit_raw.slice(0, 80)}{rec.sanskrit_raw.length > 80 ? '…' : ''}
                    </p>
                  )}

                  {/* English gloss — collapsed/expanded */}
                  <p style={{
                    fontSize: '13px', color: '#a0a0c0', margin: 0, lineHeight: '1.5',
                  }}>
                    {expanded === rec.verse_id
                      ? rec.english_gloss
                      : rec.english_gloss.slice(0, 100) + (rec.english_gloss.length > 100 ? '…' : '')}
                  </p>
                </div>

                {/* Expand arrow */}
                <span style={{ color: 'rgba(212,168,67,0.3)', fontSize: '12px', flexShrink: 0, marginTop: '2px' }}>
                  {expanded === rec.verse_id ? '▲' : '▼'}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}