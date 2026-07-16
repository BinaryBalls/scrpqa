import React from 'react';
import { QueryResponse } from '../types';

interface Props {
  result: QueryResponse;
}

export const DiagnosticsPanel: React.FC<Props> = ({ result }) => {
  return (
    <div style={{
      background: 'rgba(255,255,255,0.02)',
      border: '1px solid #2a2a3e',
      borderRadius: '8px',
      padding: '14px 16px',
      marginTop: '16px',
      fontSize: '12px',
      color: '#7070a0',
    }}>
      <div style={{ display: 'flex', gap: '24px', flexWrap: 'wrap' }}>
        <span>ID: <code style={{ color: '#9090b0', fontSize: '11px' }}>{result.query_id.slice(0, 8)}…</code></span>
        <span>Latency: <b style={{ color: '#9090b0' }}>{result.latency_ms}ms</b></span>
        <span>Tokens: <b style={{ color: '#9090b0' }}>{result.prompt_tokens}↑ {result.completion_tokens}↓</b></span>
        <span>Retrieved: <b style={{ color: '#9090b0' }}>{result.retrieved_verses.length} verses</b></span>
        <span>Cited: <b style={{ color: '#9090b0' }}>{result.cited_verses.length} verses</b></span>
        <span>ARR: <b style={{ color: result.arr_triggered ? '#d4a843' : '#4caf87' }}>
          {result.arr_triggered ? `triggered (k=${result.arr_expanded_k})` : 'not triggered'}
        </b></span>
      </div>
    </div>
  );
};
