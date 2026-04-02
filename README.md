# FaceMatch Secure

Production-oriented starter project for age-resilient face recognition with secure identity linkage.

## ⚠️ Ethical and Legal Notice
This system processes **biometric and identity data** and is high-risk. You must enforce:
- Explicit legal basis and consent where required.
- Data minimization and retention limits.
- Human review before operational actions.
- Role-based access control and audit logging.
- Jurisdiction-specific compliance (GDPR-like protections).

## Features
- InsightFace embeddings extraction (ONNX Runtime backend).
- Face preprocessing via InsightFace pipeline (detection + alignment + normalization).
- FAISS similarity search for real-time matching.
- FastAPI endpoints for add/update/search.
- Encrypted PII at rest (Fernet).
- SQL-backed identities + embedding store.
- Dockerized deployment.
- Continuous embedding updates through update endpoint.

## Architecture
1. Client uploads enrollment images + identity metadata.
2. API extracts normalized embeddings.
3. Embeddings are stored in SQL (`face_embedding`) and indexed in FAISS.
4. Search endpoint extracts query embedding and returns top-k matches.
5. PII fields are encrypted at rest.

## API Endpoints
- `GET /health`
- `POST /individuals` (multipart):
  - `code`, `full_name`, `national_id`, `metadata` (JSON string), `images[]`
- `PUT /individuals/{code}` (multipart):
  - Optional updates to personal fields and extra images (continuous learning)
- `POST /search` (multipart):
  - `image`, optional `top_k`
- `POST /admin/rebuild-index`

## Local Setup
```bash
cp .env.example .env
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.init_db
uvicorn app.main:app --reload
```

### Generate encryption key
```bash
python - <<'PY'
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
PY
```
Put the generated value in `.env` as `ENCRYPTION_KEY`.

## Docker
```bash
docker compose up --build
```

## Database Schema
- `individual`
  - `id`, `code`
  - `full_name_encrypted`, `national_id_encrypted`, `metadata_encrypted`
  - `created_at`, `updated_at`
- `face_embedding`
  - `id`, `individual_id`
  - `embedding` (float32 bytes)
  - `image_sha256`, `source`, `created_at`

## Dataset Guidance
For robust performance include, per individual:
- 10+ images minimum.
- Age variation (different years).
- Hair/accessory variation.
- Expression, pose, and lighting diversity.
- Quality checks to avoid blur and occlusion.

## Evaluation Metrics (recommended)
- Verification: TAR@FAR (e.g., FAR=1e-3, 1e-4)
- Identification: Rank-1 / Rank-5 accuracy
- Thresholded metrics: Precision, Recall, F1
- Operational: p50/p95 latency for enrollment + search

You can create an offline benchmark script by:
1. Building positive/negative face pairs.
2. Computing cosine similarities.
3. Sweeping thresholds to produce ROC/DET curves.

## Security Checklist
- TLS in transit.
- Encrypted secrets via secret manager.
- JWT-based access control (extend with RBAC).
- Key rotation policy for encryption and JWT secrets.
- Immutable audit logs for read/search actions.
- Data retention/deletion workflow (DSAR support).

## Optional Flutter / TFLite
See `scripts/export_tflite_notes.md` for practical constraints and an integration strategy.

## Production Next Steps
- Add liveness / anti-spoofing model.
- Add duplicate identity detection at enrollment.
- Move from SQLite to PostgreSQL + pgvector (or keep FAISS sidecar).
- Add async job queue for batch re-indexing.
- Add automated tests and CI.
