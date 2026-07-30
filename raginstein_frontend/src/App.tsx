import React, { useState, useEffect } from 'react';
import { MessageSquare, Search as SearchIcon, Upload, Atom, Plus, Trash2, Database, BookOpen } from 'lucide-react';
import { Chat } from './components/Chat';
import { Search } from './components/Search';
import { Ingestion } from './components/Ingestion';
import { ArticleDrawer } from './components/ArticleDrawer';
import { Article, ChatMessage, ChatThread } from './types';

const INITIAL_THREAD: ChatThread = {
  id: 'default',
  title: 'Nouvelle discussion',
  createdAt: Date.now(),
  messages: []
};

export default function App() {
  const [activeTab, setActiveTab] = useState<'chat' | 'search' | 'ingest'>('chat');
  const [stats, setStats] = useState({ total_papers: 0 });
  const [isLoadingChat, setIsLoadingChat] = useState(false);

  // Chat threads management
  const [threads, setThreads] = useState<ChatThread[]>(() => {
    try {
      const saved = localStorage.getItem('raginstein_threads');
      return saved ? JSON.parse(saved) : [INITIAL_THREAD];
    } catch {
      return [INITIAL_THREAD];
    }
  });

  const [activeThreadId, setActiveThreadId] = useState<string>(() => {
    try {
      const saved = localStorage.getItem('raginstein_active_thread');
      return saved || 'default';
    } catch {
      return 'default';
    }
  });

  // Drawer state
  const [selectedArticle, setSelectedArticle] = useState<Article | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);

  // Save threads to localStorage
  useEffect(() => {
    try {
      localStorage.setItem('raginstein_threads', JSON.stringify(threads));
      localStorage.setItem('raginstein_active_thread', activeThreadId);
    } catch (e) {
      console.error("LocalStorage save error:", e);
    }
  }, [threads, activeThreadId]);

  // Fetch stats on load
  useEffect(() => {
    fetch('/api/stats')
      .then(res => res.json())
      .then(data => setStats(data))
      .catch(console.error);
  }, [activeTab]);

  const activeThread = threads.find(t => t.id === activeThreadId) || threads[0] || INITIAL_THREAD;

  const createNewThread = () => {
    const newId = Date.now().toString();
    const newThread: ChatThread = {
      id: newId,
      title: 'Nouvelle discussion',
      createdAt: Date.now(),
      messages: []
    };
    setThreads(prev => [newThread, ...prev]);
    setActiveThreadId(newId);
    setActiveTab('chat');
  };

  const deleteThread = (e: React.MouseEvent, threadId: string) => {
    e.stopPropagation();
    if (threads.length <= 1) {
      // Reset default thread
      setThreads([INITIAL_THREAD]);
      setActiveThreadId('default');
      return;
    }
    const filtered = threads.filter(t => t.id !== threadId);
    setThreads(filtered);
    if (activeThreadId === threadId) {
      setActiveThreadId(filtered[0].id);
    }
  };

  const handleSendMessage = async (query: string) => {
    if (!query.trim() || isLoadingChat) return;

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: query
    };

    // Update title if first message
    const updatedTitle = activeThread.messages.length === 0 
      ? (query.length > 30 ? query.substring(0, 30) + '...' : query)
      : activeThread.title;

    setThreads(prev => prev.map(t => {
      if (t.id === activeThread.id) {
        return {
          ...t,
          title: updatedTitle,
          messages: [...t.messages, userMsg]
        };
      }
      return t;
    }));

    setIsLoadingChat(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });
      const data = await response.json();

      const assistantMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.answer || "Désolé, aucune réponse générée.",
        docs: data.docs || []
      };

      setThreads(prev => prev.map(t => {
        if (t.id === activeThread.id) {
          return {
            ...t,
            messages: [...t.messages, assistantMsg]
          };
        }
        return t;
      }));
    } catch (err) {
      console.error("Chat API error:", err);
      const errorMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: "Une erreur est survenue lors de la connexion au serveur RAGinstein."
      };
      setThreads(prev => prev.map(t => {
        if (t.id === activeThread.id) {
          return {
            ...t,
            messages: [...t.messages, errorMsg]
          };
        }
        return t;
      }));
    } finally {
      setIsLoadingChat(false);
    }
  };

  const openArticle = (article: Article) => {
    setSelectedArticle(article);
    setIsDrawerOpen(true);
  };

  return (
    <div className="flex h-screen bg-zinc-50 dark:bg-zinc-950 font-sans overflow-hidden">
      {/* Sidebar */}
      <aside className="w-20 md:w-64 bg-zinc-100/70 dark:bg-zinc-900/60 border-r border-zinc-200 dark:border-zinc-800 flex flex-col transition-all z-20 flex-shrink-0">
        {/* Brand */}
        <div className="p-4 md:p-5 flex items-center justify-between border-b border-zinc-200/60 dark:border-zinc-800/60">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-blue-600 rounded-xl flex items-center justify-center flex-shrink-0 shadow-md">
              <Atom className="w-5 h-5 text-white" />
            </div>
            <span className="font-bold text-lg tracking-tight hidden md:block text-zinc-900 dark:text-white">
              RAGinstein
            </span>
          </div>
        </div>

        {/* New Chat Button */}
        <div className="p-3 md:p-4">
          <button
            onClick={createNewThread}
            className="w-full flex items-center justify-center md:justify-start gap-3 px-4 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-medium transition-all shadow-sm hover:shadow group"
          >
            <Plus className="w-5 h-5 flex-shrink-0" />
            <span className="hidden md:block">Nouvelle discussion</span>
          </button>
        </div>

        {/* Navigation Tabs */}
        <nav className="px-3 md:px-4 py-2 space-y-1">
          <button 
            onClick={() => setActiveTab('chat')}
            className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl transition-all font-medium text-sm ${activeTab === 'chat' ? 'bg-white dark:bg-zinc-800 text-blue-600 dark:text-blue-400 shadow-sm' : 'text-zinc-500 hover:bg-zinc-200/50 dark:hover:bg-zinc-800/50 hover:text-zinc-900 dark:hover:text-zinc-200'}`}
          >
            <MessageSquare className="w-4 h-4 flex-shrink-0" />
            <span className="hidden md:block">Assistant Chat</span>
          </button>
          
          <button 
            onClick={() => setActiveTab('search')}
            className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl transition-all font-medium text-sm ${activeTab === 'search' ? 'bg-white dark:bg-zinc-800 text-blue-600 dark:text-blue-400 shadow-sm' : 'text-zinc-500 hover:bg-zinc-200/50 dark:hover:bg-zinc-800/50 hover:text-zinc-900 dark:hover:text-zinc-200'}`}
          >
            <SearchIcon className="w-4 h-4 flex-shrink-0" />
            <span className="hidden md:block">Découvrir / Search</span>
          </button>
          
          <button 
            onClick={() => setActiveTab('ingest')}
            className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl transition-all font-medium text-sm ${activeTab === 'ingest' ? 'bg-white dark:bg-zinc-800 text-blue-600 dark:text-blue-400 shadow-sm' : 'text-zinc-500 hover:bg-zinc-200/50 dark:hover:bg-zinc-800/50 hover:text-zinc-900 dark:hover:text-zinc-200'}`}
          >
            <Upload className="w-4 h-4 flex-shrink-0" />
            <span className="hidden md:block">Banque de données</span>
          </button>
        </nav>

        {/* History Section (Recent Chats) */}
        <div className="flex-1 overflow-y-auto px-3 md:px-4 py-4 space-y-1 border-t border-zinc-200/60 dark:border-zinc-800/60 mt-2">
          <div className="text-[11px] font-bold uppercase tracking-wider text-zinc-400 px-3 mb-2 hidden md:block">
            Historique des chats
          </div>
          {threads.map((thread) => (
            <div
              key={thread.id}
              onClick={() => {
                setActiveThreadId(thread.id);
                setActiveTab('chat');
              }}
              className={`group flex items-center justify-between px-3 py-2 rounded-lg cursor-pointer text-xs font-medium transition-all ${thread.id === activeThreadId && activeTab === 'chat' ? 'bg-zinc-200/80 dark:bg-zinc-800/90 text-zinc-900 dark:text-zinc-100 font-semibold' : 'text-zinc-500 hover:bg-zinc-200/40 dark:hover:bg-zinc-800/40 hover:text-zinc-800 dark:hover:text-zinc-300'}`}
            >
              <span className="truncate pr-2 hidden md:block">{thread.title}</span>
              <button
                onClick={(e) => deleteThread(e, thread.id)}
                className="opacity-0 group-hover:opacity-100 p-1 hover:text-red-500 transition-opacity hidden md:block"
                title="Supprimer la discussion"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>

        {/* Index Stats */}
        <div className="p-3 md:p-4 border-t border-zinc-200/60 dark:border-zinc-800/60">
          <div className="bg-white dark:bg-zinc-900/90 border border-zinc-200 dark:border-zinc-800 rounded-xl p-3 flex flex-col items-center md:items-start shadow-xs">
            <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 hidden md:block">
              Base d'articles
            </span>
            <div className="flex items-baseline gap-1.5 mt-0.5">
              <span className="text-lg font-bold text-blue-600 dark:text-blue-400">
                {stats.total_papers}
              </span>
              <span className="text-xs text-zinc-500 hidden md:block">articles indexés</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col h-full overflow-hidden bg-white dark:bg-zinc-950 relative">
        {activeTab === 'chat' && (
          <Chat 
            currentThread={activeThread}
            onSendMessage={handleSendMessage}
            onOpenArticle={openArticle}
            isLoading={isLoadingChat}
          />
        )}
        {activeTab === 'search' && <Search onOpenArticle={openArticle} />}
        {activeTab === 'ingest' && <Ingestion />}
      </main>

      {/* Article Reader Drawer */}
      <ArticleDrawer 
        isOpen={isDrawerOpen}
        article={selectedArticle}
        onClose={() => setIsDrawerOpen(false)}
      />
    </div>
  );
}
