-- Migration: Convert date and time columns to bigint (Unix timestamps)
-- Purpose: Ensure all date/time fields use epoch timestamps for consistency
-- Date: 2026-02-08

-- ============================================================
-- CLASSROOM TABLE
-- ============================================================

-- Convert start_date from date to bigint
-- If column has data, convert existing dates to epoch timestamps
ALTER TABLE classroom 
  ALTER COLUMN start_date TYPE bigint 
  USING CASE 
    WHEN start_date IS NOT NULL 
    THEN EXTRACT(EPOCH FROM start_date)::bigint 
    ELSE 0 
  END;

-- Convert end_date from date to bigint
ALTER TABLE classroom 
  ALTER COLUMN end_date TYPE bigint 
  USING CASE 
    WHEN end_date IS NOT NULL 
    THEN EXTRACT(EPOCH FROM end_date)::bigint 
    ELSE 0 
  END;

-- ============================================================
-- ATTENDANCE_SESSION TABLE
-- ============================================================

-- Convert session_date from date to bigint
ALTER TABLE attendance_session 
  ALTER COLUMN session_date TYPE bigint 
  USING CASE 
    WHEN session_date IS NOT NULL 
    THEN EXTRACT(EPOCH FROM session_date)::bigint 
    ELSE 0 
  END;

-- ============================================================
-- SCHEDULE TABLE
-- ============================================================

-- Convert start_time from time to bigint
-- Note: time values are converted to seconds since midnight
ALTER TABLE schedule 
  ALTER COLUMN start_time TYPE bigint 
  USING CASE 
    WHEN start_time IS NOT NULL 
    THEN EXTRACT(EPOCH FROM (CURRENT_DATE + start_time))::bigint 
    ELSE 0 
  END;

-- Convert end_time from time to bigint
ALTER TABLE schedule 
  ALTER COLUMN end_time TYPE bigint 
  USING CASE 
    WHEN end_time IS NOT NULL 
    THEN EXTRACT(EPOCH FROM (CURRENT_DATE + end_time))::bigint 
    ELSE 0 
  END;

-- ============================================================
-- VERIFICATION
-- ============================================================

-- Verify column types
SELECT 
    table_name, 
    column_name, 
    data_type 
FROM information_schema.columns 
WHERE table_name IN ('classroom', 'attendance_session', 'schedule')
  AND column_name IN ('start_date', 'end_date', 'session_date', 'start_time', 'end_time')
ORDER BY table_name, column_name;
