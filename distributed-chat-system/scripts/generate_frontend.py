#!/usr/bin/env python3
"""Script para gerar arquivos do frontend React"""
import os
from pathlib import Path

BASE_DIR = Path("/home/claude/distributed-chat-system/frontend")

FILES = {
    "tsconfig.json": '''{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "allowSyntheticDefaultImports": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "noFallthroughCasesInSwitch": true,
    "module": "esnext",
    "moduleResolution": "node",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx"
  },
  "include": ["src"]
}''',

    "public/index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#000000" />
    <meta name="description" content="Sistema de Chat Distribuído" />
    <title>Chat Distribuído</title>
</head>
<body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
</body>
</html>''',

    "src/index.tsx": '''import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);''',

    "src/index.css": '''* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background: #f5f5f5;
}

code {
  font-family: source-code-pro, Menlo, Monaco, Consolas, 'Courier New', monospace;
}''',

    "src/App.tsx": '''import React, { useState, useEffect } from 'react';
import './App.css';
import Login from './pages/Login';
import Chat from './pages/Chat';
import { authService } from './services/authService';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState<any>(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      authService.getCurrentUser(token)
        .then(userData => {
          setUser(userData);
          setIsAuthenticated(true);
        })
        .catch(() => {
          localStorage.removeItem('token');
        });
    }
  }, []);

  const handleLogin = (userData: any, token: string) => {
    setUser(userData);
    setIsAuthenticated(true);
    localStorage.setItem('token', token);
  };

  const handleLogout = () => {
    setUser(null);
    setIsAuthenticated(false);
    localStorage.removeItem('token');
  };

  return (
    <div className="App">
      {!isAuthenticated ? (
        <Login onLogin={handleLogin} />
      ) : (
        <Chat user={user} onLogout={handleLogout} />
      )}
    </div>
  );
}

export default App;''',

    "src/App.css": '''.App {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}''',

    "src/types/index.ts": '''export interface User {
  id: string;
  username: string;
  email: string;
  full_name?: string;
  avatar_url?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: string;
  sender_id: string;
  receiver_id: string;
  content: string;
  message_type: string;
  is_read: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  full_name?: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}''',

    "src/services/authService.ts": '''import axios from 'axios';
import { LoginRequest, RegisterRequest, TokenResponse, User } from '../types';

const API_URL = process.env.REACT_APP_AUTH_API_URL || 'http://localhost:8001';

