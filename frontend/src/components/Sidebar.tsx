import React from 'react';
import { Plus, MessageSquare, Trash2, Upload } from 'lucide-react';

interface SidebarProps {
  isOpen: boolean;
  conversations: any[];
  currentConversation: any;
  onSelectConversation: (conv: any) => void;
  onNewConversation: () => void;
  onDeleteConversation: (id: string) => void;
}

const Sidebar: React.FC<SidebarProps> = ({
  isOpen,
  conversations,
  currentConversation,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
}) => {
  const [uploadingFile, setUploadingFile] = React.useState(false);

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploadingFile(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const response = await fetch('/api/documents/upload', {
        method: 'POST',
        body: formData,
      });
      
      if (response.ok) {
        alert('Documento cargado exitosamente');
      } else {
        alert('Error al cargar el documento');
      }
    } catch (error) {
      console.error('Error uploading file:', error);
      alert('Error al cargar el documento');
    } finally {
      setUploadingFile(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="w-64 bg-sidebar-bg border-r border-border-color flex flex-col">
      {/* New Chat Button */}
      <div className="p-4">
        <button
          onClick={onNewConversation}
          className="w-full flex items-center gap-3 px-4 py-3 bg-hover-bg hover:bg-message-bg rounded-lg transition-colors"
        >
          <Plus className="w-5 h-5" />
          <span>Nueva conversación</span>
        </button>
      </div>

      {/* Upload Document Button */}
      <div className="px-4 pb-4">
        <label className="w-full flex items-center gap-3 px-4 py-3 bg-hover-bg hover:bg-message-bg rounded-lg transition-colors cursor-pointer">
          <Upload className="w-5 h-5" />
          <span>{uploadingFile ? 'Cargando...' : 'Cargar PDF'}</span>
          <input
            type="file"
            accept=".pdf"
            onChange={handleFileUpload}
            disabled={uploadingFile}
            className="hidden"
          />
        </label>
      </div>

      {/* Conversations List */}
      <div className="flex-1 overflow-y-auto px-4">
        <h3 className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-2">
          Conversaciones
        </h3>
        <div className="space-y-2">
          {conversations.map((conv) => (
            <div
              key={conv.id}
              className={`group flex items-center gap-3 px-3 py-2 rounded-lg cursor-pointer transition-colors ${
                currentConversation?.id === conv.id
                  ? 'bg-message-bg'
                  : 'hover:bg-hover-bg'
              }`}
              onClick={() => onSelectConversation(conv)}
            >
              <MessageSquare className="w-4 h-4 flex-shrink-0" />
              <span className="flex-1 truncate text-sm">{conv.title}</span>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  onDeleteConversation(conv.id);
                }}
                className="opacity-0 group-hover:opacity-100 p-1 hover:bg-hover-bg rounded transition-opacity"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-border-color">
        <p className="text-xs text-text-secondary text-center">
          Local LLM RAG System
        </p>
      </div>
    </div>
  );
};

export default Sidebar;










