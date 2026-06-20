"""FAISS vector store for clinic document retrieval."""
import os
from typing import List, Optional
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from pypdf import PdfReader
from app.config import get_settings
from app.models.schemas import RetrievedContext

settings = get_settings()


class VectorStoreService:
    """Service for managing FAISS vector store of clinic documents."""

    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model
        )
        self.vector_store_path = settings.vector_store_path
        self.documents_path = settings.documents_path
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        self._vector_store: Optional[FAISS] = None

    def _get_index_path(self) -> str:
        return os.path.join(self.vector_store_path, "faiss_index")

    async def load_or_create(self) -> FAISS:
        """Load existing FAISS index or create empty one."""
        index_path = self._get_index_path()

        if os.path.exists(index_path):
            self._vector_store = FAISS.load_local(
                index_path,
                self.embeddings,
                allow_dangerous_deserialization=True,
            )
            return self._vector_store

        dummy_doc = Document(page_content="Clinic document index initialized.", metadata={"source": "init"})
        self._vector_store = FAISS.from_documents([dummy_doc], self.embeddings)
        self._save()
        return self._vector_store

    def _save(self) -> None:
        """Persist vector store to disk."""
        if self._vector_store:
            os.makedirs(self.vector_store_path, exist_ok=True)
            self._vector_store.save_local(self._get_index_path())

    async def ingest_pdf(self, pdf_path: str, document_name: Optional[str] = None) -> dict:
        """Ingest a PDF into the vector store."""
        if not document_name:
            document_name = os.path.basename(pdf_path)

        reader = PdfReader(pdf_path)
        pages_processed = 0
        all_chunks = []

        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if not text or not text.strip():
                continue

            chunks = self.text_splitter.split_text(text)

            for chunk in chunks:
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": document_name,
                        "page_number": page_num,
                        "document_name": document_name,
                    }
                )
                all_chunks.append(doc)

            pages_processed += 1

        if not self._vector_store:
            await self.load_or_create()

        if len(all_chunks) > 0:
            self._vector_store.add_documents(all_chunks)
            self._save()

        return {
            "document_name": document_name,
            "pages_processed": pages_processed,
            "chunks_created": len(all_chunks),
            "status": "completed",
        }

    async def ingest_all_pdfs(self) -> List[dict]:
        """Ingest all PDFs in the documents directory."""
        results = []

        if not os.path.exists(self.documents_path):
            return results

        for filename in os.listdir(self.documents_path):
            if filename.lower().endswith(".pdf"):
                pdf_path = os.path.join(self.documents_path, filename)
                try:
                    result = await self.ingest_pdf(pdf_path)
                    results.append(result)
                except Exception as e:
                    results.append({
                        "document_name": filename,
                        "status": "failed",
                        "error_message": str(e),
                    })

        return results

    async def retrieve(self, query: str, k: int = None) -> List[RetrievedContext]:
        """Retrieve relevant chunks for a query."""
        if k is None:
            k = settings.top_k_retrieval

        if not self._vector_store:
            await self.load_or_create()

        docs_with_scores = self._vector_store.similarity_search_with_score(query, k=k)

        contexts = []
        for i, (doc, score) in enumerate(docs_with_scores):
            normalized_score = min(1.0, max(0.0, 1.0 / (1.0 + score)))

            contexts.append(RetrievedContext(
                chunk_id=f"chunk_{i}",
                document_name=doc.metadata.get("document_name", "Unknown"),
                page_number=doc.metadata.get("page_number"),
                section_title=doc.metadata.get("section_title"),
                text=doc.page_content[:1200],
                score=round(normalized_score, 3),
            ))

        return contexts

    async def get_stats(self) -> dict:
        """Get vector store statistics."""
        if not self._vector_store:
            await self.load_or_create()

        index = self._vector_store.index
        return {
            "total_vectors": index.ntotal,
            "embedding_dimension": index.d,
        }


_vector_store_service: Optional[VectorStoreService] = None

def get_vector_store_service() -> VectorStoreService:
    global _vector_store_service
    if _vector_store_service is None:
        _vector_store_service = VectorStoreService()
    return _vector_store_service
