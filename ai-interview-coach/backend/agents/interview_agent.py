import json
import re
from typing import Any, Dict, List

from prompts.agent_prompts import INTERVIEW_QUESTIONS_PROMPT
from services.gemini_service import GeminiService

class InterviewAgent:
    def __init__(self):
        self.gemini = GeminiService()

    def generate_questions(self, parsed_resume: Dict[str, Any], job_desc: str) -> Dict[str, Any]:
        """
        Generates technical and behavioral/HR interview questions based on the candidate's profile.
        """
        prompt = INTERVIEW_QUESTIONS_PROMPT.format(
            parsed_resume=json.dumps(parsed_resume, ensure_ascii=False, indent=2),
            job_description=job_desc or ""
        )

        try:
            response_text = self.gemini.generate_content(prompt)
            parsed = json.loads(response_text)
            technical_questions = self._normalize_questions(parsed.get("technical_questions", []))
            hr_questions = self._normalize_questions(parsed.get("hr_questions", []))
        except Exception:
            technical_questions, hr_questions = self._fallback_questions(parsed_resume)

        return {
            "technical_questions": technical_questions,
            "hr_questions": hr_questions
        }

    def _normalize_questions(self, questions: Any) -> List[Dict[str, str]]:
        normalized: List[Dict[str, str]] = []
        if not isinstance(questions, list):
            return normalized

        for item in questions:
            if not isinstance(item, dict):
                continue
            q = str(item.get("q", "")).strip()
            a_guide = str(item.get("a_guide", "")).strip()
            if q:
                normalized.append({"q": q, "a_guide": a_guide or "Provide a strong answer highlighting relevant experience."})
        return normalized

    def _fallback_questions(self, parsed_resume: Dict[str, Any]) -> (List[Dict[str, str]], List[Dict[str, str]]):
        skills = self._extract_skills(parsed_resume)
        projects = self._extract_projects(parsed_resume)
        experience = self._extract_experience(parsed_resume)

        technical_questions = []
        if skills:
            top_skills = skills[:3]
            for skill in top_skills:
                technical_questions.append({
                    "q": f"Describe a project where you applied {skill} and what impact it had.",
                    "a_guide": f"Explain how you used {skill}, the challenges faced, and the result."
                })
        else:
            technical_questions.append({
                "q": "Describe a technical project you led and the outcome.",
                "a_guide": "Focus on your role, the technologies used, and measurable results."
            })

        technical_questions.append({
            "q": "How do you approach security and reliability when designing a cloud-based system?",
            "a_guide": "Mention identity, encryption, monitoring, automation, and best practices."
        })

        hr_questions = [
            {"q": "Tell me about yourself.", "a_guide": "Summarize your background, strengths, and what motivates you."},
            {"q": "Why should we hire you?", "a_guide": "Match your skills and experience to the role, and explain your unique value."},
            {"q": "What are your strengths and weaknesses?", "a_guide": "Share honest strengths with examples and a weakness you are improving."}
        ]

        if projects:
            technical_questions.append({
                "q": f"Tell me about the most challenging project you worked on: {projects[0]}",
                "a_guide": "Describe the challenge, your approach, and the final result."
            })

        if experience:
            technical_questions.append({
                "q": f"How did your experience with {experience[0]} prepare you for this role?",
                "a_guide": "Connect your previous responsibilities to the job's requirements."
            })

        return technical_questions, hr_questions

    def _extract_skills(self, parsed_resume: Dict[str, Any]) -> List[str]:
        skills = parsed_resume.get("skills", []) or []
        normalized = []
        if isinstance(skills, str):
            skills = [skills]
        for item in skills:
            if isinstance(item, dict):
                text = " ".join(str(value) for value in item.values() if value)
            else:
                text = str(item)
            normalized.extend([part.strip() for part in re.split(r",|;|\n", text) if part.strip()])
        return normalized

    def _extract_projects(self, parsed_resume: Dict[str, Any]) -> List[str]:
        projects = parsed_resume.get("projects", []) or []
        titles = []
        for item in projects:
            if isinstance(item, dict):
                title = item.get("title") or item.get("name") or ""
                if title:
                    titles.append(str(title).strip())
            else:
                titles.append(str(item).strip())
        return [title for title in titles if title]

    def _extract_experience(self, parsed_resume: Dict[str, Any]) -> List[str]:
        experience = parsed_resume.get("experience", []) or []
        entries = []
        for item in experience:
            if isinstance(item, dict):
                role = item.get("role") or item.get("title") or ""
                company = item.get("company") or item.get("organization") or ""
                if role and company:
                    entries.append(f"{role} at {company}")
                elif role:
                    entries.append(role)
            else:
                entries.append(str(item).strip())
        return [entry for entry in entries if entry]
