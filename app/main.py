from collections import defaultdict
from typing import List

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from sqlmodel import Session

from app import crud
from app.database import create_db_and_tables, get_session
from app.face_service import FaceService
from app.index_service import FaissIndexService
from app.models import Individual
from app.schemas import HealthResponse, IndividualResponse, SearchResponse

app = FastAPI(title="FaceMatch Secure API")
face_service = FaceService()
index_service = FaissIndexService()


@app.on_event("startup")
def startup_event() -> None:
    create_db_and_tables()


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/individuals", response_model=IndividualResponse)
async def add_individual(
    code: str = Form(...),
    full_name: str = Form(...),
    national_id: str = Form(...),
    metadata: str = Form("{}"),
    images: List[UploadFile] = File(...),
    session: Session = Depends(get_session),
):
    import json

    if crud.get_individual_by_code(session, code):
        raise HTTPException(status_code=409, detail="Code already exists")

    record = crud.create_individual(
        session=session,
        code=code,
        full_name=full_name,
        national_id=national_id,
        metadata=json.loads(metadata),
    )

    contents = [await img.read() for img in images]
    extracted = face_service.extract_embeddings(contents)
    if not extracted:
        raise HTTPException(status_code=400, detail="No face detected in uploaded images")

    embedding_rows = crud.add_embeddings(session, record.id, extracted, source="add_individual")
    index_service.add([e.id for e in embedding_rows], [x[0] for x in extracted])

    return IndividualResponse(**crud.serialize_individual(record))


@app.put("/individuals/{code}", response_model=IndividualResponse)
async def update_individual(
    code: str,
    full_name: str | None = Form(default=None),
    national_id: str | None = Form(default=None),
    metadata: str | None = Form(default=None),
    images: List[UploadFile] | None = File(default=None),
    session: Session = Depends(get_session),
):
    import json

    record = crud.get_individual_by_code(session, code)
    if not record:
        raise HTTPException(status_code=404, detail="Individual not found")

    parsed_metadata = json.loads(metadata) if metadata else None
    updated = crud.update_individual(session, record, full_name, national_id, parsed_metadata)

    if images:
        contents = [await img.read() for img in images]
        extracted = face_service.extract_embeddings(contents)
        if extracted:
            rows = crud.add_embeddings(session, record.id, extracted, source="update_individual")
            index_service.add([r.id for r in rows], [x[0] for x in extracted])

    return IndividualResponse(**crud.serialize_individual(updated))


@app.post("/search", response_model=SearchResponse)
async def search_face(
    image: UploadFile = File(...),
    top_k: int = Query(default=5, ge=1, le=20),
    session: Session = Depends(get_session),
):
    payload = await image.read()
    extracted = face_service.extract_embeddings([payload])
    if not extracted:
        raise HTTPException(status_code=400, detail="No face detected")

    query_vec = extracted[0][0]
    candidate_rows = index_service.search(query_vec, top_k=top_k * 3)
    per_person_best = defaultdict(float)

    for embedding_id, score in candidate_rows:
        emb_row = crud.get_embedding_by_id(session, embedding_id)
        if emb_row:
            per_person_best[emb_row.individual_id] = max(per_person_best[emb_row.individual_id], score)

    ranked = sorted(per_person_best.items(), key=lambda x: x[1], reverse=True)[:top_k]

    matches = []
    for individual_id, score in ranked:
        person = session.get(Individual, individual_id)
        if person:
            matches.append({"individual": crud.serialize_individual(person), "similarity": score})

    return SearchResponse(top_k=top_k, matches=matches)


@app.post("/admin/rebuild-index")
def rebuild_index(session: Session = Depends(get_session)):
    rows = crud.get_all_embeddings(session)
    index_service.rebuild(rows)
    return {"status": "rebuilt", "embeddings": len(rows)}
