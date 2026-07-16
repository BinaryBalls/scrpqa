import React from 'react';
import { RAGASScores } from '../types';

interface Props {
  scores: RAGASScores;
  arrTriggered: boolean;
  passes: number;
}

const Bar: React.FC<{ label: string; value?: number; color: string }> = ({ label, value, color }) => {
  if (value === undefined || value === null) return null;
  const pct = Math.min(Math.max(value * 100, 0), 100);
  const textColor = value >= 0.7 ? '#4caf87' : value >= 0.5 ? '#d4a843' : '#e05a5a';

  return (
    <div style={{ marginBottom: '10px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
        <span style={{ fontSize: '12px', color: '#9090b0' }}>{label}</span>
        <span style={{ fontSize: '12px', fontWeight: '700', color: textColor }}>
          {value.toFixed(3)}
        </span>
      </div>
      <div style={{ height: '6px', background: '#2a2a3e', borderRadius: '3px', overflow: 'hidden' }}>
        <div style={{
          width: `${pct}%`,
          height: '100%',
          background: color,
          borderRadius: '3px',
          transition: 'width 0.5s ease',
        }} />
      </div>
    </div>
  );
};

export const ConfidenceBar: React.FC<Props> = ({ scores, arrTriggered, passes }) => {
  return (
    <div style={{
      background: 'rgba(255,255,255,0.03)',
      border: '1px solid #2a2a3e',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
        <span style={{ fontSize: '13px', fontWeight: '600', color: '#9090b0', letterSpacing: '1px', textTransform: 'uppercase' }}>
          RAGAS Scores
        </span>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          {arrTriggered && (
            <span style={{
              background: 'rgba(212,168,67,0.15)',
              border: '1px solid #d4a843',
              color: '#d4a843',
              padding: '2px 8px',
              borderRadius: '10px',
              fontSize: '11px',
              fontWeight: '600',
            }}>
              ARR triggered
            </span>
          )}
          <span style={{ fontSize: '11px', color: '#6060a0' }}>
            {passes} pass{passes > 1 ? 'es' : ''}
          </span>
        </div>
      </div>

      <Bar label="Faithfulness" value={scores.faithfulness} color="#4caf87" />
      <Bar label="Answer Relevancy" value={scores.answer_relevancy} color="#5b9bd5" />
      <Bar label="Context Recall" value={scores.context_recall} color="#9b7fd4" />
    </div>
  );
};
