import React, { useState, useEffect } from 'react';
import { VerseResult } from '../types';
import axios from 'axios';
import P5VerseParticles from '../P5VerseParticles';

interface Props {
  verse: VerseResult;
  isCited: boolean;
  userEmail?: string;
  userName?: string;
  simpleMode?: boolean;
}

interface Note {
  note_id: string;
  note_text: string;
  created_at: string;
}

export const VerseCard: React.FC<Props> = ({ verse, isCited, userEmail, userName, simpleMode = false }) => {
  const [showNotes, setShowNotes] = useState(false);
  const [notes, setNotes] = useState<Note[]>([]);
  const [noteText, setNoteText] = useState('');
  const [saving, setSaving] = useState(false);
  const [loadedNotes, setLoadedNotes] = useState(false);
  const [burst, setBurst] = useState(false);

  // Trigger burst when verse is cited
  useEffect(() => {
    if (isCited) {
      setTimeout(() => setBurst(true), Math.random() * 500);
    }
  }, [isCited]);

  const speakSanskrit = (text: string) => {
    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel();

    // Use IAST transliteration if available, else fall back to raw Sanskrit
    const textToSpeak = verse.iast && verse.iast.length > 5 ? verse.iast : verse.english_gloss;
    const utterance = new SpeechSynthesisUtterance(textToSpeak);

    utterance.lang = 'en-IN';  // Indian English — better for transliterated Sanskrit
    utterance.rate = 0.6;       // slow and deliberate
    utterance.pitch = 0.85;

    window.speechSynthesis.speak(utterance);
  };

  const loadNotes = async () => {
    if (!userEmail || loadedNotes) return;
    try {
      const res = await axios.get(`/notes/${userEmail}`);
      const verseNotes = res.data.filter((n: any) => n.verse_id === verse.verse_id);
      setNotes(verseNotes);
      setLoadedNotes(true);
    } catch (e) {
      console.error('Failed to load notes:', e);
    }
  };

  const handleToggleNotes = () => {
    if (!showNotes) loadNotes();
    setShowNotes(v => !v);
  };

  const handleSaveNote = async () => {
    if (!noteText.trim() || !userEmail) return;
    setSaving(true);
    try {
      const res = await axios.post('/notes', {
        user_email: userEmail,
        user_name: userName || '',
        verse_id: verse.verse_id,
        chapter: verse.chapter,
        verse: verse.verse,
        sanskrit: verse.sanskrit_raw,
        english: verse.english_gloss,
        note_text: noteText.trim(),
      });
      setNotes(prev => [res.data, ...prev]);
      setNoteText('');
    } catch (e) {
      console.error('Failed to save note:', e);
    } finally {
      setSaving(false);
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

  return (
    <div style={{
      border: `1px solid ${isCited ? '#d4a843' : '#2a2a3e'}`,
      borderLeft: `4px solid ${isCited ? '#d4a843' : '#4a4a6a'}`,
      borderRadius: '8px',
      padding: '16px',
      background: isCited ? 'rgba(212,168,67,0.06)' : 'rgba(255,255,255,0.03)',
      marginBottom: '12px',
      position: 'relative',
      overflow: 'visible',
    }}>
      {/* Particle burst for cited verses */}
      {isCited && <P5VerseParticles trigger={burst} />}
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
        <span style={{
          background: isCited ? '#d4a843' : '#3a3a5a',
          color: isCited ? '#1a1a2e' : '#a0a0c0',
          padding: '3px 10px', borderRadius: '12px',
          fontSize: '12px', fontWeight: '700', letterSpacing: '0.5px',
        }}>
          BG {verse.chapter}:{verse.verse}
        </span>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          {verse.rerank_score !== undefined && (
            <span style={{ fontSize: '11px', color: '#7070a0' }}>rerank: {verse.rerank_score.toFixed(3)}</span>
          )}
          <span style={{ fontSize: '11px', color: '#7070a0' }}>sim: {verse.similarity_score.toFixed(3)}</span>

          {/* Audio pronunciation button */}
          {verse.sanskrit_raw && (
            <button
              onClick={() => speakSanskrit(verse.sanskrit_raw)}
              title="Hear pronunciation (IAST transliteration)"
              style={{
                background: 'rgba(212,168,67,0.08)',
                border: '1px solid rgba(212,168,67,0.2)',
                color: 'rgba(212,168,67,0.6)',
                width: '26px', height: '26px',
                borderRadius: '50%', fontSize: '12px',
                cursor: 'pointer', display: 'flex',
                alignItems: 'center', justifyContent: 'center',
                transition: 'all 0.2s', flexShrink: 0,
              }}
              onMouseEnter={e => {
                (e.target as HTMLButtonElement).style.background = 'rgba(212,168,67,0.2)';
                (e.target as HTMLButtonElement).style.color = '#d4a843';
              }}
              onMouseLeave={e => {
                (e.target as HTMLButtonElement).style.background = 'rgba(212,168,67,0.08)';
                (e.target as HTMLButtonElement).style.color = 'rgba(212,168,67,0.6)';
              }}
            >
              🔊
            </button>
          )}

          {userEmail && (
            <button
              onClick={handleToggleNotes}
              style={{
                background: showNotes ? 'rgba(212,168,67,0.15)' : 'transparent',
                border: `1px solid ${showNotes ? 'rgba(212,168,67,0.5)' : 'rgba(212,168,67,0.2)'}`,
                color: showNotes ? '#d4a843' : 'rgba(212,168,67,0.4)',
                padding: '3px 10px', borderRadius: '10px',
                fontSize: '11px', cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              ✎ {notes.length > 0 ? `${notes.length} note${notes.length > 1 ? 's' : ''}` : 'Add note'}
            </button>
          )}
        </div>
      </div>

      {/* Sanskrit — hidden in simple mode */}
      {verse.sanskrit_raw && !simpleMode && (
        <p style={{ fontFamily: 'serif', fontSize: '15px', color: '#c8a060', margin: '0 0 6px 0', lineHeight: '1.6' }}>
          {verse.sanskrit_raw}
        </p>
      )}

      {/* IAST — hidden in simple mode */}
      {verse.iast && !simpleMode && (
        <p style={{ fontStyle: 'italic', fontSize: '12px', color: '#8080a8', margin: '0 0 8px 0' }}>
          {verse.iast}
        </p>
      )}

      {/* English */}
      <p style={{ fontSize: '14px', color: '#d0d0e8', margin: 0, lineHeight: '1.6' }}>
        {verse.english_gloss}
      </p>

      {/* Notes panel */}
      {showNotes && (
        <div style={{
          marginTop: '14px',
          borderTop: '1px solid rgba(212,168,67,0.1)',
          paddingTop: '14px',
        }}>
          {/* Existing notes */}
          {notes.length > 0 && (
            <div style={{ marginBottom: '12px' }}>
              {notes.map(note => (
                <div key={note.note_id} style={{
                  background: 'rgba(212,168,67,0.06)',
                  border: '1px solid rgba(212,168,67,0.15)',
                  borderRadius: '8px',
                  padding: '10px 12px',
                  marginBottom: '8px',
                  position: 'relative',
                }}>
                  <p style={{ fontSize: '13px', color: '#d0c8a8', margin: '0 0 4px', lineHeight: '1.5' }}>
                    {note.note_text}
                  </p>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '10px', color: 'rgba(212,168,67,0.3)' }}>
                      {new Date(note.created_at).toLocaleDateString()}
                    </span>
                    <button
                      onClick={() => handleDeleteNote(note.note_id)}
                      style={{
                        background: 'transparent', border: 'none',
                        color: 'rgba(224,90,90,0.4)', fontSize: '11px',
                        cursor: 'pointer', padding: '0',
                      }}
                    >
                      ✕ delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Add note input */}
          <div style={{ display: 'flex', gap: '8px' }}>
            <textarea
              value={noteText}
              onChange={e => setNoteText(e.target.value)}
              placeholder="Write your reflection on this verse..."
              rows={2}
              style={{
                flex: 1,
                background: 'rgba(0,0,0,0.3)',
                border: '1px solid rgba(212,168,67,0.2)',
                borderRadius: '8px',
                color: '#e0d5c0',
                fontSize: '13px',
                padding: '8px 12px',
                resize: 'vertical',
                fontFamily: 'inherit',
                outline: 'none',
              }}
            />
            <button
              onClick={handleSaveNote}
              disabled={!noteText.trim() || saving}
              style={{
                background: noteText.trim() ? '#d4a843' : '#2a2a3e',
                color: noteText.trim() ? '#1a1a2e' : '#5a5a7a',
                border: 'none', borderRadius: '8px',
                padding: '8px 16px', fontSize: '12px',
                fontWeight: '700', cursor: noteText.trim() ? 'pointer' : 'not-allowed',
                transition: 'all 0.2s', alignSelf: 'flex-end',
              }}
            >
              {saving ? '...' : 'Save'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};