
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from app.db.mongodb import get_database
from app.repositories.document_repository import DocumentRepository
from app.services.ingestion_service import IngestionService


router = APIRouter(prefix="/api/v1", tags=["ingestion"])


@router.post("/ingest", status_code=201)
async def ingest_document(
    request: Request,
    file: UploadFile = File(...),
    chunk_strategy: str = Form("recursive")
) -> dict:

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="File name is required"
        )

    if chunk_strategy not in ["recursive", "sentence"]:
        raise HTTPException(
            status_code=400,
            detail="Choose recursive or sentence chunking"
        )

    content = await file.read()

    db = get_database()

    document_repo = DocumentRepository(db)

    ingestion_service = IngestionService(
        vector_store=request.app.state.vector_store,
        document_repo=document_repo
    )

    result = ingestion_service.ingest_file(
        filename=file.filename,
        content=content,
        chunk_strategy=chunk_strategy
    )

    return {
        "document_id": result["document_id"],
        "filename": result["filename"],
        "file_type": result["file_type"],
        "chunk_strategy": result["chunk_strategy"],
        "chunk_count": result["chunk_count"]
    }
