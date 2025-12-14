import React, { useState, useEffect, useRef } from 'react';
import { chatService } from '../services/chatService';
import { WebSocketService } from '../services/websocketService';
import { Message } from '../types';
import './Chat.css';

// Lista de usuários disponíveis com seus UUIDs
const AVAILABLE_USERS = [
  { id: '7777b2a1-6907-4240-9963-66fd27641e0c', username: 'alice', avatar: '👩' },
  { id: '1bd11a6e-cc8b-498b-8c47-f7109ad43ae3', username: 'bob', avatar: '👨' },
  { id: '168c363b-e5d8-4899-9104-cfb260d8719e', username: 'carol', avatar: '👩‍💼' },
];

interface ChatProps {
  user: any;
  onLogout: () => void;
}

const Chat: React.FC<ChatProps> = ({ user, onLogout }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isTyping, setIsTyping] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'disconnected' | 'connecting'>('connecting');

  // Filtrar o usuário atual da lista de usuários disponíveis
  const otherUsers = AVAILABLE_USERS.filter(u => u.id !== user.id);
  const [selectedUser, setSelectedUser] = useState<{ id: string; username: string; avatar: string } | null>(
    otherUsers.length > 0 ? otherUsers[0] : null
  );
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocketService | null>(null);
  const wsConnectedRef = useRef<boolean>(false);
  const selectedUserRef = useRef(selectedUser);

  // Mantém referência atualizada do usuário selecionado
  useEffect(() => {
    selectedUserRef.current = selectedUser;
  }, [selectedUser]);

  // Efeito para carregar histórico de mensagens quando muda o usuário selecionado
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token || !selectedUser) return;

    setIsLoading(true);
    setError(null);

    // Carregar histórico de mensagens
    chatService.getConversation(selectedUser.id, token)
      .then(msgs => {
        setMessages(msgs.reverse());
        setIsLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError('Não foi possível carregar as mensagens');
        setIsLoading(false);
      });
  }, [selectedUser]);

  // Efeito separado para WebSocket (só conecta uma vez)
  useEffect(() => {
    if (wsConnectedRef.current) return;

    wsRef.current = new WebSocketService(user.id);
    wsRef.current.connect();
    wsConnectedRef.current = true;

    wsRef.current.onConnectionChange((status) => {
      setConnectionStatus(status);
    });

    wsRef.current.onMessage((data) => {
      if (data.type === 'new_message') {
        const newMsg = data.data as Message;
        const currentSelectedUser = selectedUserRef.current;

        // Só adiciona se for da conversa atual (com o usuário selecionado)
        if (currentSelectedUser &&
            (newMsg.sender_id === currentSelectedUser.id ||
             newMsg.receiver_id === currentSelectedUser.id)) {
          setMessages(prev => {
            // Verifica se a mensagem já existe (evita duplicatas)
            if (prev.some(m => m.id === newMsg.id)) {
              return prev;
            }
            return [...prev, newMsg];
          });
        }
      } else if (data.type === 'typing') {
        const currentSelectedUser = selectedUserRef.current;
        if (currentSelectedUser && data.user_id === currentSelectedUser.id) {
          setIsTyping(true);
          setTimeout(() => setIsTyping(false), 2000);
        }
      }
    });

    return () => {
      wsRef.current?.disconnect();
      wsConnectedRef.current = false;
    };
  }, [user.id]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!newMessage.trim() || !selectedUser || isSending) return;

    const token = localStorage.getItem('token');
    if (!token) return;

    setIsSending(true);
    setError(null);

    try {
      const message = await chatService.sendMessage(selectedUser.id, newMessage, token);
      // Adiciona a mensagem apenas se ainda não existir (evita duplicação com WebSocket)
      setMessages(prev => {
        if (prev.some(m => m.id === message.id)) {
          return prev;
        }
        return [...prev, message];
      });
      setNewMessage('');
    } catch (error: any) {
      console.error('Erro ao enviar mensagem:', error);
      setError('Falha ao enviar mensagem. Tente novamente.');
    } finally {
      setIsSending(false);
    }
  };

  // Função para forçar reconexão
  const handleReconnect = () => {
    if (wsRef.current) {
      wsRef.current.reconnect();
    }
  };

  // Obter o avatar do usuário atual
  const currentUserAvatar = AVAILABLE_USERS.find(u => u.id === user.id)?.avatar || '👤';

  return (
    <div className="chat-container">
      <div className="chat-header">
        <div className="chat-title">
          <div className="chat-title-info">
            <h2>💬 Chat com {selectedUser?.avatar} {selectedUser?.username || 'Ninguém'}</h2>
            <div className={`connection-status ${connectionStatus}`} onClick={connectionStatus === 'disconnected' ? handleReconnect : undefined}>
              <span className="status-dot"></span>
              {connectionStatus === 'connected' ? 'Online' :
               connectionStatus === 'connecting' ? 'Conectando...' :
               <span className="reconnect-hint">Offline - Clique para reconectar</span>}
            </div>
          </div>
          <select
            value={selectedUser?.id || ''}
            onChange={(e) => {
              const selected = otherUsers.find(u => u.id === e.target.value);
              setSelectedUser(selected || null);
              setMessages([]); // Limpar mensagens ao trocar de usuário
            }}
            className="user-select"
          >
            {otherUsers.map(u => (
              <option key={u.id} value={u.id}>{u.avatar} {u.username}</option>
            ))}
          </select>
        </div>
        <div className="user-info">
          <div className="current-user">
            <span className="user-avatar">{currentUserAvatar}</span>
            <span className="user-name">{user.username}</span>
          </div>
          <button onClick={onLogout} className="logout-btn">
            <span>🚪</span> Sair
          </button>
        </div>
      </div>

      <div className="messages-container">
        {isLoading ? (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Carregando mensagens...</p>
          </div>
        ) : messages.length === 0 ? (
          <div className="empty-messages">
            <span className="empty-icon">💬</span>
            <p>Nenhuma mensagem ainda.</p>
            <p className="empty-hint">Comece uma conversa com {selectedUser?.username}!</p>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`message ${msg.sender_id === user.id ? 'sent' : 'received'}`}
            >
              <div className="message-bubble">
                <div className="message-content">{msg.content}</div>
                <div className="message-time">
                  {new Date(msg.created_at).toLocaleTimeString('pt-BR', {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </div>
              </div>
            </div>
          ))
        )}
        {isTyping && (
          <div className="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button onClick={() => setError(null)}>✕</button>
        </div>
      )}

      <div className="message-input">
        <input
          type="text"
          placeholder="Digite sua mensagem..."
          value={newMessage}
          onChange={(e) => setNewMessage(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
          disabled={isSending || connectionStatus === 'disconnected'}
        />
        <button
          onClick={handleSendMessage}
          disabled={isSending || !newMessage.trim() || connectionStatus === 'disconnected'}
          className={isSending ? 'sending' : ''}
        >
          {isSending ? (
            <span className="btn-loading"></span>
          ) : (
            <>📤 Enviar</>
          )}
        </button>
      </div>
    </div>
  );
};

export default Chat;