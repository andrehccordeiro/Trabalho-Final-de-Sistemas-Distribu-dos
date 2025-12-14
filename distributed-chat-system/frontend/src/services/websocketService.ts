const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8002';

type ConnectionStatus = 'connected' | 'disconnected' | 'connecting';

export class WebSocketService {
  private ws: WebSocket | null = null;
  private userId: string;
  private onMessageCallback?: (message: any) => void;
  private onConnectionChangeCallback?: (status: ConnectionStatus) => void;
  private pingInterval?: ReturnType<typeof setInterval>;
  private reconnectTimeout?: ReturnType<typeof setTimeout>;
  private isManualDisconnect: boolean = false;
  private reconnectAttempts: number = 0;
  private maxReconnectAttempts: number = 10;
  private isConnecting: boolean = false;

  constructor(userId: string) {
    this.userId = userId;
  }

  connect() {
    // Evitar múltiplas tentativas de conexão simultâneas
    if (this.isConnecting || (this.ws && this.ws.readyState === WebSocket.OPEN)) {
      console.log('WebSocket já conectado ou conectando');
      return;
    }

    this.isConnecting = true;
    this.isManualDisconnect = false;
    this.notifyConnectionChange('connecting');

    try {
      this.ws = new WebSocket(`${WS_URL}/ws/${this.userId}`);
    } catch (error) {
      console.error('Erro ao criar WebSocket:', error);
      this.isConnecting = false;
      this.scheduleReconnect();
      return;
    }

    this.ws.onopen = () => {
      console.log('WebSocket conectado');
      this.isConnecting = false;
      this.reconnectAttempts = 0; // Reset contador de reconexão
      this.notifyConnectionChange('connected');

      // Limpar intervalo anterior se existir
      if (this.pingInterval) {
        clearInterval(this.pingInterval);
      }

      // Enviar ping a cada 25s para manter conexão (um pouco menos que 30s)
      this.pingInterval = setInterval(() => {
        if (this.ws?.readyState === WebSocket.OPEN) {
          try {
            this.ws.send(JSON.stringify({ type: 'ping' }));
          } catch (e) {
            console.error('Erro ao enviar ping:', e);
          }
        }
      }, 25000);
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type !== 'pong' && this.onMessageCallback) {
          this.onMessageCallback(data);
        }
      } catch (e) {
        console.error('Erro ao processar mensagem WebSocket:', e);
      }
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket erro:', error);
      this.isConnecting = false;
    };

    this.ws.onclose = (event) => {
      console.log('WebSocket desconectado, código:', event.code);
      this.isConnecting = false;
      this.notifyConnectionChange('disconnected');

      // Limpar intervalo de ping
      if (this.pingInterval) {
        clearInterval(this.pingInterval);
        this.pingInterval = undefined;
      }

      // Tentar reconectar se não foi desconexão manual
      if (!this.isManualDisconnect) {
        this.scheduleReconnect();
      }
    };
  }

  private scheduleReconnect() {
    if (this.isManualDisconnect) return;

    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.log('Máximo de tentativas de reconexão atingido');
      return;
    }

    // Backoff exponencial: 1s, 2s, 4s, 8s... até 30s
    const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
    this.reconnectAttempts++;

    console.log(`Tentando reconectar em ${delay/1000}s (tentativa ${this.reconnectAttempts})`);

    this.reconnectTimeout = setTimeout(() => {
      if (!this.isManualDisconnect) {
        this.connect();
      }
    }, delay);
  }

  private notifyConnectionChange(status: ConnectionStatus) {
    if (this.onConnectionChangeCallback) {
      this.onConnectionChangeCallback(status);
    }
  }

  onConnectionChange(callback: (status: ConnectionStatus) => void) {
    this.onConnectionChangeCallback = callback;
  }

  onMessage(callback: (message: any) => void) {
    this.onMessageCallback = callback;
  }

  sendTyping(targetUserId: string) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      try {
        this.ws.send(JSON.stringify({ type: 'typing', target_user_id: targetUserId }));
      } catch (e) {
        console.error('Erro ao enviar typing:', e);
      }
    }
  }

  // Método para forçar reconexão
  reconnect() {
    this.disconnect();
    this.isManualDisconnect = false;
    this.reconnectAttempts = 0;
    setTimeout(() => this.connect(), 500);
  }

  disconnect() {
    this.isManualDisconnect = true;
    this.isConnecting = false;

    // Limpar timers
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = undefined;
    }
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = undefined;
    }

    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}