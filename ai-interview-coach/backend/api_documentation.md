# AI Interview Coach API Documentation

Base path: `/api/v1`

## Authentication

### POST /auth/signup
Registers a new user profile using Firebase token data.

Request:
- Header: `Authorization: Bearer <firebase_token>`
- Body: none

Response (201):
```json
{
  "id": "firebase-uid",
  "email": "user@example.com",
  "created_at": "2026-07-14T12:34:56"
}
```

### POST /auth/login
Validates the incoming Firebase token and returns a success status.

Request:
- Header: `Authorization: Bearer <firebase_token>`
- Body: none

Response (200):
```json
{
  "status": "success",
  "message": "Login successful"
}
```

## Resume

### POST /resume/upload
Uploads a resume file and parses its content.

Request:
- Content-Type: `multipart/form-data`
- Field: `file` (PDF or DOCX)
- Header: `Authorization: Bearer <firebase_token>`

Response (201):
```json
{
  "id": 1,
  "user_id": "firebase-uid",
  "filename": "resume.pdf",
  "s3_url": "https://...",
  "parsed_content": {
    "name": "Jane Doe",
    "skills": ["Python", "AWS", "Docker"],
    "education": [],
    "certifications": [],
    "projects": [],
    "experience": []
  },
  "created_at": "2026-07-14T12:34:56"
}
```

## Job Description

### POST /job/upload
Stores a target job description

Request:
- Content-Type: `application/json`
- Body:
```json
{
  "title": "Senior Cloud Engineer",
  "raw_text": "Looking for AWS, Terraform, Kubernetes, CI/CD experience..."
}
```

Response (201):
```json
{
  "id": 1,
  "user_id": "guest_usr",
  "title": "Senior Cloud Engineer",
  "raw_text": "Looking for AWS, Terraform, Kubernetes, CI/CD experience...",
  "created_at": "2026-07-14T12:34:56"
}
```

## Analysis

### POST /analysis/run
Runs the multi-agent analysis pipeline and generates a report.

Request:
- Content-Type: `application/json`
- Body:
```json
{
  "resume_id": 1,
  "job_description_id": 1
}
```

Response (201):
```json
{
  "id": 1,
  "user_id": "guest_usr",
  "resume_id": 1,
  "job_description_id": 1,
  "ats_score": 82,
  "match_percentage": 78,
  "missing_keywords": ["Terraform", "Kubernetes"],
  "missing_skills": ["Cloud Architecture", "CI/CD"],
  "improvement_suggestions": [
    "Add or strengthen the following skills..."
  ],
  "technical_questions": [
    {"q": "Explain the AWS shared responsibility model.", "a_guide": "Describe..."}
  ],
  "hr_questions": [
    {"q": "Tell me about a time you solved a difficult problem.", "a_guide": "Use STAR..."}
  ],
  "learning_roadmap": {
    "Week 1": "Docker fundamentals",
    "Week 2": "Terraform provisioning"
  },
  "created_at": "2026-07-14T12:34:56"
}
```

## Reports

### GET /report/{id}
Returns the specified report.

Response (200):
```json
{
  "id": 1,
  "user_id": "guest_usr",
  "resume_id": 1,
  "job_description_id": 1,
  "ats_score": 82,
  "match_percentage": 78,
  "missing_keywords": ["Terraform", "Kubernetes"],
  "missing_skills": ["Cloud Architecture", "CI/CD"],
  "improvement_suggestions": ["Add or strengthen the following skills..."],
  "technical_questions": [{"q": "Explain the AWS shared responsibility model.", "a_guide": "Describe..."}],
  "hr_questions": [{"q": "Tell me about a time you solved a difficult problem.", "a_guide": "Use STAR..."}],
  "learning_roadmap": {"Week 1": "Docker fundamentals"},
  "created_at": "2026-07-14T12:34:56"
}
```

### GET /report/user/reports
Returns the list of reports for the current user.

Response (200):
```json
[
  {
    "id": 1,
    "user_id": "guest_usr",
    "resume_id": 1,
    "job_description_id": 1,
    "ats_score": 82,
    "match_percentage": 78,
    "missing_keywords": ["Terraform"],
    "missing_skills": ["Cloud Architecture"],
    "improvement_suggestions": ["Add or strengthen the following skills..."],
    "technical_questions": [{"q": "...", "a_guide": "..."}],
    "hr_questions": [{"q": "...", "a_guide": "..."}],
    "learning_roadmap": {"Week 1": "Docker fundamentals"},
    "created_at": "2026-07-14T12:34:56"
  }
]
```
