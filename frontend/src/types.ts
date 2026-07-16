export interface VerseResult {
  verse_id: string;
  chapter: number;
  verse: number;
  sanskrit_raw: string;
  iast: string;
  english_gloss: string;
  similarity_score: number;
  rerank_score?: number;
}

export interface RAGASScores {
  faithfulness: number;
  answer_relevancy?: number;
  context_recall?: number;
}

export interface QueryResponse {
  query_id: string;
  query: string;
  answer: string;
  cited_verses: string[];
  retrieved_verses: VerseResult[];
  ragas_scores: RAGASScores;
  arr_triggered: boolean;
  arr_expanded_k: number;
  passes: number;
  prompt_tokens: number;
  completion_tokens: number;
  latency_ms: number;
  timestamp: string;
}
