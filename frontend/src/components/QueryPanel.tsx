import React, { useState } from 'react';

interface Props {
  onSubmit: (query: string, topK: number, useArr: boolean) => void;
  loading: boolean;
}

const EXAMPLE_QUERIES = [
  "What does the Gita say about performing duty without attachment to results?",
  "How does the Gita describe the immortality of the soul?",
  "What is the concept of nishkama karma?",
  "What does Krishna say about controlling the mind?",
  "How does the Gita explain the three gunas?",
];

export const QueryPanel: React.FC<Props> = ({ onSubmit, loading }) => {
  const [query, setQuery] = useState('');
  const [topK, setTopK] = useState(5);
  const [useArr, setUseArr] = useState(true);

  const handleSubmit = () => {
    if (!query.trim() || loading) return;
    onSubmit(query.trim(), topK, useArr);
  };

  return (
    <div style={{
      background: 'rgba(255,255,255,0.04)',
      border: '1px solid #2a2a3e',
      borderRadius: '12px',
      padding: '24px',
      marginBottom: '28px',
    }}>
      <textarea
        value={query}
        onChange={e => setQuery(e.target.value)}
        onKeyDown={e => {
          if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleSubmit();
        }}
        placeholder="Ask a philosophical question about the Bhagavad Gita…"
        rows={3}
        style={{
          width: '100%',
          boxSizing: 'border-box',
          background: 'rgba(0,0,0,0.3)',
          border: '1px solid #3a3a5a',
          borderRadius: '8px',
          color: '#e0e0f0',
          fontSize: '15px',
          padding: '14px',
          resize: 'vertical',
          fontFamily: 'inherit',
          outline: 'none',
          lineHeight: '1.5',
        }}
      />

      {/* Example queries */}
      <div style={{ marginTop: '10px', display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
        {EXAMPLE_QUERIES.map((q, i) => (
          <button
            key={i}
            onClick={() => setQuery(q)}
            style={{
              background: 'transparent',
              border: '1px solid #3a3a5a',
              color: '#7070a0',
              padding: '4px 10px',
              borderRadius: '12px',
              fontSize: '11px',
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            {q.slice(0, 42)}…
          </button>
        ))}
      </div>

      {/* Controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '20px', marginTop: '16px', flexWrap: 'wrap' }}>
        <label style={{ color: '#7070a0', fontSize: '13px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          Top-K verses:
          <input
            type="number"
            min={1} max={15}
            value={topK}
            onChange={e => setTopK(Number(e.target.value))}
            style={{
              width: '52px',
              background: 'rgba(0,0,0,0.3)',
              border: '1px solid #3a3a5a',
              borderRadius: '6px',
              color: '#e0e0f0',
              padding: '4px 8px',
              fontSize: '13px',
              textAlign: 'center',
            }}
          />
        </label>

        <label style={{ color: '#7070a0', fontSize: '13px', display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={useArr}
            onChange={e => setUseArr(e.target.checked)}
            style={{ accentColor: '#d4a843' }}
          />
          Adaptive Re-Retrieval (ARR)
        </label>

        <button
          onClick={handleSubmit}
          disabled={!query.trim() || loading}
          style={{
            marginLeft: 'auto',
            background: loading || !query.trim() ? '#2a2a3e' : '#d4a843',
            color: loading || !query.trim() ? '#5a5a7a' : '#1a1a2e',
            border: 'none',
            borderRadius: '8px',
            padding: '10px 28px',
            fontSize: '14px',
            fontWeight: '700',
            cursor: loading || !query.trim() ? 'not-allowed' : 'pointer',
            transition: 'all 0.2s',
            letterSpacing: '0.5px',
          }}
        >
          {loading ? 'Querying…' : 'Ask Gita'}
        </button>
      </div>
    </div>
  );
};
