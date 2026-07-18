import re
from typing import Any, Dict, List, Set

STOP_WORDS = {
    "and", "or", "the", "a", "an", "to", "for", "with", "in", "on", "of", "by", "at", "as",
    "from", "that", "this", "these", "those", "is", "are", "be", "been", "was", "were", "will",
    "can", "have", "has", "had", "using", "use", "experience", "including", "including", "job",
    "role", "work", "skills", "skill", "requirements", "required", "prefer", "preferred", "good",
    "strong", "ability", "responsibilities", "responsibility"
}

class ATSAgent:
    def __init__(self):
        pass

    def evaluate(self, parsed_resume: Dict[str, Any], job_desc: str) -> Dict[str, Any]:
        """
        Calculates ATS scores and detects missing keywords.
        """
        if not job_desc or not isinstance(job_desc, str):
            return {
                "ats_score": 0,
                "missing_keywords": []
            }

        jd_keywords = self._extract_keywords(job_desc)
        matched_keywords = self._match_resume_keywords(parsed_resume, jd_keywords)

        total_keywords = len(jd_keywords)
        ats_score = 0
        if total_keywords > 0:
            ats_score = round(len(matched_keywords) / total_keywords * 100)

        return {
            "ats_score": ats_score,
            "missing_keywords": sorted(list(jd_keywords - matched_keywords))
        }

    def _extract_keywords(self, text: str) -> Set[str]:
        normalized = text.lower()
        normalized = re.sub(r"[\r\n]+", " ", normalized)
        normalized = re.sub(r"[^a-z0-9#+./\- ]", " ", normalized)
        tokens = [token.strip() for token in normalized.split() if token.strip()]

        keywords = [token for token in tokens if token not in STOP_WORDS and len(token) > 1]
        return set(keywords)

    def _match_resume_keywords(self, parsed_resume: Dict[str, Any], jd_keywords: Set[str]) -> Set[str]:
        resume_text = self._flatten_resume_text(parsed_resume)
        if not resume_text:
            return set()

        resume_text = resume_text.lower()
        matched: Set[str] = set()

        for keyword in jd_keywords:
            pattern = rf"\b{re.escape(keyword)}\b"
            if re.search(pattern, resume_text):
                matched.add(keyword)

        return matched

    def _flatten_resume_text(self, parsed_resume: Any) -> str:
        if parsed_resume is None:
            return ""

        if isinstance(parsed_resume, str):
            return parsed_resume

        if isinstance(parsed_resume, dict):
            parts = []
            for value in parsed_resume.values():
                parts.append(self._flatten_resume_text(value))
            return " ".join([part for part in parts if part])

        if isinstance(parsed_resume, list):
            parts = []
            for item in parsed_resume:
                parts.append(self._flatten_resume_text(item))
            return " ".join([part for part in parts if part])

        return str(parsed_resume)
