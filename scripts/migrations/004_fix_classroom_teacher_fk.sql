-- Migration: Fix classroom.teacher_id foreign key to reference teacher_profile
-- Purpose: Correct the FK relationship - teacher_id should point to teacher_profile.id, not user.id
-- Date: 2026-02-08

-- ============================================================
-- DROP EXISTING FOREIGN KEY CONSTRAINT
-- ============================================================

ALTER TABLE classroom 
  DROP CONSTRAINT IF EXISTS users_classroom;

-- ============================================================
-- CREATE NEW FOREIGN KEY TO TEACHER_PROFILE
-- ============================================================

ALTER TABLE classroom 
  ADD CONSTRAINT teacher_profile_classroom 
  FOREIGN KEY (teacher_id) 
  REFERENCES teacher_profile (id) 
  ON DELETE RESTRICT;

-- ============================================================
-- VERIFICATION
-- ============================================================

-- Verify the new constraint
SELECT
    tc.constraint_name,
    tc.table_name,
    kcu.column_name,
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
  ON tc.constraint_name = kcu.constraint_name
  AND tc.table_schema = kcu.table_schema
JOIN information_schema.constraint_column_usage AS ccu
  ON ccu.constraint_name = tc.constraint_name
  AND ccu.table_schema = tc.table_schema
WHERE tc.constraint_type = 'FOREIGN KEY'
  AND tc.table_name = 'classroom'
  AND kcu.column_name = 'teacher_id';
