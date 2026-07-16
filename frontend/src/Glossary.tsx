import { useState } from 'react';

// Glossary of key Bhagavad Gita philosophical terms
export const GLOSSARY: Record<string, { meaning: string; context: string }> = {
  karma: {
    meaning: "Action or deed",
    context: "The law of cause and effect — every action has consequences that shape your future."
  },
  dharma: {
    meaning: "Sacred duty / righteousness",
    context: "Your personal duty based on your nature, role, and stage in life."
  },
  yoga: {
    meaning: "Union / discipline",
    context: "A spiritual path or practice that leads to union with the Divine."
  },
  moksha: {
    meaning: "Liberation",
    context: "Freedom from the cycle of birth and death (samsara). The ultimate goal."
  },
  atman: {
    meaning: "The individual soul / self",
    context: "The eternal, indestructible self that exists beyond the physical body."
  },
  brahman: {
    meaning: "The Supreme Reality / Universal Consciousness",
    context: "The infinite, eternal truth underlying all existence."
  },
  samsara: {
    meaning: "The cycle of rebirth",
    context: "The continuous cycle of birth, death, and reincarnation driven by karma."
  },
  maya: {
    meaning: "Illusion",
    context: "The divine power that makes the temporary material world seem real and permanent."
  },
  ahimsa: {
    meaning: "Non-violence",
    context: "The practice of not causing harm to any living being in thought, word, or deed."
  },
  sattva: {
    meaning: "Purity / goodness",
    context: "One of the three gunas — the quality of clarity, harmony, and virtue."
  },
  rajas: {
    meaning: "Passion / activity",
    context: "One of the three gunas — the quality of desire, restlessness, and ambition."
  },
  tamas: {
    meaning: "Inertia / darkness",
    context: "One of the three gunas — the quality of laziness, ignorance, and delusion."
  },
  guna: {
    meaning: "Quality / mode of nature",
    context: "The three fundamental qualities (sattva, rajas, tamas) that make up all of material nature."
  },
  gunas: {
    meaning: "Qualities / modes of nature",
    context: "The three fundamental qualities (sattva, rajas, tamas) that make up all of material nature."
  },
  svadharma: {
    meaning: "One's own duty",
    context: "The specific duty that belongs to you based on your nature and life situation."
  },
  nishkama: {
    meaning: "Desireless",
    context: "Acting without desire for personal gain or reward — the heart of karma yoga."
  },
  samadhi: {
    meaning: "Deep meditation / enlightened absorption",
    context: "A state of profound meditative absorption where the mind becomes completely still."
  },
  bhakti: {
    meaning: "Devotion",
    context: "Loving devotion to God — considered by Krishna as the highest spiritual path."
  },
  jnana: {
    meaning: "Knowledge / wisdom",
    context: "Spiritual knowledge — the direct realization of the true nature of the self and reality."
  },
  arjuna: {
    meaning: "The warrior prince",
    context: "The hero of the Mahabharata and primary student in the Bhagavad Gita, to whom Krishna imparts wisdom."
  },
  krishna: {
    meaning: "The Divine teacher",
    context: "The Supreme Being incarnate, who serves as Arjuna's charioteer and spiritual guide in the Gita."
  },
};

interface TooltipProps {
  term: string;
  children: React.ReactNode;
}

export function GlossaryTooltip({ term, children }: TooltipProps) {
  const [show, setShow] = useState(false);
  const info = GLOSSARY[term.toLowerCase()];
  if (!info) return <>{children}</>;

  return (
    <span style={{ position: 'relative', display: 'inline' }}>
      <span
        onMouseEnter={() => setShow(true)}
        onMouseLeave={() => setShow(false)}
        style={{
          borderBottom: '1px dashed rgba(212,168,67,0.5)',
          color: '#d4a843',
          cursor: 'help',
        }}
      >
        {children}
      </span>
      {show && (
        <span style={{
          position: 'absolute',
          bottom: '100%',
          left: '50%',
          transform: 'translateX(-50%)',
          marginBottom: '8px',
          background: '#1a1a2e',
          border: '1px solid rgba(212,168,67,0.3)',
          borderRadius: '8px',
          padding: '10px 14px',
          width: '220px',
          zIndex: 1000,
          boxShadow: '0 8px 24px rgba(0,0,0,0.5)',
          pointerEvents: 'none',
        }}>
          <div style={{ fontSize: '12px', fontWeight: '700', color: '#d4a843', marginBottom: '4px' }}>
            {term.charAt(0).toUpperCase() + term.slice(1)}
          </div>
          <div style={{ fontSize: '12px', color: '#e0d5c0', marginBottom: '4px' }}>
            {info.meaning}
          </div>
          <div style={{ fontSize: '11px', color: 'rgba(200,180,140,0.5)', lineHeight: '1.4' }}>
            {info.context}
          </div>
          {/* Arrow */}
          <span style={{
            position: 'absolute', top: '100%', left: '50%',
            transform: 'translateX(-50%)',
            width: 0, height: 0,
            borderLeft: '6px solid transparent',
            borderRight: '6px solid transparent',
            borderTop: '6px solid rgba(212,168,67,0.3)',
          }} />
        </span>
      )}
    </span>
  );
}

// Highlight glossary terms in a text string
export function HighlightedText({ text, simpleMode }: { text: string; simpleMode: boolean }) {
  if (!simpleMode) return <>{text}</>;

  const terms = Object.keys(GLOSSARY);
  const pattern = new RegExp(`\\b(${terms.join('|')})\\b`, 'gi');
  const parts = text.split(pattern);

  return (
    <>
      {parts.map((part, i) => {
        const isGlossaryTerm = terms.some(t => t.toLowerCase() === part.toLowerCase());
        if (isGlossaryTerm) {
          return (
            <GlossaryTooltip key={i} term={part.toLowerCase()}>
              {part}
            </GlossaryTooltip>
          );
        }
        return <span key={i}>{part}</span>;
      })}
    </>
  );
}