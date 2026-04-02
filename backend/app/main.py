from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import AnalysisResult
from app.services.analyzer import analyze_image

app = FastAPI(
    title="Odonto Quality API",
    description="API para análise de qualidade de radiografias odontológicas e geração de pré-laudo.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/v1/analyze", response_model=AnalysisResult)
async def analyze_radiography(
    image_type: str,
    file: UploadFile = File(...),
):
    allowed_types = {"panoramica", "periapical"}
    if image_type not in allowed_types:
        raise HTTPException(status_code=400, detail="image_type deve ser 'panoramica' ou 'periapical'.")

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Arquivo enviado não é uma imagem válida.")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Arquivo vazio.")

    try:
        result = analyze_image(image_bytes=image_bytes, image_type=image_type)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erro ao analisar imagem: {exc}") from exc
