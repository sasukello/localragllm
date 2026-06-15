import React, { useState, useRef, useEffect } from 'react';
import { Send, Loader } from 'lucide-react';
import MessageList from './MessageList';
import ragService from '../services/api';
import { Message } from '../App';

interface ChatProps {
  conversation: any;
  onUpdateConversation: (conv: any) => void;
}

const Chat: React.FC<ChatProps> = ({ conversation, onUpdateConversation }) => {
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [conversation.messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input.trim(),
      timestamp: new Date(),
    };

    // Add user message
    const updatedConv = {
      ...conversation,
      messages: [...conversation.messages, userMessage],
      title: conversation.messages.length === 0 ? input.trim().slice(0, 50) : conversation.title,
    };
    onUpdateConversation(updatedConv);
    setInput('');
    setIsLoading(true);

    try {
      // Send query to API
      const response = await ragService.query({
        question: input.trim(),
        include_sources: true,
        max_tokens: 300,  // Limitar respuesta para ser más rápido
        temperature: 0.3, // Reducir creatividad para más velocidad
        top_k: 3,         // Menos documentos para consultar
      });

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.answer,
        sources: response.sources?.map(s => ({
          filename: s.filename,
          score: s.score,
          content_preview: s.content_preview,
        })),
        timestamp: new Date(),
      };

      // Add assistant message
      onUpdateConversation({
        ...updatedConv,
        messages: [...updatedConv.messages, assistantMessage],
      });
    } catch (error) {
      console.error('Error:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Lo siento, ocurrió un error al procesar tu pregunta. Por favor, intenta de nuevo.',
        timestamp: new Date(),
      };
      
      onUpdateConversation({
        ...updatedConv,
        messages: [...updatedConv.messages, errorMessage],
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [input]);

  return (
    <div className="flex-1 flex flex-col">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        <MessageList messages={conversation.messages} />
        {isLoading && (
          <div className="flex flex-col items-center justify-center py-4 space-y-2">
            <Loader className="w-6 h-6 animate-spin text-text-secondary" />
            <div className="text-sm text-text-secondary text-center">
              <p>Procesando tu consulta...</p>
              <p className="text-xs">Esto puede tomar 30-60 segundos con mistral:7b</p>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="border-t border-border-color p-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex items-end gap-4">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Haz una pregunta sobre tus documentos..."
              className="flex-1 resize-none bg-message-bg text-text-primary placeholder-text-secondary rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-accent min-h-[52px] max-h-48"
              rows={1}
              disabled={isLoading}
            />
            <button
              type="submit"
              disabled={!input.trim() || isLoading}
              className="p-3 bg-accent hover:bg-accent/90 disabled:bg-accent/50 disabled:cursor-not-allowed rounded-lg transition-colors"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
          <p className="mt-2 text-xs text-text-secondary text-center">
            Los datos se procesan localmente usando tus documentos PDF
          </p>
        </div>
      </form>
    </div>
  );
};

export default Chat;
