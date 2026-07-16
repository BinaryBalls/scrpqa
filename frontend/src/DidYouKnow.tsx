import { useState, useEffect } from 'react';

const FACTS = [
  "The Bhagavad Gita contains 700 verses across 18 chapters, and is part of the epic Mahabharata.",
  "The word 'Gita' means 'song' in Sanskrit — the Bhagavad Gita literally means 'The Song of God'.",
  "The Gita was spoken on the battlefield of Kurukshetra, just before the start of the great war.",
  "Albert Einstein, Mahatma Gandhi, and J. Robert Oppenheimer all cited the Bhagavad Gita as a major influence.",
  "The Gita describes three main paths to liberation: Karma Yoga (action), Jnana Yoga (knowledge), and Bhakti Yoga (devotion).",
  "Chapter 2 of the Gita is considered its essence — it covers nearly all major philosophical concepts.",
  "The famous verse BG 2:47 — 'You have the right to work, but not to the fruits thereof' — is one of the most quoted lines in world philosophy.",
  "The Gita was first translated into English in 1785 by Charles Wilkins, making it one of the first Sanskrit texts to reach the Western world.",
  "Krishna describes himself as the 'destroyer of worlds' in Chapter 11 — the same passage quoted by Oppenheimer after the first atomic bomb test.",
  "The concept of the three gunas (sattva, rajas, tamas) from the Gita influenced Carl Jung's psychological theory of personality types.",
  "The Gita teaches that the soul (Atman) is eternal — it cannot be cut by weapons, burned by fire, or drowned by water (BG 2:23).",
  "Arjuna's chariot symbolizes the human body; the five horses represent the five senses; Krishna as charioteer represents the intellect guided by the Divine.",
  "The 18 chapters of the Gita correspond to the 18 days of the Kurukshetra war and the 18 divisions of the Mahabharata.",
  "The concept of 'Nishkama Karma' (desireless action) from the Gita is considered a precursor to modern ideas of intrinsic motivation.",
  "Swami Vivekananda carried a copy of the Bhagavad Gita with him when he traveled to the West to spread Hindu philosophy.",
];

interface Props {
  visible: boolean;
}

export default function DidYouKnow({ visible }: Props) {
  const [factIndex, setFactIndex] = useState(0);
  const [show, setShow] = useState(false);

  useEffect(() => {
    if (visible) {
      setFactIndex(Math.floor(Math.random() * FACTS.length));
      setTimeout(() => setShow(true), 300);
    } else {
      setShow(false);
    }
  }, [visible]);

  if (!visible || !show) return null;

  return (
    <div style={{
      marginTop: '16px',
      background: 'rgba(212,168,67,0.05)',
      border: '1px solid rgba(212,168,67,0.15)',
      borderLeft: '3px solid rgba(212,168,67,0.5)',
      borderRadius: '8px',
      padding: '14px 16px',
      display: 'flex', gap: '12px', alignItems: 'flex-start',
      animation: 'fadeIn 0.5s ease both',
    }}>
      <span style={{ fontSize: '18px', flexShrink: 0 }}>💡</span>
      <div>
        <div style={{ fontSize: '10px', color: 'rgba(212,168,67,0.5)', letterSpacing: '1.5px', textTransform: 'uppercase', marginBottom: '4px', fontWeight: '600' }}>
          Did You Know?
        </div>
        <p style={{ fontSize: '13px', color: 'rgba(200,180,140,0.7)', margin: 0, lineHeight: '1.6' }}>
          {FACTS[factIndex]}
        </p>
        <button
          onClick={() => setFactIndex((factIndex + 1) % FACTS.length)}
          style={{
            marginTop: '8px', background: 'transparent',
            border: 'none', color: 'rgba(212,168,67,0.4)',
            fontSize: '11px', cursor: 'pointer', padding: 0,
            fontFamily: 'inherit',
          }}
        >
          Show another fact →
        </button>
      </div>
    </div>
  );
}