import io
import re
from typing import Dict, Any, List

import pdfplumber
from docx import Document

from utils.helpers import sanitize_text

class ResumeAgent:
    SECTION_HEADERS = {
        "name": ["name", "candidate name"],
        "skills": ["skills", "technical skills", "skill set", "expertise"],
        "education": ["education", "academic background", "academic qualifications"],
        "certifications": ["certifications", "certification", "licenses", "license"],
        "projects": ["projects", "personal projects", "selected projects"],
        "experience": ["experience", "work experience", "professional experience", "employment history"]
    }

    def __init__(self):
        pass

    def parse(self, file_bytes: bytes, file_type: str) -> Dict[str, Any]:
        """
        Parses resume files (.pdf, .docx) using pdfplumber and python-docx.
        """
        raw_text = self._extract_text(file_bytes, file_type)
        return self.parse_text(raw_text)

    def parse_text(self, text: str) -> Dict[str, Any]:
        """
        Parses plain resume text into structured sections.
        """
        if not text:
            return {
                "name": "",
                "skills": [],
                "education": [],
                "certifications": [],
                "projects": [],
                "experience": []
            }

        normalized_text = self._normalize_text(text)
        sections = self._extract_sections(normalized_text)

        return {
            "name": self._extract_name(sections),
            "skills": self._extract_section_list(sections, self.SECTION_HEADERS["skills"]),
            "education": self._extract_section_list(sections, self.SECTION_HEADERS["education"]),
            "certifications": self._extract_section_list(sections, self.SECTION_HEADERS["certifications"]),
            "projects": self._extract_section_list(sections, self.SECTION_HEADERS["projects"]),
            "experience": self._extract_experience(sections)
        }

    def _extract_text(self, file_bytes: bytes, file_type: str) -> str:
        if file_type.lower() == "pdf":
            try:
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    return "\n".join(page.extract_text() or "" for page in pdf.pages)
            except Exception:
                return ""

        if file_type.lower() == "docx":
            try:
                document = Document(io.BytesIO(file_bytes))
                paragraphs = [p.text for p in document.paragraphs if p.text]
                return "\n".join(paragraphs)
            except Exception:
                return ""

        try:
            return file_bytes.decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def _normalize_text(self, text: str) -> str:
        cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
        cleaned = re.sub(r"\n{2,}", "\n\n", cleaned)
        return sanitize_text(cleaned)

    def _extract_sections(self, text: str) -> Dict[str, List[str]]:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        sections: Dict[str, List[str]] = {"header": []}
        current_section = "header"

        for line in lines:
            normalized_line = line.lower().rstrip(":")
            matched = self._match_section_header(normalized_line)
            if matched:
                current_section = matched
                sections[current_section] = []
                continue
            sections.setdefault(current_section, []).append(line)

        return sections

    def _match_section_header(self, line: str) -> str | None:
        for section, headers in self.SECTION_HEADERS.items():
            for header in headers:
                if line == header or line.startswith(header + " ") or line.startswith(header + ":"):
                    return section
        return None

    def _extract_name(self, sections: Dict[str, List[str]]) -> str:
        header_lines = sections.get("header", [])
        if not header_lines:
            return ""

        for line in header_lines[:3]:
            normalized = line.lower()
            if any(tag in normalized for tag in ["summary", "profile", "contact", "email", "phone", "address"]):
                continue
            if 2 <= len(line.split()) <= 5 and re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ'\-\. ]+$", line):
                return line.strip()

        return header_lines[0].strip()

    def _split_items(self, lines: List[str]) -> List[str]:
        items: List[str] = []
        buffer: List[str] = []

        for line in lines:
            if re.match(r"^[\u2022\-\*•–]+\s*", line):
                if buffer:
                    items.append(" ".join(buffer).strip())
                    buffer = []
                items.append(re.sub(r"^[\u2022\-\*•–]+\s*", "", line).strip())
                continue

            if "," in line and len(line.split()) <= 20:
                items.extend([self._clean_item(part) for part in line.split(",") if part.strip()])
                continue

            if self._looks_like_list_item(line):
                items.append(line.strip())
                continue

            buffer.append(line)

        if buffer:
            items.append(" ".join(buffer).strip())

        return [self._clean_item(item) for item in items if item]

    def _looks_like_list_item(self, line: str) -> bool:
        return bool(re.match(r"^(?:(?:[A-Z][a-z]+\s?){1,4}:|[A-Z][a-z]+.*)$", line)) and len(line.split()) <= 25

    def _clean_item(self, item: str) -> str:
        cleaned = re.sub(r"\s{2,}", " ", item)
        return cleaned.strip(" -•\n\r	")

    def _extract_section_list(self, sections: Dict[str, List[str]], keys: List[str]) -> List[str]:
        for key in keys:
            if key in sections:
                return self._split_items(sections[key])
        return []

    def _extract_experience(self, sections: Dict[str, List[str]]) -> List[str]:
        experience_lines = sections.get("experience", [])
        if not experience_lines:
            for key in ["work experience", "professional experience", "employment history"]:
                if key in sections:
                    experience_lines = sections[key]
                    break

        paragraphs = []
        buffer: List[str] = []

        for line in experience_lines:
            if not line.strip():
                if buffer:
                    paragraphs.append(" ".join(buffer).strip())
                    buffer = []
                continue
            if re.match(r"^[A-Z][A-Za-z0-9&\- ]{3,}$", line) and buffer:
                paragraphs.append(" ".join(buffer).strip())
                buffer = [line]
                continue
            buffer.append(line)

        if buffer:
            paragraphs.append(" ".join(buffer).strip())

        return [self._clean_item(paragraph) for paragraph in paragraphs if paragraph]
