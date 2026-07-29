import React from 'react';
import { X, ExternalLink, Download } from 'lucide-react';
import { Article } from '../types';

interface ArticleDrawerProps {
  article: Article | null;
  isOpen: boolean;
  onClose: () => void;
}

export function ArticleDrawer({ article, isOpen, onClose }: ArticleDrawerProps) {
  if (!isOpen || !article) return null;

  return (
    <>
      <div 
        className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40 transition-opacity"
        onClick={onClose}
      />
      <div 
        className={`fixed inset-y-0 right-0 w-full md:w-[600px] bg-white dark:bg-zinc-900 shadow-2xl z-50 transform transition-transform duration-300 ease-in-out ${isOpen ? 'translate-x-0' : 'translate-x-full'} overflow-y-auto border-l border-zinc-200 dark:border-zinc-800`}
      >
        <div className="p-6 h-full flex flex-col">
          <div className="flex justify-between items-start mb-6">
            <h2 className="text-xl font-semibold text-zinc-900 dark:text-zinc-100 pr-8 leading-snug">
              {article.title}
            </h2>
            <button 
              onClick={onClose}
              className="p-2 bg-zinc-100 dark:bg-zinc-800 rounded-full hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors text-zinc-500 dark:text-zinc-400"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          <div className="mb-6 space-y-2">
            <div className="text-sm font-medium text-zinc-600 dark:text-zinc-300">
              {article.authors.join(', ')} • {article.year}
            </div>
            {article.score && (
              <div className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300">
                Relevance: {(article.score * 100).toFixed(1)}%
              </div>
            )}
          </div>

          <div className="flex gap-3 mb-8">
            {article.url && (
              <a 
                href={article.url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-2 px-4 py-2 bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 rounded-lg text-sm font-medium hover:bg-zinc-800 dark:hover:bg-zinc-100 transition-colors"
              >
                <ExternalLink className="w-4 h-4" />
                View Source
              </a>
            )}
            <button className="flex items-center gap-2 px-4 py-2 bg-zinc-100 dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100 rounded-lg text-sm font-medium hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
              <Download className="w-4 h-4" />
              Download PDF
            </button>
          </div>

          <div className="flex-1">
            <h3 className="text-sm font-semibold text-zinc-900 dark:text-zinc-100 uppercase tracking-wider mb-4">
              Abstract / Content
            </h3>
            <div className="prose dark:prose-invert max-w-none text-zinc-600 dark:text-zinc-300 text-sm leading-relaxed">
              {article.content}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
