import React, { useState } from 'react';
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

export default Login;