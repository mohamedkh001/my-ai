from datetime import datetime
from typing import List, Optional, Tuple

import numpy as np
from sqlmodel import Session, select

from app.models import FaceEmbedding, Individual
from app.security import decrypt_json, decrypt_text, encrypt_json, encrypt_text


def create_individual(
    session: Session,
    code: str,
    full_name: str,
    national_id: str,
    metadata: dict,
) -> Individual:
    record = Individual(
        code=code,
        full_name_encrypted=encrypt_text(full_name),
        national_id_encrypted=encrypt_text(national_id),
        metadata_encrypted=encrypt_json(metadata),
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def get_individual_by_code(session: Session, code: str) -> Optional[Individual]:
    statement = select(Individual).where(Individual.code == code)
    return session.exec(statement).first()


def update_individual(
    session: Session,
    record: Individual,
    full_name: Optional[str],
    national_id: Optional[str],
    metadata: Optional[dict],
) -> Individual:
    if full_name is not None:
        record.full_name_encrypted = encrypt_text(full_name)
    if national_id is not None:
        record.national_id_encrypted = encrypt_text(national_id)
    if metadata is not None:
        record.metadata_encrypted = encrypt_json(metadata)
    record.updated_at = datetime.utcnow()
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def serialize_individual(record: Individual) -> dict:
    return {
        "id": record.id,
        "code": record.code,
        "full_name": decrypt_text(record.full_name_encrypted),
        "national_id": decrypt_text(record.national_id_encrypted),
        "metadata": decrypt_json(record.metadata_encrypted),
        "created_at": record.created_at,
        "updated_at": record.updated_at,
    }


def add_embeddings(
    session: Session,
    individual_id: int,
    items: List[Tuple[np.ndarray, str]],
    source: str,
) -> List[FaceEmbedding]:
    created: List[FaceEmbedding] = []
    for emb, sha in items:
        row = FaceEmbedding(
            individual_id=individual_id,
            embedding=emb.astype("float32").tobytes(),
            image_sha256=sha,
            source=source,
        )
        session.add(row)
        created.append(row)
    session.commit()
    for row in created:
        session.refresh(row)
    return created


def get_embedding_by_id(session: Session, embedding_id: int) -> Optional[FaceEmbedding]:
    return session.get(FaceEmbedding, embedding_id)


def get_all_embeddings(session: Session) -> List[Tuple[int, np.ndarray]]:
    rows = session.exec(select(FaceEmbedding)).all()
    out: List[Tuple[int, np.ndarray]] = []
    for row in rows:
        vec = np.frombuffer(row.embedding, dtype=np.float32)
        out.append((row.id, vec))
    return out
