import re
from typing import Any, Dict, List, Set

STOP_WORDS = {
    "and", "or", "the", "a", "an", "to", "for", "with", "in", "on", "of", "by", "at", "as",
    "from", "that", "this", "these", "those", "is", "are", "be", "been", "was", "were", "will",
    "can", "have", "has", "had", "using", "use", "experience", "including", "skills", "skill",
    "requirements", "required", "preferred", "good", "strong", "ability", "responsibilities", "responsibility"
}

class JobMatchAgent:
    def __init__(self):
        pass

    def calculate_match(self, parsed_resume: Dict[str, Any], job_desc: str) -> Dict[str, Any]:
        """
        Calculates skill match percentage ratios between target and current qualifications.
        """
        resume_skills = self._normalize_skill_list(parsed_resume.get("skills", []))
        jd_skills = self._extract_job_description_skills(job_desc)

        if not jd_skills:
            return {"match_percentage": 0}

        matched_skills = {skill for skill in jd_skills if self._matches_any_resume_skill(skill, resume_skills)}
        match_percentage = round(len(matched_skills) / len(jd_skills) * 100)

        return {"match_percentage": match_percentage}

    def _normalize_skill(self, skill: str) -> str:
        normalized = skill.lower().strip()
        normalized = re.sub(r"[^a-z0-9#+./\- ]", " ", normalized)
        normalized = re.sub(r"\s+", " ", normalized)
        return normalized.strip()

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
        blocks = [block.strip() for block in re.split(r"\n{2,}", normalized) if block.strip()]
        skill_candidates: List[str] = []

        for block in blocks:
            lower_block = block.lower()
            if any(key in lower_block for key in ["skills", "requirements", "qualifications", "experience", "expertise"]):
                skill_candidates.extend(re.split(r",|;|\n|\.|\(|\)", block))
            else:
                skill_candidates.extend(re.split(r",|;|\n", block))

        extracted: Set[str] = set()
        for candidate in skill_candidates:
            candidate = candidate.strip()
            if not candidate or len(candidate) < 2:
                continue
            normalized = self._normalize_skill(candidate)
            if normalized and normalized not in STOP_WORDS and not normalized.isdigit():
                extracted.add(normalized)

        return extracted

    def _matches_any_resume_skill(self, jd_skill: str, resume_skills: Set[str]) -> bool:
        if not resume_skills:
            return False

        for resume_skill in resume_skills:
            if jd_skill == resume_skill:
                return True
            if jd_skill in resume_skill:
                return True
            if resume_skill in jd_skill:
                return True

        return False
