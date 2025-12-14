-- Inicialização do banco de dados para o sistema de chat distribuído

-- Tabela de usuários
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    avatar_url VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Tabela de mensagens (histórico persistido)
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sender_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    receiver_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    message_type VARCHAR(20) DEFAULT 'text',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Tabela de conversas (cache de última mensagem por conversa)
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user1_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user2_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    last_message_id UUID REFERENCES messages(id) ON DELETE SET NULL,
    last_message_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user1_id, user2_id),
    CHECK (user1_id < user2_id) -- Garantir ordem única
);

-- Índices para otimização de consultas
CREATE INDEX IF NOT EXISTS idx_messages_sender ON messages(sender_id);
CREATE INDEX IF NOT EXISTS idx_messages_receiver ON messages(receiver_id);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_conversations_user1 ON conversations(user1_id);
CREATE INDEX IF NOT EXISTS idx_conversations_user2 ON conversations(user2_id);
CREATE INDEX IF NOT EXISTS idx_conversations_last_message ON conversations(last_message_at DESC);

-- Trigger para atualizar updated_at automaticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_messages_updated_at BEFORE UPDATE ON messages
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_conversations_updated_at BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Inserir usuários de teste com UUIDs fixos para corresponder ao frontend
INSERT INTO users (id, username, email, password_hash, full_name) VALUES
    ('7777b2a1-6907-4240-9963-66fd27641e0c', 'alice', 'alice@example.com', '$2b$12$fK8xnhWL01.HDCxk2X0xRuDYj7Zakrbbng01rZe.O3OLaqiZXanOy', 'Alice Silva'), -- senha: alice123
    ('1bd11a6e-cc8b-498b-8c47-f7109ad43ae3', 'bob', 'bob@example.com', '$2b$12$45CIU8lqO7m453N7RT1i8ulWh2NlSUEnhNsaZ9Cr65dD5Rthe3Eua', 'Bob Santos'), -- senha: bob123
    ('168c363b-e5d8-4899-9104-cfb260d8719e', 'carol', 'carol@example.com', '$2b$12$k29OFOCTWvp1KEYM6r7iiOFOS8Iz6p4xaPpqU0oot2UF4m.UQiR/O', 'Carol Oliveira') -- senha: carol123
ON CONFLICT (id) DO UPDATE SET updated_at = NOW();

COMMENT ON TABLE users IS 'Tabela de usuários do sistema';
COMMENT ON TABLE messages IS 'Tabela de mensagens privadas entre usuários';
COMMENT ON TABLE conversations IS 'Tabela de conversas (cache de última mensagem)';
