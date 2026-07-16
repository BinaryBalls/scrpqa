import { useMemo } from "react";
import { QueryResponse } from "./types";

interface VisualInsightsProps {
  queryHistory: QueryResponse[];
}

export default function VisualInsights({ queryHistory }: VisualInsightsProps) {
  // ── Compute chapter frequency from cited verses ─────────────────────────
  const chapterFrequency = useMemo(() => {
    const freq: Record<number, number> = {};
    queryHistory.forEach(q => {
      (q.cited_verses || []).forEach(vid => {
        // verse_id format: BG_CH01_V01 or cited as BG 1:1
        const match = vid.match(/CH(\d+)|BG\s*(\d+):/);
        if (match) {
          const ch = parseInt(match[1] || match[2]);
          if (ch >= 1 && ch <= 18) freq[ch] = (freq[ch] || 0) + 1;
        }
      });
    });
    return freq;
  }, [queryHistory]);

  // ── Faithfulness over time ───────────────────────────────────────────────
  const faithHistory = useMemo(() => {
    return queryHistory.map((q, i) => ({
      index: i + 1,
      score: q.ragas_scores?.faithfulness || 0,
      query: q.query.slice(0, 30) + "…",
    }));
  }, [queryHistory]);

  // ── ARR stats ────────────────────────────────────────────────────────────
  const arrRate = queryHistory.length
    ? Math.round((queryHistory.filter(q => q.arr_triggered).length / queryHistory.length) * 100)
    : 0;

  const avgLatency = queryHistory.length
    ? Math.round(queryHistory.reduce((s, q) => s + (q.latency_ms || 0), 0) / queryHistory.length)
    : 0;

  const maxChapterCount = Math.max(1, ...Object.values(chapterFrequency));
  const maxFaith = Math.max(1, ...faithHistory.map(f => f.score));

  // Chapter names
  const CHAPTER_NAMES: Record<number, string> = {
    1: "Arjuna's Dilemma", 2: "Sankhya Yoga", 3: "Karma Yoga",
    4: "Jnana Yoga", 5: "Karma Sannyasa", 6: "Dhyana Yoga",
    7: "Jnana-Vijnana", 8: "Aksara Brahma", 9: "Raja Vidya",
    10: "Vibhuti Yoga", 11: "Vishvarupa", 12: "Bhakti Yoga",
    13: "Kshetra-Kshetrajna", 14: "Gunatraya", 15: "Purushottama",
    16: "Daivasura", 17: "Shraddhatraya", 18: "Moksha Sannyasa",
  };

  if (queryHistory.length === 0) {
    return (
      <div style={{
        textAlign: "center", padding: "60px 20px",
        background: "rgba(255,255,255,0.02)",
        border: "1px dashed rgba(212,168,67,0.15)",
        borderRadius: "16px",
      }}>
        <div style={{ fontSize: "36px", marginBottom: "12px", opacity: 0.3 }}>📊</div>
        <p style={{ color: "rgba(200,180,140,0.3)", fontSize: "14px", margin: 0, fontStyle: "italic" }}>
          Ask some questions first to see your insights.
        </p>
      </div>
    );
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>

      {/* Row 1: Quick stats */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "16px" }}>
        {[
          { label: "ARR Trigger Rate", value: `${arrRate}%`, sub: "queries needed re-retrieval", color: "#5b9bd5" },
          { label: "Avg Latency", value: `${(avgLatency / 1000).toFixed(1)}s`, sub: "per query end-to-end", color: "#d4a843" },
          { label: "Unique Chapters", value: Object.keys(chapterFrequency).length, sub: `of 18 chapters explored`, color: "#4caf87" },
        ].map(s => (
          <div key={s.label} style={{
            background: "rgba(255,255,255,0.03)",
            border: "1px solid rgba(212,168,67,0.1)",
            borderRadius: "12px", padding: "20px",
          }}>
            <div style={{ fontSize: "11px", color: "rgba(200,180,140,0.4)", letterSpacing: "1px", textTransform: "uppercase", marginBottom: "8px" }}>{s.label}</div>
            <div style={{ fontSize: "32px", fontWeight: "900", color: s.color, marginBottom: "4px" }}>{s.value}</div>
            <div style={{ fontSize: "11px", color: "rgba(200,180,140,0.3)" }}>{s.sub}</div>
          </div>
        ))}
      </div>

      {/* Row 2: Chapter frequency bar chart */}
      <div style={{
        background: "rgba(255,255,255,0.02)",
        border: "1px solid rgba(212,168,67,0.1)",
        borderRadius: "16px", padding: "24px",
      }}>
        <div style={{ fontSize: "12px", color: "rgba(212,168,67,0.5)", letterSpacing: "2px", textTransform: "uppercase", marginBottom: "20px", fontWeight: "600" }}>
          Most Retrieved Chapters
        </div>

        {Object.keys(chapterFrequency).length === 0 ? (
          <p style={{ color: "rgba(200,180,140,0.3)", fontSize: "13px", fontStyle: "italic", margin: 0 }}>No chapter data yet.</p>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
            {Object.entries(chapterFrequency)
              .sort((a, b) => b[1] - a[1])
              .slice(0, 8)
              .map(([ch, count]) => {
                const chNum = parseInt(ch);
                const pct = (count / maxChapterCount) * 100;
                return (
                  <div key={ch} style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                    <div style={{
                      width: "60px", fontSize: "11px", color: "#d4a843",
                      fontWeight: "700", flexShrink: 0, textAlign: "right",
                    }}>
                      Ch {ch}
                    </div>
                    <div style={{ flex: 1, height: "28px", background: "rgba(255,255,255,0.04)", borderRadius: "4px", overflow: "hidden", position: "relative" }}>
                      <div style={{
                        width: `${pct}%`, height: "100%",
                        background: `linear-gradient(90deg, rgba(212,168,67,0.6), rgba(212,168,67,0.9))`,
                        borderRadius: "4px",
                        transition: "width 0.8s ease",
                        display: "flex", alignItems: "center", paddingLeft: "10px",
                      }}>
                        <span style={{ fontSize: "11px", color: "#1a1a2e", fontWeight: "700", whiteSpace: "nowrap" }}>
                          {CHAPTER_NAMES[chNum] || `Chapter ${ch}`}
                        </span>
                      </div>
                    </div>
                    <div style={{ width: "30px", fontSize: "12px", color: "rgba(212,168,67,0.6)", fontWeight: "700", textAlign: "right" }}>
                      {count}
                    </div>
                  </div>
                );
              })}
          </div>
        )}
      </div>

      {/* Row 3: Faithfulness over time */}
      <div style={{
        background: "rgba(255,255,255,0.02)",
        border: "1px solid rgba(212,168,67,0.1)",
        borderRadius: "16px", padding: "24px",
      }}>
        <div style={{ fontSize: "12px", color: "rgba(212,168,67,0.5)", letterSpacing: "2px", textTransform: "uppercase", marginBottom: "20px", fontWeight: "600" }}>
          Faithfulness Over Time
        </div>

        {faithHistory.length < 2 ? (
          <p style={{ color: "rgba(200,180,140,0.3)", fontSize: "13px", fontStyle: "italic", margin: 0 }}>Ask at least 2 queries to see the trend.</p>
        ) : (
          <div style={{ position: "relative", height: "120px" }}>
            {/* Y axis labels */}
            {[1.0, 0.7, 0.5, 0.0].map(val => (
              <div key={val} style={{
                position: "absolute", left: 0, fontSize: "10px",
                color: "rgba(200,180,140,0.3)",
                top: `${(1 - val / maxFaith) * 100}%`,
                transform: "translateY(-50%)",
                width: "30px", textAlign: "right",
              }}>
                {val.toFixed(1)}
              </div>
            ))}

            {/* Chart area */}
            <div style={{ marginLeft: "36px", height: "100%", position: "relative" }}>
              {/* Grid lines */}
              {[0, 0.33, 0.66, 1].map(pct => (
                <div key={pct} style={{
                  position: "absolute", left: 0, right: 0,
                  top: `${pct * 100}%`,
                  height: "1px",
                  background: "rgba(255,255,255,0.04)",
                }} />
              ))}

              {/* SVG line chart */}
              <svg style={{ position: "absolute", inset: 0, width: "100%", height: "100%", overflow: "visible" }}>
                {/* Area fill */}
                <defs>
                  <linearGradient id="faithGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="rgba(76,175,135,0.3)" />
                    <stop offset="100%" stopColor="rgba(76,175,135,0)" />
                  </linearGradient>
                </defs>
                {faithHistory.length >= 2 && (() => {
                  const pts = faithHistory.map((f, i) => ({
                    x: (i / (faithHistory.length - 1)) * 100,
                    y: (1 - f.score / maxFaith) * 100,
                  }));
                  const pathD = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x}% ${p.y}%`).join(' ');
                  const areaD = `${pathD} L ${pts[pts.length-1].x}% 100% L 0% 100% Z`;
                  return (
                    <>
                      <path d={areaD} fill="url(#faithGrad)" />
                      <path d={pathD} fill="none" stroke="#4caf87" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                      {pts.map((p, i) => (
                        <circle key={i} cx={`${p.x}%`} cy={`${p.y}%`} r="4" fill="#4caf87" stroke="#0a0a0f" strokeWidth="2">
                          <title>{faithHistory[i].query}: {faithHistory[i].score.toFixed(3)}</title>
                        </circle>
                      ))}
                    </>
                  );
                })()}
              </svg>

              {/* X axis labels */}
              <div style={{ position: "absolute", bottom: "-20px", left: 0, right: 0, display: "flex", justifyContent: "space-between" }}>
                {faithHistory.map((f, i) => (
                  <div key={i} style={{ fontSize: "9px", color: "rgba(200,180,140,0.25)", textAlign: "center" }}>Q{i+1}</div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Row 4: 18-chapter heatmap */}
      <div style={{
        background: "rgba(255,255,255,0.02)",
        border: "1px solid rgba(212,168,67,0.1)",
        borderRadius: "16px", padding: "24px",
      }}>
        <div style={{ fontSize: "12px", color: "rgba(212,168,67,0.5)", letterSpacing: "2px", textTransform: "uppercase", marginBottom: "20px", fontWeight: "600" }}>
          Chapter Coverage Heatmap
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(9, 1fr)", gap: "8px" }}>
          {Array.from({ length: 18 }, (_, i) => i + 1).map(ch => {
            const count = chapterFrequency[ch] || 0;
            const intensity = count / maxChapterCount;
            return (
              <div
                key={ch}
                title={`Chapter ${ch}: ${CHAPTER_NAMES[ch]} (${count} hits)`}
                style={{
                  aspectRatio: "1",
                  borderRadius: "8px",
                  background: count === 0
                    ? "rgba(255,255,255,0.03)"
                    : `rgba(212,168,67,${0.15 + intensity * 0.75})`,
                  border: `1px solid ${count === 0 ? "rgba(212,168,67,0.06)" : `rgba(212,168,67,${0.3 + intensity * 0.5})`}`,
                  display: "flex", flexDirection: "column",
                  alignItems: "center", justifyContent: "center",
                  cursor: "default", transition: "all 0.2s",
                  padding: "4px",
                }}
              >
                <div style={{ fontSize: "14px", fontWeight: "700", color: count === 0 ? "rgba(200,180,140,0.2)" : "#1a1a2e" }}>{ch}</div>
                {count > 0 && <div style={{ fontSize: "9px", color: "rgba(0,0,0,0.5)", fontWeight: "600" }}>{count}x</div>}
              </div>
            );
          })}
        </div>
        <div style={{ marginTop: "12px", display: "flex", alignItems: "center", gap: "8px", justifyContent: "flex-end" }}>
          <span style={{ fontSize: "10px", color: "rgba(200,180,140,0.3)" }}>Less</span>
          {[0.1, 0.3, 0.5, 0.7, 0.9].map(v => (
            <div key={v} style={{ width: "14px", height: "14px", borderRadius: "3px", background: `rgba(212,168,67,${0.15 + v * 0.75})` }} />
          ))}
          <span style={{ fontSize: "10px", color: "rgba(200,180,140,0.3)" }}>More</span>
        </div>
      </div>

    </div>
  );
}