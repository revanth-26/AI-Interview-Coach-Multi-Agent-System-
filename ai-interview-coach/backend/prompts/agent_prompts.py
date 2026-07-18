# Reusable Prompts for Gemini API Agents

RESUME_PARSER_PROMPT = """
You are an expert Resume Parser agent. Your task is to extract structured details from the following resume text.
Output MUST be a valid JSON matching this schema:
{
  "name": "Full name of user",
  "skills": ["Skill 1", "Skill 2"],
  "education": [{"degree": "...", "institution": "...", "year": "..."}],
  "certifications": ["Cert 1", "Cert 2"],
  "projects": [{"title": "...", "description": "..."}],
  "experience": [{"role": "...", "company": "...", "years": "..."}]
}

Resume Text:
{resume_text}
"""

ATS_EVALUATION_PROMPT = """
You are an ATS (Applicant Tracking System) expert. Compare the parsed resume profile against the job description.
Your goal is to extract key target words, match skills, and detect missing keywords.
Output MUST be a valid JSON matching this schema:
{
  "ats_score": 0, // Integer between 0 and 100
  "missing_keywords": ["Keyword 1", "Keyword 2"]
}

Parsed Resume:
{parsed_resume}

Job Description:
{job_description}
"""

INTERVIEW_QUESTIONS_PROMPT = """
You are a Senior Technical Recruiter and Engineering Manager. Based on the candidate's skills, experience, and projects, generate relevant technical and HR interview questions.
Output MUST be a valid JSON matching this schema:
{
  "technical_questions": [
    {"q": "The question string", "a_guide": "Ideal response keywords and criteria"}
  ],
  "hr_questions": [
    {"q": "The question string", "a_guide": "What traits to look for in the response"}
  ]
}

Provide strong technical questions for the candidate's background and include realistic HR questions.
Use examples such as AWS, Python, Java, Cloud, Security in the technical section.
Use examples such as Tell me about yourself, Why should we hire you?, Strengths and weaknesses in the HR section.

Parsed Resume:
{parsed_resume}

Job Description:
{job_description}
"""

ROADMAP_GENERATION_PROMPT = """
You are a Dev Education Specialist. Design a dynamic weekly curriculum/roadmap to cover the skill gaps.
Output MUST be a valid JSON matching this schema:
{
  "Week 1": "Details of what to learn and resources to use",
  "Week 2": "Details...",
  ...
}

Missing Skills:
{missing_skills}
"""
