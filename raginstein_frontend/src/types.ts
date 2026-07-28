export interface Article {
  id: string;
  title: string;
  authors: string[];
  year: number;
  content: string;
  url?: string;
  score?: number;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  docs?: Article[];
}

export interface ChatThread {
  id: string;
  title: string;
  createdAt: number;
  messages: ChatMessage[];
}

export type SearchMethod = 'hybrid' | 'bm25' | 'tfidf' | 'semantic';
