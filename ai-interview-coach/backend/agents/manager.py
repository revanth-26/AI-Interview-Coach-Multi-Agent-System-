import time
import traceback
from dataclasses import dataclass
from typing import TypedDict, List, Dict, Any, Callable

from agents.resume_agent import ResumeAgent
from agents.ats_agent import ATSAgent
from agents.job_match_agent import JobMatchAgent
from agents.skill_gap_agent import SkillGapAgent
from agents.interview_agent import InterviewAgent
from agents.roadmap_agent import RoadmapAgent
from agents.report_agent import ReportAgent

# LangGraph-inspired state schema definition
class AgentState(TypedDict):
    resume_text: str
    job_description: str
    parsed_resume: Dict[str, Any]
    ats_evaluation: Dict[str, Any]
    job_match: Dict[str, Any]
    skill_gap: Dict[str, Any]
    interview_questions: Dict[str, Any]
    learning_roadmap: Dict[str, Any]
    final_report: Dict[str, Any]
    errors: List[str]
    current_agent: str

@dataclass
class GraphNode:
    name: str
    handler: Callable[[Dict[str, Any]], Dict[str, Any]]
    recoverable: bool = True
    max_retries: int = 2
    description: str = ""

class WorkflowManager:
    def __init__(self):
        self.resume_agent = ResumeAgent()
        self.ats_agent = ATSAgent()
        self.job_match_agent = JobMatchAgent()
        self.skill_gap_agent = SkillGapAgent()
        self.interview_agent = InterviewAgent()
        self.roadmap_agent = RoadmapAgent()
        self.report_agent = ReportAgent()
        self.graph = self.build_graph()

    def build_graph(self) -> Dict[str, Any]:
        nodes = {
            "resume_parse": GraphNode(
                name="resume_parse",
                handler=self._resume_parse,
                recoverable=True,
                max_retries=2,
                description="Parse raw resume text into structured profile data."
            ),
            "ats_evaluation": GraphNode(
                name="ats_evaluation",
                handler=self._evaluate_ats,
                recoverable=True,
                max_retries=2,
                description="Evaluate JD keywords against parsed resume for ATS scoring."
            ),
            "job_match": GraphNode(
                name="job_match",
                handler=self._calculate_job_match,
                recoverable=True,
                max_retries=2,
                description="Compare resume skills to JD skills and calculate match percentage."
            ),
            "skill_gap": GraphNode(
                name="skill_gap",
                handler=self._analyze_skill_gap,
                recoverable=True,
                max_retries=2,
                description="Identify missing skills from the target job description."
            ),
            "interview_questions": GraphNode(
                name="interview_questions",
                handler=self._generate_interview_questions,
                recoverable=True,
                max_retries=2,
                description="Generate technical and HR interview questions from the candidate profile."
            ),
            "learning_roadmap": GraphNode(
                name="learning_roadmap",
                handler=self._generate_learning_roadmap,
                recoverable=True,
                max_retries=2,
                description="Create a week-by-week learning roadmap for missing skills."
            ),
            "report_generation": GraphNode(
                name="report_generation",
                handler=self._generate_report,
                recoverable=False,
                max_retries=1,
                description="Combine all agent outputs into a final structured report." 
            )
        }

        edges = [
            ("resume_parse", "ats_evaluation"),
            ("resume_parse", "job_match"),
            ("resume_parse", "skill_gap"),
            ("resume_parse", "interview_questions"),
            ("skill_gap", "learning_roadmap"),
            ("ats_evaluation", "report_generation"),
            ("job_match", "report_generation"),
            ("skill_gap", "report_generation"),
            ("interview_questions", "report_generation"),
            ("learning_roadmap", "report_generation")
        ]

        return {"nodes": nodes, "edges": edges}

    def execute(self, resume_text: str = "", job_description: str = "", parsed_resume: Dict[str, Any] | None = None) -> AgentState:
        state: AgentState = {
            "resume_text": resume_text or "",
            "job_description": job_description or "",
            "parsed_resume": parsed_resume or {},
            "ats_evaluation": {},
            "job_match": {},
            "skill_gap": {},
            "interview_questions": {},
            "learning_roadmap": {},
            "final_report": {},
            "errors": [],
            "current_agent": ""
        }

        for node_name in [
            "resume_parse",
            "ats_evaluation",
            "job_match",
            "skill_gap",
            "interview_questions",
            "learning_roadmap",
            "report_generation"
        ]:
            node = self.graph["nodes"][node_name]
            state["current_agent"] = node_name
            try:
                result = self._execute_node(node, state)
                state.update(result)
            except Exception as exc:
                state["errors"].append(self._format_error(node_name, exc))
                if not node.recoverable:
                    raise
                state.update(self._recover_state(node_name, state, exc))

        return state

    def _execute_node(self, node: GraphNode, state: AgentState) -> Dict[str, Any]:
        last_error = None
        for attempt in range(1, node.max_retries + 1):
            try:
                return node.handler(state)
            except Exception as exc:
                last_error = exc
                state["errors"].append(self._format_error(node.name, exc, attempt))
                if attempt < node.max_retries:
                    time.sleep(0.1)
        if node.recoverable:
            return self._recover_state(node.name, state, last_error)
        raise last_error

    def _format_error(self, node_name: str, exc: Exception, attempt: int = 1) -> str:
        return f"[{node_name} attempt {attempt}] {type(exc).__name__}: {str(exc)}"

    def _recover_state(self, node_name: str, state: AgentState, exc: Exception) -> Dict[str, Any]:
        if node_name == "resume_parse":
            return {"parsed_resume": {}}
        if node_name == "ats_evaluation":
            return {"ats_evaluation": {"ats_score": 0, "missing_keywords": []}}
        if node_name == "job_match":
            return {"job_match": {"match_percentage": 0}}
        if node_name == "skill_gap":
            return {"skill_gap": {"missing_skills": []}}
        if node_name == "interview_questions":
            return {"interview_questions": {"technical_questions": [], "hr_questions": []}}
        if node_name == "learning_roadmap":
            return {"learning_roadmap": {}}
        return {}

    def _resume_parse(self, state: AgentState) -> Dict[str, Any]:
        if state["parsed_resume"]:
            return {"parsed_resume": state["parsed_resume"]}

        if state["resume_text"]:
            return {"parsed_resume": self.resume_agent.parse_text(state["resume_text"])}

        return {"parsed_resume": {}}

    def _evaluate_ats(self, state: AgentState) -> Dict[str, Any]:
        return {"ats_evaluation": self.ats_agent.evaluate(state["parsed_resume"], state["job_description"])}

    def _calculate_job_match(self, state: AgentState) -> Dict[str, Any]:
        return {"job_match": self.job_match_agent.calculate_match(state["parsed_resume"], state["job_description"])}

    def _analyze_skill_gap(self, state: AgentState) -> Dict[str, Any]:
        return {"skill_gap": self.skill_gap_agent.analyze_gap(state["parsed_resume"], state["job_description"])}

    def _generate_interview_questions(self, state: AgentState) -> Dict[str, Any]:
        return {"interview_questions": self.interview_agent.generate_questions(state["parsed_resume"], state["job_description"])}

    def _generate_learning_roadmap(self, state: AgentState) -> Dict[str, Any]:
        missing_skills = state["skill_gap"].get("missing_skills", [])
        return {"learning_roadmap": self.roadmap_agent.generate_roadmap(missing_skills)}

    def _generate_report(self, state: AgentState) -> Dict[str, Any]:
        final_report = self.report_agent.consolidate({
            "ats_result": state["ats_evaluation"],
            "match_result": state["job_match"],
            "gap_result": state["skill_gap"],
            "interview_result": state["interview_questions"],
            "roadmap_result": state["learning_roadmap"],
            "parsed_resume": state["parsed_resume"]
        })
        return {"final_report": final_report}
