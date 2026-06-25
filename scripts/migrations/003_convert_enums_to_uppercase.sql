-- Migration: Convert all ENUM types to use uppercase values
-- Purpose: Standardize ENUM values to uppercase for consistency
-- Date: 2026-02-08

-- ============================================================
-- DROP EXISTING ENUM TYPES (in correct order to avoid FK issues)
-- ============================================================

-- First, drop columns that use the ENUMs
ALTER TABLE classroom DROP COLUMN status;
ALTER TABLE attendance_session DROP COLUMN status;
ALTER TABLE attendance DROP COLUMN status;
ALTER TABLE registration_tokens DROP COLUMN status;
ALTER TABLE session_delegations DROP COLUMN status;

-- Now drop the ENUM types
DROP TYPE IF EXISTS classroom_status CASCADE;
DROP TYPE IF EXISTS session_status CASCADE;
DROP TYPE IF EXISTS attendance_status CASCADE;
DROP TYPE IF EXISTS token_status CASCADE;
DROP TYPE IF EXISTS delegation_status CASCADE;

-- ============================================================
-- CREATE NEW ENUM TYPES WITH UPPERCASE VALUES
-- ============================================================

CREATE TYPE classroom_status AS ENUM('ACTIVE', 'COMPLETED');
CREATE TYPE session_status AS ENUM('OPEN', 'FINISHED');
CREATE TYPE attendance_status AS ENUM('PRESENT', 'ABSENTEE', 'JUSTIFIED');
CREATE TYPE token_status AS ENUM('UNUSED', 'USED', 'EXPIRED');
CREATE TYPE delegation_status AS ENUM('PENDING', 'USED', 'EXPIRED');

-- ============================================================
-- RECREATE COLUMNS WITH NEW ENUM TYPES
-- ============================================================

-- classroom table
ALTER TABLE classroom 
  ADD COLUMN status classroom_status NOT NULL DEFAULT 'ACTIVE';

-- attendance_session table
ALTER TABLE attendance_session 
  ADD COLUMN status session_status NOT NULL DEFAULT 'OPEN';

-- attendance table
ALTER TABLE attendance 
  ADD COLUMN status attendance_status NOT NULL DEFAULT 'PRESENT';

-- registration_tokens table
ALTER TABLE registration_tokens 
  ADD COLUMN status token_status NOT NULL DEFAULT 'UNUSED';

-- session_delegations table
ALTER TABLE session_delegations 
  ADD COLUMN status delegation_status NOT NULL DEFAULT 'PENDING';

-- ============================================================
-- VERIFICATION
-- ============================================================

-- Verify ENUM types
SELECT 
    t.typname AS enum_name,
    e.enumlabel AS enum_value
FROM pg_type t 
JOIN pg_enum e ON t.oid = e.enumtypid  
WHERE t.typname IN ('classroom_status', 'session_status', 'attendance_status', 'token_status', 'delegation_status')
ORDER BY t.typname, e.enumsortorder;
