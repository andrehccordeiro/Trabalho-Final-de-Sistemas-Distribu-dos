import axios from 'axios';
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
};