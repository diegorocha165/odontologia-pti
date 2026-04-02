from __future__ import annotations

from typing import Dict, List

import numpy as np
from PIL import Image

from app.schemas import AnalysisResult, QualityScores, TechnicalIssue


def _to_grayscale_array(image_bytes: bytes) -> np.ndarray:
    image = Image.open(io_from_bytes(image_bytes)).convert("L")
    return np.asarray(image, dtype=np.float32)


def io_from_bytes(image_bytes: bytes):
    import io

    return io.BytesIO(image_bytes)


def _variance_of_laplacian(gray: np.ndarray) -> float:
    kernel = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float32)
    padded = np.pad(gray, pad_width=1, mode="edge")

    lap = (
        kernel[0, 0] * padded[:-2, :-2]
        + kernel[0, 1] * padded[:-2, 1:-1]
        + kernel[0, 2] * padded[:-2, 2:]
        + kernel[1, 0] * padded[1:-1, :-2]
        + kernel[1, 1] * padded[1:-1, 1:-1]
        + kernel[1, 2] * padded[1:-1, 2:]
        + kernel[2, 0] * padded[2:, :-2]
        + kernel[2, 1] * padded[2:, 1:-1]
        + kernel[2, 2] * padded[2:, 2:]
    )
    return float(np.var(lap))


def _normalize(value: float, v_min: float, v_max: float) -> float:
    if v_max <= v_min:
        return 0.0
    clipped = max(v_min, min(value, v_max))
    return (clipped - v_min) / (v_max - v_min)


def analyze_image(image_bytes: bytes, image_type: str) -> AnalysisResult:
    gray = _to_grayscale_array(image_bytes)

    sharpness_raw = _variance_of_laplacian(gray)
    contrast_raw = float(np.std(gray))
    dynamic_range_raw = float(np.percentile(gray, 95) - np.percentile(gray, 5))
    mean_intensity = float(np.mean(gray))
    exposure_balance_raw = 1.0 - abs(mean_intensity - 127.5) / 127.5

    sharpness = _normalize(sharpness_raw, 40.0, 900.0)
    contrast = _normalize(contrast_raw, 15.0, 70.0)
    dynamic_range = _normalize(dynamic_range_raw, 40.0, 220.0)
    exposure_balance = _normalize(exposure_balance_raw, 0.2, 1.0)

    issues: List[TechnicalIssue] = []

    if sharpness < 0.4:
        issues.append(
            TechnicalIssue(
                code="LOW_SHARPNESS",
                message="Baixa nitidez detectada; possível movimentação ou foco inadequado.",
                severity="alta",
            )
        )
    if contrast < 0.35:
        issues.append(
            TechnicalIssue(
                code="LOW_CONTRAST",
                message="Contraste insuficiente para diferenciação adequada das estruturas.",
                severity="media",
            )
        )
    if dynamic_range < 0.35:
        issues.append(
            TechnicalIssue(
                code="LIMITED_DYNAMIC_RANGE",
                message="Faixa dinâmica reduzida; pode haver perda de detalhes.",
                severity="media",
            )
        )
    if exposure_balance < 0.35:
        issues.append(
            TechnicalIssue(
                code="EXPOSURE_ISSUE",
                message="Exposição global inadequada (subexposição/superexposição).",
                severity="media",
            )
        )

    quality_index = 0.35 * sharpness + 0.25 * contrast + 0.2 * dynamic_range + 0.2 * exposure_balance
    status = "adequada" if quality_index >= 0.55 and not any(i.severity == "alta" for i in issues) else "inadequada"
    confidence = float(max(0.5, min(0.98, 0.55 + abs(quality_index - 0.5))))

    pre_report: Dict[str, object] = {
        "modelo": "Regra heurística v1",
        "conclusao": (
            "Imagem tecnicamente adequada para apoio diagnóstico inicial."
            if status == "adequada"
            else "Imagem com limitações técnicas; recomenda-se repetição ou revisão do exame."
        ),
        "pontos_observados": [issue.message for issue in issues]
        if issues
        else ["Sem alterações técnicas relevantes nos critérios avaliados."],
        "recomendacoes": (
            ["Prosseguir para interpretação clínica/radiológica."]
            if status == "adequada"
            else [
                "Repetir aquisição com controle de movimento do paciente.",
                "Ajustar parâmetros de exposição e contraste.",
                "Verificar posicionamento para evitar cortes anatômicos.",
            ]
        ),
    }

    return AnalysisResult(
        image_type=image_type,  # type: ignore[arg-type]
        status=status,  # type: ignore[arg-type]
        confidence=round(confidence, 3),
        scores=QualityScores(
            sharpness=round(sharpness, 3),
            contrast=round(contrast, 3),
            dynamic_range=round(dynamic_range, 3),
            exposure_balance=round(exposure_balance, 3),
        ),
        issues=issues,
        pre_report=pre_report,
    )
