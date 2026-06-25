# Database Migrations

This directory contains SQL migration scripts for the attendance system database.

## Migration Files

### 001_create_sessions_table.sql
Initial session management table creation.

### 002_convert_date_columns_to_bigint.sql
**Purpose:** Convert all date and time columns to bigint (Unix timestamps)

**Affected Tables:**
- `classroom`: `start_date`, `end_date`
- `attendance_session`: `session_date`
- `schedule`: `start_time`, `end_time`

**Reason:** The application uses Unix epoch timestamps (bigint) throughout the system for consistency and easier manipulation.

## How to Run Migrations

```bash
# Connect to database
psql -U attendance_user -d attendance

# Run migration
\i scripts/migrations/002_convert_date_columns_to_bigint.sql
```

## Verification

After running the migration, verify column types:

```sql
SELECT 
    table_name, 
    column_name, 
    data_type 
FROM information_schema.columns 
WHERE table_name IN ('classroom', 'attendance_session', 'schedule')
  AND column_name IN ('start_date', 'end_date', 'session_date', 'start_time', 'end_time')
ORDER BY table_name, column_name;
```

Expected result: All columns should show `data_type = 'bigint'`
