from typing import Any, Dict, List

class ReportAgent:
    def __init__(self):
        pass

    def consolidate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Consolidates outputs from ATS, job matching, skill gap, interview, and roadmap agents.
        """
        ats_result = state.get("ats_result", {})
        match_result = state.get("match_result", {})
        gap_result = state.get("gap_result", {})
        interview_result = state.get("interview_result", {})
        roadmap_result = state.get("roadmap_result", {})
        parsed_resume = state.get("parsed_resume", {}) or {}

        return {
            "ats_score": ats_result.get("ats_score", 0),
            "match_percentage": match_result.get("match_percentage", 0),
            "missing_keywords": ats_result.get("missing_keywords", []),
            "missing_skills": gap_result.get("missing_skills", []),
            "improvement_suggestions": self._build_improvement_suggestions(parsed_resume, ats_result, gap_result),
            "technical_questions": interview_result.get("technical_questions", []),
            "hr_questions": interview_result.get("hr_questions", []),
            "learning_roadmap": roadmap_result or {}
        }

    def _build_improvement_suggestions(self, parsed_resume: Dict[str, Any], ats_result: Dict[str, Any], gap_result: Dict[str, Any]) -> List[str]:
        suggestions: List[str] = []
        missing_skills = gap_result.get("missing_skills", []) or []
        missing_keywords = ats_result.get("missing_keywords", []) or []

        if missing_skills:
            suggestions.append(
                "Add or strengthen the following skills on your resume: " + ", ".join(missing_skills[:5]) + "."
            )

        if missing_keywords:
            suggestions.append(
                "Include relevant job description keywords like " + ", ".join(missing_keywords[:5]) + " in your resume summary and experience bullet points."
            )

        skills = parsed_resume.get("skills", []) or []
        if not skills:
            suggestions.append("Add a clear skills section that highlights your core technical abilities.")

        education = parsed_resume.get("education", []) or []
        if not education:
            suggestions.append("Include education details such as degree, institution, and graduation year.")

        projects = parsed_resume.get("projects", []) or []
        if not projects:
            suggestions.append("List at least one project with measurable outcomes to demonstrate practical experience.")

        experience = parsed_resume.get("experience", []) or []
        if not experience:
            suggestions.append("Add a work experience section with concrete achievements and impact statements.")

        if len(suggestions) < 3 and skills:
            suggestions.append("Quantify your achievements using metrics, outcomes, or results wherever possible.")

        return suggestions[:6]
