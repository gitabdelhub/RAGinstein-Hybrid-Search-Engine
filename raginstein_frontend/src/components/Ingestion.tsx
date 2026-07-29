import React, { useState, useRef } from 'react';
import { UploadCloud, File, CheckCircle2, AlertCircle, Database } from 'lucide-react';

export function Ingestion() {
  const [isDragging, setIsDragging] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle');
  const [message, setMessage] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (selectedFile: File) => {
    const validTypes = ['application/pdf', 'text/plain'];
    if (!validTypes.includes(selectedFile.type)) {
      setStatus('error');
      setMessage('Invalid file type. Please upload a PDF or TXT file.');
      return;
    }
    setFile(selectedFile);
    setStatus('idle');
    setMessage('');
  };

  const handleUpload = async () => {
    if (!file) return;

    setStatus('uploading');
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData,
      });
      
      const data = await response.json();
      
      if (data.success) {
        setStatus('success');
        setMessage(data.message || 'File uploaded successfully.');
        setTimeout(() => {
          setFile(null);
          setStatus('idle');
        }, 3000);
      } else {
        setStatus('error');
        setMessage('Upload failed. Please try again.');
      }
    } catch (error) {
      setStatus('error');
      setMessage('Network error during upload.');
    }
  };

  return (
    <div className="flex-1 overflow-y-auto p-6 md:p-12 bg-white dark:bg-zinc-950 flex flex-col items-center justify-center">
      <div className="max-w-2xl w-full">
        <div className="text-center mb-10">
          <div className="w-16 h-16 bg-zinc-100 dark:bg-zinc-900 rounded-2xl flex items-center justify-center mx-auto mb-6">
            <Database className="w-8 h-8 text-zinc-900 dark:text-white" />
          </div>
          <h1 className="text-3xl font-bold text-zinc-900 dark:text-zinc-100 mb-3 tracking-tight">
            Data Ingestion
          </h1>
          <p className="text-lg text-zinc-500 font-medium">
            Upload scientific papers (PDF/TXT) to expand RAGinstein's knowledge base.
          </p>
        </div>

        <div 
          className={`border-2 border-dashed rounded-3xl p-12 transition-all text-center
            ${isDragging 
              ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/10 scale-[1.02]' 
              : 'border-zinc-300 dark:border-zinc-800 hover:border-zinc-400 dark:hover:border-zinc-700 bg-zinc-50 dark:bg-zinc-900/50'
            }`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          {file ? (
            <div className="flex flex-col items-center">
              <div className="w-16 h-16 bg-blue-100 dark:bg-blue-900/30 rounded-2xl flex items-center justify-center mb-4">
                <File className="w-8 h-8 text-blue-600 dark:text-blue-400" />
              </div>
              <p className="font-semibold text-zinc-900 dark:text-zinc-100 mb-1">{file.name}</p>
              <p className="text-sm text-zinc-500 mb-6">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
              
              {status === 'idle' && (
                <div className="flex gap-3">
                  <button 
                    onClick={() => setFile(null)}
                    className="px-6 py-2.5 rounded-xl font-medium text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-800 transition-colors"
                  >
                    Cancel
                  </button>
                  <button 
                    onClick={handleUpload}
                    className="px-6 py-2.5 rounded-xl font-medium bg-blue-600 text-white hover:bg-blue-700 transition-colors shadow-sm"
                  >
                    Process & Index
                  </button>
                </div>
              )}
              
              {status === 'uploading' && (
                <div className="flex flex-col items-center text-blue-600 dark:text-blue-400 font-medium">
                  <div className="w-6 h-6 border-2 border-current border-t-transparent rounded-full animate-spin mb-3"></div>
                  Uploading & chunking...
                </div>
              )}
              
              {status === 'success' && (
                <div className="flex items-center text-green-600 dark:text-green-500 font-medium">
                  <CheckCircle2 className="w-5 h-5 mr-2" />
                  {message}
                </div>
              )}
              
              {status === 'error' && (
                <div className="flex items-center text-red-600 dark:text-red-500 font-medium">
                  <AlertCircle className="w-5 h-5 mr-2" />
                  {message}
                </div>
              )}
            </div>
          ) : (
            <>
              <div className="w-20 h-20 bg-white dark:bg-zinc-800 shadow-sm rounded-full flex items-center justify-center mx-auto mb-6">
                <UploadCloud className="w-10 h-10 text-zinc-400" />
              </div>
              <h3 className="text-xl font-semibold text-zinc-900 dark:text-zinc-100 mb-2">
                Drag and drop your files here
              </h3>
              <p className="text-zinc-500 mb-8 max-w-sm mx-auto">
                Supported formats: PDF, TXT. Files will be automatically chunked and embedded.
              </p>
              <input 
                type="file" 
                ref={fileInputRef}
                onChange={(e) => e.target.files && handleFileSelect(e.target.files[0])}
                className="hidden"
                accept=".pdf,.txt"
              />
              <button 
                onClick={() => fileInputRef.current?.click()}
                className="px-8 py-3 bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 font-medium rounded-xl hover:bg-zinc-800 dark:hover:bg-zinc-100 transition-all shadow-sm hover:shadow"
              >
                Browse Files
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
