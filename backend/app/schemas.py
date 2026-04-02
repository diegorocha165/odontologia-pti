from typing import Dict, List, Literal

from pydantic import BaseModel


ImageType = Literal["panoramica", "periapical"]
OverallStatus = Literal["adequada", "inadequada"]


class TechnicalIssue(BaseModel):
    code: str
    message: str
    severity: Literal["baixa", "media", "alta"]


class QualityScores(BaseModel):
    sharpness: float
    contrast: float
    dynamic_range: float
    exposure_balance: float


class AnalysisResult(BaseModel):
    image_type: ImageType
    status: OverallStatus
    confidence: float
    scores: QualityScores
    issues: List[TechnicalIssue]
    pre_report: Dict[str, object]