export const authService = {
  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await axios.post(`${API_URL}/auth/login`, data);
    return response.data;
  },

  async register(data: RegisterRequest): Promise<User> {
    const response = await axios.post(`${API_URL}/auth/register`, data);
    return response.data;
  },

  async getCurrentUser(token: string): Promise<User> {
    const response = await axios.get(`${API_URL}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  }
};''',

    "src/services/chatService.ts": '''import axios from 'axios';
import { Message } from '../types';

const API_URL = process.env.REACT_APP_CHAT_API_URL || 'http://localhost:8002';

export const chatService = {
  async sendMessage(
    receiverId: string,
    content: string,
    token: string
  ): Promise<Message> {
    const response = await axios.post(
      `${API_URL}/messages`,
      {
        receiver_id: receiverId,
        content,
        message_type: 'text'
      },
      {
        headers: { Authorization: `Bearer ${token}` }
      }
    );
    return response.data;
  },

  async getConversation(
    otherUserId: string,
    token: string,
    skip: number = 0,
    limit: number = 50
  ): Promise<Message[]> {
    const response = await axios.get(
      `${API_URL}/conversations/${otherUserId}?skip=${skip}&limit=${limit}`,
      {
        headers: { Authorization: `Bearer ${token}` }
      }
    );
    return response.data;
  }
};''',

    "src/services/websocketService.ts": '''const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8002';

export class WebSocketService {
  private ws: WebSocket | null = null;
  private userId: string;
  private onMessageCallback?: (message: any) => void;

  constructor(userId: string) {
    this.userId = userId;
  }

  connect() {
    this.ws = new WebSocket(`${WS_URL}/ws/${this.userId}`);
    
    this.ws.onopen = () => {
      console.log('WebSocket conectado');
      // Enviar ping a cada 30s para manter conexão
      setInterval(() => {
        if (this.ws?.readyState === WebSocket.OPEN) {
          this.ws.send(JSON.stringify({ type: 'ping' }));
        }
      }, 30000);
    };

    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (this.onMessageCallback) {
        this.onMessageCallback(data);
      }
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket erro:', error);
    };

    this.ws.onclose = () => {
      console.log('WebSocket desconectado');
      // Tentar reconectar após 3 segundos
      setTimeout(() => this.connect(), 3000);
    };
  }

  onMessage(callback: (message: any) => void) {
    this.onMessageCallback = callback;
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}''',

    "src/pages/Login.tsx": '''import React, { useState } from 'react';
import { authService } from '../services/authService';
import './Login.css';

interface LoginProps {
  onLogin: (user: any, token: string) => void;
}

const Login: React.FC<LoginProps> = ({ onLogin }) => {
  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isRegister) {
        await authService.register({
          username,
          email,
          password,
          full_name: fullName || undefined
        });
        alert('Registro realizado! Faça login agora.');
        setIsRegister(false);
      } else {
        const response = await authService.login({ username, password });
        onLogin(response.user, response.access_token);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Erro ao processar requisição');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>💬 Chat Distribuído</h1>
        <h2>{isRegister ? 'Criar Conta' : 'Login'}</h2>
        
        {error && <div className="error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />

          {isRegister && (
            <>
              <input
                type="email"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
              <input
                type="text"
                placeholder="Nome Completo (opcional)"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />
            </>
          )}

          <input
            type="password"
            placeholder="Senha"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? 'Processando...' : (isRegister ? 'Registrar' : 'Entrar')}
          </button>
        </form>

        <p className="toggle-mode">
          {isRegister ? 'Já tem conta? ' : 'Não tem conta? '}
          <button onClick={() => setIsRegister(!isRegister)}>
            {isRegister ? 'Fazer Login' : 'Registrar'}
          </button>
        </p>

        <div className="test-users">
          <p><strong>Usuários de teste:</strong></p>
          <ul>
            <li>alice / alice123</li>
            <li>bob / bob123</li>
            <li>carol / carol123</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default Login;''',

    "src/pages/Login.css": '''.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  padding: 20px;
}

.login-card {
  background: white;
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  max-width: 400px;
  width: 100%;
}

.login-card h1 {
  text-align: center;
  margin-bottom: 10px;
  color: #667eea;
}

.login-card h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

.login-card form {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.login-card input {
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 16px;
}

.login-card button[type="submit"] {
  padding: 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  transition: background 0.3s;
}

.login-card button[type="submit"]:hover {
  background: #5568d3;
}

.login-card button[type="submit"]:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.error {
  background: #fee;
  color: #c33;
  padding: 10px;
  border-radius: 6px;
  margin-bottom: 15px;
  text-align: center;
}

.toggle-mode {
  text-align: center;
  margin-top: 20px;
  color: #666;
}

.toggle-mode button {
  background: none;
  border: none;
  color: #667eea;
  cursor: pointer;
  text-decoration: underline;
  font-size: inherit;
}

.test-users {
  margin-top: 30px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 6px;
  font-size: 14px;
}

.test-users ul {
  list-style: none;
  padding-left: 0;
  margin: 10px 0 0 0;
}

.test-users li {
  padding: 5px 0;
  font-family: monospace;
}''',

    "src/pages/Chat.tsx": '''import React, { useState, useEffect, useRef } from 'react';
import { chatService } from '../services/chatService';
import { WebSocketService } from '../services/websocketService';
import { Message } from '../types';
import './Chat.css';

interface ChatProps {
  user: any;
  onLogout: () => void;
}

const Chat: React.FC<ChatProps> = ({ user, onLogout }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const [selectedUser] = useState('alice'); // Hardcoded para demonstração
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocketService | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) return;

    // Carregar histórico de mensagens
    if (selectedUser) {
      chatService.getConversation(selectedUser, token)
        .then(msgs => setMessages(msgs.reverse()))
        .catch(console.error);
    }

    // Conectar WebSocket
    wsRef.current = new WebSocketService(user.id);
    wsRef.current.connect();
    wsRef.current.onMessage((data) => {
      if (data.type === 'new_message') {
        setMessages(prev => [...prev, data.data]);
      }
    });

    return () => {
      wsRef.current?.disconnect();
    };
  }, [user.id, selectedUser]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!newMessage.trim()) return;

    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      const message = await chatService.sendMessage(selectedUser, newMessage, token);
      setMessages(prev => [...prev, message]);
      setNewMessage('');
    } catch (error) {
      console.error('Erro ao enviar mensagem:', error);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>💬 Chat com {selectedUser}</h2>
        <div className="user-info">
          <span>{user.username}</span>
          <button onClick={onLogout}>Sair</button>
        </div>
      </div>

      <div className="messages-container">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`message ${msg.sender_id === user.id ? 'sent' : 'received'}`}
          >
            <div className="message-content">{msg.content}</div>
            <div className="message-time">
              {new Date(msg.created_at).toLocaleTimeString()}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div className="message-input">
        <input
          type="text"
          placeholder="Digite sua mensagem..."
          value={newMessage}
          onChange={(e) => setNewMessage(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
        />
        <button onClick={handleSendMessage}>Enviar</button>
      </div>
    </div>
  );
};

export default Chat;''',

    "src/pages/Chat.css": '''.chat-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 800px;
  margin: 0 auto;
  background: white;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #667eea;
  color: white;
}

.user-info {
  display: flex;
  gap: 15px;
  align-items: center;
}

.user-info button {
  padding: 8px 16px;
  background: rgba(255,255,255,0.2);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
}

.message {
  margin-bottom: 15px;
  display: flex;
  flex-direction: column;
}

.message.sent {
  align-items: flex-end;
}

.message.received {
  align-items: flex-start;
}

.message-content {
  padding: 12px 16px;
  border-radius: 18px;
  max-width: 70%;
  word-wrap: break-word;
}

.message.sent .message-content {
  background: #667eea;
  color: white;
}

.message.received .message-content {
  background: #e4e6eb;
  color: #333;
}

.message-time {
  font-size: 12px;
  color: #888;
  margin-top: 4px;
}

.message-input {
  display: flex;
  gap: 10px;
  padding: 20px;
  border-top: 1px solid #ddd;
}

.message-input input {
  flex: 1;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 24px;
  font-size: 16px;
}

.message-input button {
  padding: 12px 24px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 24px;
  cursor: pointer;
}

.message-input button:hover {
  background: #5568d3;
}''',
}

for filepath, content in FILES.items():
    full_path = BASE_DIR / filepath
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Criado: {filepath}")

print("\n🎉 Frontend criado com sucesso!")
