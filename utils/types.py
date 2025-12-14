from dataclasses import dataclass
from typing import Optional, List
import datetime

@dataclass
class DailySummary:
    day_id: str
    activity_count: int
    start_time: Optional[datetime.datetime]
    end_time: Optional[datetime.datetime]
    start_time_minutes: Optional[int] # Minutes from midnight
    end_time_minutes: Optional[int]   # Minutes from midnight

@dataclass
class Profile:
    avg_activity: float
    std_activity: float
    avg_start_minutes: float
    std_start_minutes: float
    valid_days: int
    is_learning: bool

@dataclass
class RiskAssessment:
    level: str
    activity_z: float
    start_time_z: float
    anomalies: List[str]
    reasoning: str
    causal_explanation: str
