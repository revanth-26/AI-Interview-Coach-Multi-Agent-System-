-- PostgreSQL schema for AI Interview Coach

CREATE TABLE users (
  id TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX ix_users_email ON users(email);

CREATE TABLE resumes (
  id SERIAL PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  filename TEXT NOT NULL,
  s3_url TEXT NOT NULL,
  parsed_content JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX ix_resumes_user_id ON resumes(user_id);
CREATE INDEX ix_resumes_created_at ON resumes(created_at);

CREATE TABLE job_descriptions (
  id SERIAL PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT,
  raw_text TEXT NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX ix_job_descriptions_user_id ON job_descriptions(user_id);
CREATE INDEX ix_job_descriptions_created_at ON job_descriptions(created_at);

CREATE TABLE reports (
  id SERIAL PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  resume_id INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
  job_description_id INTEGER REFERENCES job_descriptions(id) ON DELETE SET NULL,
  ats_score INTEGER NOT NULL,
  match_percentage INTEGER NOT NULL,
  missing_keywords JSONB NOT NULL,
  missing_skills JSONB NOT NULL,
  improvement_suggestions JSONB NOT NULL,
  technical_questions JSONB NOT NULL,
  hr_questions JSONB NOT NULL,
  learning_roadmap JSONB NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX ix_reports_user_id ON reports(user_id);
CREATE INDEX ix_reports_resume_id ON reports(resume_id);
CREATE INDEX ix_reports_job_description_id ON reports(job_description_id);
CREATE INDEX ix_reports_created_at ON reports(created_at);
