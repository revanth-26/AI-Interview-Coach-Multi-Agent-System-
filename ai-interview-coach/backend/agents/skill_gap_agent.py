import re
from typing import Any, Dict, List, Set

STOP_WORDS = {
    "and", "or", "the", "a", "an", "to", "for", "with", "in", "on", "of", "by", "at", "as",
    "from", "that", "this", "these", "those", "is", "are", "be", "been", "was", "were", "will",
    "can", "have", "has", "had", "using", "use", "experience", "including", "skills", "skill",
    "requirements", "required", "preferred", "good", "strong", "ability", "responsibilities", "responsibility",
    "work", "job", "role", "years", "year", "team"
}

class SkillGapAgent:
    def __init__(self):
        pass

    def analyze_gap(self, parsed_resume: Dict[str, Any], job_desc: str) -> Dict[str, Any]:
        """
        Identifies required skills missing from the resume skill set.
        """
        resume_skills = self._normalize_skill_list(parsed_resume.get("skills", []))
        jd_skills = self._extract_job_description_skills(job_desc)

        missing_skills = sorted(jd_skills - resume_skills)
        return {"missing_skills": missing_skills}

    def _normalize_skill(self, skill: str) -> str:
        normalized = str(skill).lower().strip()
        normalized = re.sub(r"[^a-z0-9#+./\- ]", " ", normalized)
        normalized = re.sub(r"\s+", " ", normalized)
        normalized = normalized.strip()
        return normalized

    def _normalize_skill_list(self, skills: Any) -> Set[str]:
        if not skills:
            return set()

        normalized_skills: Set[str] = set()
        if isinstance(skills, str):
            skills = [skills]

        for item in skills:
            if isinstance(item, dict):
                text = " ".join(str(value) for value in item.values() if value)
            else:
                text = str(item)
            for part in re.split(r",|;|\n", text):
                token = self._normalize_skill(part)
                if token and token not in STOP_WORDS:
                    normalized_skills.add(token)

        return normalized_skills

    def _extract_job_description_skills(self, job_desc: str) -> Set[str]:
        if not job_desc:
            return set()

        normalized = job_desc.replace("\r\n", "\n").replace("\r", "\n")
        sections = [section.strip() for section in re.split(r"\n{2,}", normalized) if section.strip()]
        raw_candidates: List[str] = []

        for section in sections:
            lower_section = section.lower()
            if any(keyword in lower_section for keyword in ["skills", "requirements", "qualifications", "experience", "expertise"]):
                raw_candidates.extend(re.split(r",|;|\n|\.|\(|\)", section))
            else:
                raw_candidates.extend(re.split(r",|;|\n", section))

        extracted: Set[str] = set()
        for candidate in raw_candidates:
            candidate_text = candidate.strip()
            if not candidate_text or len(candidate_text) < 2:
                continue
            normalized = self._normalize_skill(candidate_text)
            if normalized and normalized not in STOP_WORDS and not normalized.isdigit():
                extracted.add(normalized)

        return extracted
