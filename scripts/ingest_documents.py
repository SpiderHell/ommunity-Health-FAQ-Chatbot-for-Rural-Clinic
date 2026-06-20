"""Batch ingestion script for clinic documents."""
import asyncio
import os
from pathlib import Path

from app.models.database import init_db
from app.services.vector_store import get_vector_store_service
from app.config import get_settings

settings = get_settings()


async def ingest_documents():
    """Ingest all clinic PDFs into the vector store."""
    print("=" * 60)
    print("COMMUNITY HEALTH CHATBOT — DOCUMENT INGESTION")
    print("=" * 60)

    os.makedirs(settings.documents_path, exist_ok=True)
    os.makedirs(settings.vector_store_path, exist_ok=True)

    pdf_files = list(Path(settings.documents_path).glob("*.pdf"))

    if not pdf_files:
        print(f"No PDFs found in {settings.documents_path}")
        print("Place clinic PDFs (handouts, forms, policies) in this directory.")
        return

    print(f"Found {len(pdf_files)} PDF files")

    vs = get_vector_store_service()
    await vs.load_or_create()

    results = await vs.ingest_all_pdfs()

    successful = sum(1 for r in results if r.get("status") == "completed")
    failed = sum(1 for r in results if r.get("status") == "failed")
    total_chunks = sum(r.get("chunks_created", 0) for r in results if r.get("status") == "completed")

    print("-" * 60)
    print(f"Successful: {successful} | Failed: {failed}")
    print(f"Total chunks: {total_chunks}")

    stats = await vs.get_stats()
    print(f"Total vectors: {stats['total_vectors']}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(ingest_documents())
