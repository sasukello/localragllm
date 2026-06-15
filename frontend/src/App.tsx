import React, { useState, useEffect } from 'react';
import Chat from './components/Chat';
import Sidebar from './components/Sidebar';
import { Menu } from 'lucide-react';
import ragService from './services/api';

interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: Date;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  sources?: Array<{
    filename: string;
    score: number;
    content_preview: string;
  }>;
  timestamp: Date;
}

function App() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null);

  useEffect(() => {
    // Check API health
    ragService.checkHealth()
      .then(() => setIsHealthy(true))
      .catch(() => setIsHealthy(false));

    // Load saved conversations from localStorage
    const saved = localStorage.getItem('ragConversations');
    if (saved) {
      const parsed = JSON.parse(saved);
      setConversations(parsed.map((conv: any) => ({
        ...conv,
        createdAt: new Date(conv.createdAt),
        messages: conv.messages.map((msg: any) => ({
          ...msg,
          timestamp: new Date(msg.timestamp)
        }))
      })));
    }
  }, []);

  const saveConversations = (convs: Conversation[]) => {
    localStorage.setItem('ragConversations', JSON.stringify(convs));
    setConversations(convs);
  };

  const createNewConversation = () => {
    const newConv: Conversation = {
      id: Date.now().toString(),
      title: 'Nueva conversación',
      messages: [],
      createdAt: new Date()
    };
    const updated = [newConv, ...conversations];
    saveConversations(updated);
    setCurrentConversation(newConv);
  };

  const updateConversation = (conv: Conversation) => {
    const updated = conversations.map(c => c.id === conv.id ? conv : c);
    saveConversations(updated);
    setCurrentConversation(conv);
  };

  const deleteConversation = (id: string) => {
    const updated = conversations.filter(c => c.id !== id);
    saveConversations(updated);
    if (currentConversation?.id === id) {
      setCurrentConversation(null);
    }
  };

  return (
    <div className="flex h-full">
      {/* Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        conversations={conversations}
        currentConversation={currentConversation}
        onSelectConversation={setCurrentConversation}
        onNewConversation={createNewConversation}
        onDeleteConversation={deleteConversation}
      />

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-border-color">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 hover:bg-hover-bg rounded-lg transition-colors"
          >
            <Menu className="w-5 h-5" />
          </button>
          
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${
              isHealthy === null ? 'bg-yellow-500' : 
              isHealthy ? 'bg-green-500' : 'bg-red-500'
            }`} />
            <span className="text-sm text-text-secondary">
              {isHealthy === null ? 'Conectando...' : 
               isHealthy ? 'Sistema activo' : 'Sistema offline'}
            </span>
          </div>
        </div>

        {/* Chat Component */}
        {currentConversation ? (
          <Chat
            conversation={currentConversation}
            onUpdateConversation={updateConversation}
          />
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center">
              <h1 className="text-4xl font-bold mb-4">Local LLM RAG Chat</h1>
              <p className="text-text-secondary mb-8">
                Haz preguntas sobre tus documentos PDF
              </p>
              <button
                onClick={createNewConversation}
                className="px-6 py-3 bg-accent hover:bg-accent/90 rounded-lg font-medium transition-colors"
              >
                Nueva conversación
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;










