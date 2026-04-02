# Projeto PTI - Odontologia (Frontend + Backend)

Arquitetura separada em duas partes:

- `backend`: API REST em FastAPI.
- `frontend`: interface web simples (HTML/CSS/JS) que consome a API e exibe JSON.

## 1) Backend (API)

### Requisitos

- Python 3.10+

### Instalação

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Executar API

```bash
uvicorn app.main:app --reload
```

API disponível em:

- `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`

### Endpoint principal

`POST /api/v1/analyze?image_type=panoramica|periapical`

- `file` (multipart/form-data): imagem da radiografia

Retorno JSON inclui:

- status de qualidade (`adequada`/`inadequada`)
- scores técnicos (nitidez, contraste, faixa dinâmica, exposição)
- problemas técnicos identificados
- pré-laudo estruturado

## 2) Frontend

Abra o arquivo `frontend/index.html` no navegador (ou rode com extensão Live Server).

Fluxo:

1. Informar URL da API
2. Escolher tipo da radiografia
3. Enviar arquivo
4. Visualizar JSON da análise e pré-laudo

## Observação importante (acadêmica e clínica)

Este projeto usa **heurísticas de processamento de imagem** para avaliação técnica inicial e não substitui diagnóstico odontológico/radiológico profissional.
