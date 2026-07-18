import json
from typing import Any, Dict, List

from prompts.agent_prompts import ROADMAP_GENERATION_PROMPT
from services.gemini_service import GeminiService

class RoadmapAgent:
    def __init__(self):
        self.gemini = GeminiService()

    def generate_roadmap(self, missing_skills: List[str]) -> Dict[str, Any]:
        """
        Generates a dynamic learning roadmap from missing skills.
        """
        prompt = ROADMAP_GENERATION_PROMPT.format(
            missing_skills=json.dumps(missing_skills, ensure_ascii=False, indent=2)
        )

        try:
            response_text = self.gemini.generate_content(prompt)
            roadmap = json.loads(response_text)
            if not isinstance(roadmap, dict):
                raise ValueError("Invalid roadmap format")
            return roadmap
        except Exception:
            return self._fallback_roadmap(missing_skills)

    def _fallback_roadmap(self, missing_skills: List[str]) -> Dict[str, Any]:
        roadmap: Dict[str, Any] = {}
        for idx, skill in enumerate(missing_skills[:4], start=1):
            roadmap[f"Week {idx}"] = f"Learn {skill} fundamentals, practice through examples, and build a small project."

        if not roadmap:
            roadmap = {
                "Week 1": "Review core skills from the resume and identify areas for improvement.",
                "Week 2": "Practice with online labs or tutorials in the target technology.",
                "Week 3": "Build a small sample project and document your implementation.",
                "Week 4": "Review common interview questions and refine examples."
            }

        return roadmap
