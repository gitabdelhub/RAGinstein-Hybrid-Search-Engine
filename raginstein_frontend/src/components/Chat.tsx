import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Sparkles, ChevronRight, FileText, ExternalLink } from 'lucide-react';
import { ChatMessage, Article, ChatThread } from '../types';

interface ChatProps {
  currentThread: ChatThread | null;
  onSendMessage: (query: string) => Promise<void>;
  onOpenArticle: (article: Article) => void;
  isLoading: boolean;
}

const SUGGESTIONS = [
  "Explique-moi la tolérance aux pannes (fault tolerance).",
  "Quelles sont les différences entre Raft et Paxos ?",
  "Comment fonctionne le consistent hashing dans Dynamo ?"
];

export function Chat({ currentThread, onSendMessage, onOpenArticle, isLoading }: ChatProps) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messages = currentThread?.messages || [];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSubmit = async (e?: React.FormEvent, text?: string) => {
    e?.preventDefault();
    const query = text || input;
    if (!query.trim() || isLoading) return;

    setInput('');
    await onSendMessage(query);
  };

  const renderContentWithCitations = (content: string) => {
    const parts = content.split(/(\[\d+\])/g);
    return parts.map((part, i) => {
      if (part.match(/^\[\d+\]$/)) {
        return (
          <span 
            key={i} 
            className="inline-flex items-center justify-center px-1.5 py-0.5 ml-1 text-xs font-bold text-blue-700 bg-blue-100 rounded-md dark:bg-blue-900/60 dark:text-blue-300 border border-blue-200 dark:border-blue-700"
          >
            {part}
          </span>
        );
      }
      return <span key={i}>{part}</span>;
    });
  };

  return (
    <div className="flex flex-col h-full bg-white dark:bg-zinc-950 overflow-hidden">
      {/* Scrollable Chat Area */}
      <div className="flex-1 overflow-y-auto p-4 md:p-8 space-y-6 scroll-smooth">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center min-h-[70vh] max-w-2xl mx-auto text-center space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
            <div className="w-20 h-20 bg-blue-50 dark:bg-blue-900/30 rounded-3xl flex items-center justify-center shadow-inner">
              <Sparkles className="w-10 h-10 text-blue-600 dark:text-blue-400" />
            </div>
            <div className="space-y-3">
              <h1 className="text-3xl font-bold text-zinc-900 dark:text-zinc-100 tracking-tight">
                RAGinstein Research Assistant
              </h1>
              <p className="text-base text-zinc-600 dark:text-zinc-400 max-w-lg mx-auto leading-relaxed">
                Posez vos questions sur la banque d'articles scientifiques. Réponses en français ou en anglais, 100% sourcées et citées.
              </p>
            </div>

            <div className="grid grid-cols-1 gap-3 w-full max-w-xl mt-6">
              {SUGGESTIONS.map((suggestion, i) => (
                <button
                  key={i}
                  onClick={() => handleSubmit(undefined, suggestion)}
                  className="flex items-center justify-between p-4 bg-zinc-50 dark:bg-zinc-900/80 rounded-2xl border border-zinc-200/80 dark:border-zinc-800 hover:border-blue-400 dark:hover:border-blue-600 hover:shadow-md transition-all text-left group"
                >
                  <span className="text-zinc-800 dark:text-zinc-200 font-medium text-sm">{suggestion}</span>
                  <ChevronRight className="w-4 h-4 text-zinc-400 group-hover:text-blue-500 transition-colors" />
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto space-y-6 pb-6">
            {messages.map((msg) => (
              <div key={msg.id} className={`flex gap-4 ${msg.role === 'user' ? 'justify-end' : ''}`}>
                {msg.role === 'assistant' && (
                  <div className="w-9 h-9 rounded-xl bg-blue-100 dark:bg-blue-900/50 flex items-center justify-center flex-shrink-0 mt-1 shadow-sm">
                    <Bot className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                  </div>
                )}
                <div className={`max-w-[85%] ${msg.role === 'user' ? 'order-1' : 'order-2'}`}>
                  <div 
                    className={`px-5 py-4 rounded-2xl text-[15px] leading-relaxed whitespace-pre-wrap ${
                      msg.role === 'user' 
                        ? 'bg-blue-600 text-white dark:bg-blue-600 rounded-tr-xs shadow-sm font-medium' 
                        : 'bg-zinc-100/80 text-zinc-900 dark:bg-zinc-900 dark:text-zinc-100 border border-zinc-200/60 dark:border-zinc-800/80 rounded-tl-xs'
                    }`}
                  >
                    {msg.role === 'assistant' ? renderContentWithCitations(msg.content) : msg.content}
                  </div>
                  
                  {/* Referenced articles */}
                  {msg.role === 'assistant' && msg.docs && msg.docs.length > 0 && (
                    <div className="mt-4 space-y-2">
                      <div className="text-xs font-semibold uppercase tracking-wider text-zinc-400 px-1">
                        📚 Articles sources consultés :
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                        {msg.docs.map((doc, idx) => (
                          <div 
                            key={doc.id || idx}
                            onClick={() => onOpenArticle(doc)}
                            className="flex items-start gap-3 p-3 bg-white dark:bg-zinc-900/90 border border-zinc-200 dark:border-zinc-800 rounded-xl cursor-pointer hover:border-blue-500 dark:hover:border-blue-500 hover:shadow-md transition-all group"
                          >
                            <div className="w-6 h-6 rounded-lg bg-blue-50 dark:bg-blue-900/40 text-blue-600 dark:text-blue-400 flex items-center justify-center flex-shrink-0 text-xs font-bold mt-0.5">
                              {idx + 1}
                            </div>
                            <div className="flex-1 min-w-0">
                              <h4 className="text-xs font-bold text-zinc-900 dark:text-zinc-100 group-hover:text-blue-500 truncate">{doc.title}</h4>
                              <p className="text-[11px] text-zinc-500 dark:text-zinc-400 truncate mt-0.5">
                                {(doc.authors || []).join(', ')} {doc.year ? `• ${doc.year}` : ''}
                              </p>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="flex gap-4">
                <div className="w-9 h-9 rounded-xl bg-blue-100 dark:bg-blue-900/50 flex items-center justify-center flex-shrink-0 mt-1">
                  <Bot className="w-5 h-5 text-blue-600 dark:text-blue-400 animate-pulse" />
                </div>
                <div className="px-5 py-4 rounded-2xl bg-zinc-100 dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-tl-xs flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-blue-500 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 rounded-full bg-blue-500 animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 rounded-full bg-blue-500 animate-bounce" style={{ animationDelay: '300ms' }} />
                  <span className="text-xs text-zinc-400 ml-2 font-medium">Recherche & génération de la réponse...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Fixed Chat Bar */}
      <div className="p-4 md:p-6 bg-white/80 dark:bg-zinc-950/80 backdrop-blur-md border-t border-zinc-200/60 dark:border-zinc-900">
        <form onSubmit={handleSubmit} className="max-w-4xl mx-auto relative">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Posez votre question sur les articles..."
            className="w-full pl-5 pr-14 py-4 bg-zinc-100 dark:bg-zinc-900/90 border border-zinc-200/80 dark:border-zinc-800 rounded-2xl focus:ring-2 focus:ring-blue-500 focus:outline-none text-zinc-900 dark:text-zinc-100 placeholder-zinc-400 shadow-inner text-[15px]"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="absolute right-2.5 top-2.5 bottom-2.5 w-10 flex items-center justify-center bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-40 disabled:cursor-not-allowed transition-all shadow-sm"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
        <div className="text-center mt-2.5 text-[11px] text-zinc-400 font-medium">
          RAGinstein réponds dans votre langue en citant les articles de votre banque de données.
        </div>
      </div>
    </div>
  );
}
