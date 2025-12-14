import axios from 'axios';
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
};