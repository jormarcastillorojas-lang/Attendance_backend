-- Migration: Create sessions table
-- Description: Tabla para almacenar sesiones de usuario activas
-- Date: 2026-02-07

-- Create sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    created_at BIGINT NOT NULL,
    updated_at BIGINT NOT NULL,
    CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) 
        REFERENCES "user"(id) ON DELETE CASCADE
);