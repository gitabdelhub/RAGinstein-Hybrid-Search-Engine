import React, { useState } from 'react';
import { Search as SearchIcon, SlidersHorizontal, BookOpen } from 'lucide-react';
import { Article, SearchMethod } from '../types';

interface SearchProps {
  onOpenArticle: (article: Article) => void;
}

export function Search({ onOpenArticle }: SearchProps) {
  const [query, setQuery] = useState('');
  const [method, setMethod] = useState<SearchMethod>('hybrid');
  const [results, setResults] = useState<Article[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || isLoading) return;

    setIsLoading(true);
    setHasSearched(true);

    try {
      const response = await fetch('/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, method, limit: 10 })
      });
      const data = await response.json();
      setResults(data.results || []);
    } catch (error) {
      console.error("Search error:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-zinc-50 dark:bg-zinc-950 overflow-y-auto">
      <div className="sticky top-0 z-10 bg-zinc-50/80 dark:bg-zinc-950/80 backdrop-blur-md px-6 py-8 border-b border-zinc-200 dark:border-zinc-800">
        <div className="max-w-4xl mx-auto">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-100 tracking-tight">
              Knowledge Base Search
            </h1>
            <div className="flex items-center gap-2 bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-lg p-1 shadow-sm">
              <SlidersHorizontal className="w-4 h-4 text-zinc-500 ml-2" />
              <select 
                value={method}
                onChange={(e) => setMethod(e.target.value as SearchMethod)}
                className="bg-transparent border-none text-sm font-medium text-zinc-700 dark:text-zinc-300 focus:ring-0 cursor-pointer pr-4"
              >
                <option value="hybrid">Hybrid (RRF)</option>
                <option value="semantic">Semantic (ChromaDB)</option>
                <option value="bm25">Keyword (BM25)</option>
                <option value="tfidf">TF-IDF</option>
              </select>
            </div>
          </div>
          
          <form onSubmit={handleSearch} className="relative">
            <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-zinc-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search across all indexed scientific papers..."
              className="w-full pl-12 pr-24 py-4 bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-2xl focus:ring-2 focus:ring-blue-500 shadow-sm text-zinc-900 dark:text-zinc-100 text-lg transition-all"
            />
            <button
              type="submit"
              disabled={!query.trim() || isLoading}
              className="absolute right-2 top-2 bottom-2 px-6 bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 font-medium rounded-xl hover:bg-zinc-800 dark:hover:bg-white disabled:opacity-50 transition-colors"
            >
              {isLoading ? 'Searching...' : 'Search'}
            </button>
          </form>
        </div>
      </div>

      <div className="flex-1 p-6 max-w-4xl mx-auto w-full">
        {!hasSearched ? (
          <div className="h-64 flex flex-col items-center justify-center text-center opacity-50 mt-12">
            <BookOpen className="w-16 h-16 text-zinc-400 mb-4" />
            <p className="text-zinc-500 font-medium text-lg">Enter a query to explore the database</p>
          </div>
        ) : isLoading ? (
          <div className="space-y-4 animate-pulse mt-4">
             {[1, 2, 3].map(i => (
               <div key={i} className="bg-white dark:bg-zinc-900 p-6 rounded-2xl border border-zinc-100 dark:border-zinc-800 h-32">
                 <div className="h-5 bg-zinc-200 dark:bg-zinc-800 rounded w-3/4 mb-4"></div>
                 <div className="h-4 bg-zinc-200 dark:bg-zinc-800 rounded w-1/4 mb-2"></div>
                 <div className="h-4 bg-zinc-200 dark:bg-zinc-800 rounded w-1/2"></div>
               </div>
             ))}
          </div>
        ) : results.length === 0 ? (
          <div className="text-center py-20 text-zinc-500 font-medium text-lg">
            No results found for "{query}"
          </div>
        ) : (
          <div className="space-y-4">
            <div className="text-sm font-medium text-zinc-500 mb-4 px-1">
              Found {results.length} results using {method.toUpperCase()}
            </div>
            {results.map((doc) => (
              <div 
                key={doc.id}
                onClick={() => onOpenArticle(doc)}
                className="bg-white dark:bg-zinc-900 p-6 rounded-2xl border border-zinc-200 dark:border-zinc-800 hover:border-blue-400 dark:hover:border-blue-600 hover:shadow-md transition-all cursor-pointer group"
              >
                <div className="flex justify-between items-start gap-4 mb-2">
                  <h3 className="text-lg font-bold text-zinc-900 dark:text-zinc-100 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors leading-tight">
                    {doc.title}
                  </h3>
                  {doc.score && (
                    <span className="flex-shrink-0 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-green-50 text-green-700 dark:bg-green-900/30 dark:text-green-400 border border-green-100 dark:border-green-800/50">
                      {(doc.score * 100).toFixed(0)}% Match
                    </span>
                  )}
                </div>
                <p className="text-sm font-medium text-zinc-600 dark:text-zinc-400 mb-3">
                  {doc.authors.join(', ')} • {doc.year}
                </p>
                <p className="text-sm text-zinc-500 dark:text-zinc-500 line-clamp-2 leading-relaxed">
                  {doc.content}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
