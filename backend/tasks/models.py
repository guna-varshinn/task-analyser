# Lightweight model-free design: tasks are passed in payloads; no DB required for the assessment.
# If needed, convert to Django models. Keeping this file for completeness and future persistence.

from dataclasses import dataclass
from typing import List, Optional
from datetime import date

@dataclass
class Task:
    id: Optional[int]
    title: str
    due_date: Optional[str]
    estimated_hours: Optional[float]
    importance: Optional[int]
    dependencies: List[int]
