CREATE EXTENSION IF NOT EXISTS "pgcrypto";


CREATE TYPE classroom_status AS ENUM('Active', 'Completed');


CREATE TYPE attendance_status AS ENUM('present', 'absentee', 'justified');


CREATE TYPE session_status AS ENUM('open', 'finished');


CREATE TYPE token_status AS ENUM('unused', 'used', 'expired');


CREATE TYPE delegation_status AS ENUM('pending', 'used', 'expired');


CREATE TABLE "user"(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  first_name varchar(100) NOT NULL,
  last_name varchar(100) NOT NULL,
  documentation_id varchar(30) NOT NULL,
  phone varchar(20) NOT NULL,
  email varchar(255) NOT NULL,
  "password" varchar(255) NOT NULL,
  rol_id uuid NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT user_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX uq_user_email ON "user"(email NULLS LAST);


CREATE UNIQUE INDEX uq_user_documentation_id ON "user"(documentation_id NULLS LAST);


CREATE UNIQUE INDEX uq_user_phone ON "user"(phone NULLS LAST);

CREATE TABLE classroom(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  teacher_id uuid NOT NULL,
  course_class_id uuid NOT NULL,
  status classroom_status NOT NULL DEFAULT 'Active',
  finished bigint,
  start_date date NOT NULL,
  end_date date NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT classroom_pkey PRIMARY KEY(id)
);

CREATE TABLE course_class(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  "name" varchar(100) NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  CONSTRAINT course_class_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX up_course_class_name ON course_class("name" NULLS LAST);

CREATE TABLE classroom_user(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  student_id uuid NOT NULL,
  classroom_id uuid NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT classroom_user_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX uq_student_classroom ON classroom_user(student_id NULLS LAST, classroom_id NULLS LAST);

CREATE TABLE attendance(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  classroom_user_id uuid NOT NULL,
  attendance_session_id uuid NOT NULL,
  check_in bigint NOT NULL,
  status attendance_status NOT NULL DEFAULT 'present',
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT attendance_pkey PRIMARY KEY(id)
);

CREATE TABLE attendance_session(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  session_date date NOT NULL,
  status session_status NOT NULL DEFAULT 'open',
  start_time bigint NOT NULL,
  end_time bigint NOT NULL,
  classroom_id uuid NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT attendance_session_pkey PRIMARY KEY(id)
);

CREATE TABLE teacher_profile(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL,
  degree_id uuid NOT NULL,
  specialization json NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  CONSTRAINT teacher_profile_pkey PRIMARY KEY(id)
);

CREATE TABLE schedule(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  day_of_week text NOT NULL,
  start_time time NOT NULL,
  end_time time NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  classroom_id uuid NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT schedule_pkey PRIMARY KEY(id)
);

CREATE TABLE degree(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  "name" varchar(100) NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  CONSTRAINT degree_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX up_degree_name ON degree("name" NULLS LAST);

CREATE TABLE registration_tokens(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  token_value varchar(128) NOT NULL,
  id_number varchar(30) NOT NULL,
  status token_status NOT NULL DEFAULT 'unused',
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  expires_at bigint NOT NULL,
  user_id uuid,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT registration_tokens_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX uq_registration_tokens_token_value ON registration_tokens(token_value NULLS LAST);

CREATE TABLE session_delegations(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  auth_token varchar(128) NOT NULL DEFAULT gen_random_uuid(),
  status delegation_status NOT NULL DEFAULT 'pending',
  attendance_session_id uuid NOT NULL,
  user_id uuid NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  created_by uuid NOT NULL,
  updated_by uuid NOT NULL,
  CONSTRAINT session_delegations_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX up_session_delegations_auth_token ON session_delegations(auth_token NULLS LAST);

CREATE TABLE rol(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  "name" varchar(100) NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  CONSTRAINT rol_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX up_rol_name ON rol("name" NULLS LAST);

CREATE TABLE permissions(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  "name" varchar(100) NOT NULL,
  created_at bigint NOT NULL,
  updated_at bigint NOT NULL,
  CONSTRAINT permissions_pkey PRIMARY KEY(id)
);

CREATE UNIQUE INDEX up_permissions_name ON permissions("name" NULLS LAST);

CREATE TABLE rol_permissions(
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  rol_id uuid NOT NULL,
  permissions_id uuid NOT NULL,
  CONSTRAINT rol_permissions_pkey PRIMARY KEY(id)
);


ALTER TABLE classroom ADD CONSTRAINT "course/Class_classroom" FOREIGN KEY (course_class_id) REFERENCES course_class (id) ON DELETE Restrict;
ALTER TABLE classroom_user ADD CONSTRAINT users_classroom_users FOREIGN KEY (student_id) REFERENCES "user" (id) ON DELETE Cascade;
ALTER TABLE classroom_user ADD CONSTRAINT classroom_classroom_users FOREIGN KEY (classroom_id) REFERENCES classroom (id) ON DELETE Cascade;
ALTER TABLE classroom ADD CONSTRAINT users_classroom FOREIGN KEY (teacher_id) REFERENCES "user" (id) ON DELETE Restrict;
ALTER TABLE attendance ADD CONSTRAINT classroom_users_attendance FOREIGN KEY (classroom_user_id) REFERENCES classroom_user (id);
ALTER TABLE attendance ADD CONSTRAINT attendance_session_attendance FOREIGN KEY (attendance_session_id) REFERENCES attendance_session (id) ON DELETE Cascade;
ALTER TABLE teacher_profile ADD CONSTRAINT users_teacher_profiles FOREIGN KEY (user_id) REFERENCES "user" (id) ON DELETE Cascade ON UPDATE Cascade;
ALTER TABLE schedule ADD CONSTRAINT classroom_schedule FOREIGN KEY (classroom_id) REFERENCES classroom (id) ON DELETE Cascade;
ALTER TABLE attendance_session ADD CONSTRAINT classroom_attendance_session FOREIGN KEY (classroom_id) REFERENCES classroom (id) ON DELETE Cascade ON UPDATE Cascade;
ALTER TABLE teacher_profile ADD CONSTRAINT degree_teacher_profile FOREIGN KEY (degree_id) REFERENCES degree (id);
ALTER TABLE registration_tokens ADD CONSTRAINT user_registration_tokens FOREIGN KEY (user_id) REFERENCES "user" (id);
ALTER TABLE session_delegations ADD CONSTRAINT attendance_session_session_delegations FOREIGN KEY (attendance_session_id) REFERENCES attendance_session (id) ON DELETE Cascade ON UPDATE Cascade;
ALTER TABLE session_delegations ADD CONSTRAINT user_session_delegations FOREIGN KEY (user_id) REFERENCES "user" (id) ON DELETE Restrict;
ALTER TABLE rol_permissions ADD CONSTRAINT permissions_rol_permissions FOREIGN KEY (permissions_id) REFERENCES permissions (id) ON DELETE Cascade;
ALTER TABLE rol_permissions ADD CONSTRAINT rol_rol_permissions FOREIGN KEY (rol_id) REFERENCES rol (id) ON DELETE Cascade;
ALTER TABLE "user" ADD CONSTRAINT rol_user FOREIGN KEY (rol_id) REFERENCES rol (id) ON DELETE Restrict;


ALTER TABLE registration_tokens ADD CONSTRAINT fk_tokens_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE registration_tokens ADD CONSTRAINT fk_tokens_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE classroom_user ADD CONSTRAINT fk_classroom_user_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE classroom_user ADD CONSTRAINT fk_classroom_user_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE attendance ADD CONSTRAINT fk_attendance_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE attendance ADD CONSTRAINT fk_attendance_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE classroom ADD CONSTRAINT fk_classroom_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE classroom ADD CONSTRAINT fk_classroom_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE schedule ADD CONSTRAINT fk_schedule_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE schedule ADD CONSTRAINT fk_schedule_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE attendance_session ADD CONSTRAINT fk_attendance_session_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE attendance_session ADD CONSTRAINT fk_attendance_session_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE session_delegations ADD CONSTRAINT fk_session_delegations_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE session_delegations ADD CONSTRAINT fk_session_delegations_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);
ALTER TABLE "user" ADD CONSTRAINT fk_user_created_by FOREIGN KEY (created_by) REFERENCES "user" (id);
ALTER TABLE "user" ADD CONSTRAINT fk_user_user_updated_by FOREIGN KEY (updated_by) REFERENCES "user" (id);

