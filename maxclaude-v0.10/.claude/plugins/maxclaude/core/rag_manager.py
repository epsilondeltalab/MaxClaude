#!/usr/bin/env python3
"""
RAG Manager for MaxClaude RAG Plugin v0.10
Standalone semantic search module for Claude Code plugin system
"""

import json
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
import time


@dataclass
class Document:
    """Document metadata"""
    file_path: str
    content: str
    hash: str
    indexed_at: float
    chunk_id: int = 0


class RAGManager:
    """
    Manages per-project RAG indices with shared embedding model.

    Architecture:
    - Shared model: ~/.maxclaude/models/embeddings/all-MiniLM-L6-v2/
    - Per-project index: .claude/plugins/maxclaude/rag_data/index.faiss
    - Document metadata: .claude/plugins/maxclaude/rag_data/docs.json
    """

    def __init__(
        self,
        project_root: Path,
        model_path: Optional[Path] = None,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        """
        Initialize RAG manager.

        Args:
            project_root: Root directory of the project
            model_path: Path to embedding model (None = auto-detect)
            model_name: Hugging Face model identifier
        """
        self.project_root = Path(project_root)
        self.model_name = model_name

        # Per-project RAG directory (updated for plugin architecture)
        self.rag_dir = self.project_root / ".claude" / "plugins" / "maxclaude" / "rag_data"

        # Try to create directory, fail silently if not possible
        self._rag_available = True
        try:
            self.rag_dir.mkdir(parents=True, exist_ok=True)
        except (OSError, PermissionError) as e:
            # Can't create directory - RAG won't work but don't block
            import sys
            sys.stderr.write(f"[RAGManager] Warning: Can't create RAG directory: {e}\n")
            self._rag_available = False

        self.index_path = self.rag_dir / "index.faiss" if self._rag_available else None
        self.docs_path = self.rag_dir / "docs.json" if self._rag_available else None
        self.config_path = self.rag_dir / "config.json" if self._rag_available else None

        # Shared model path
        if model_path is None:
            model_path = self._get_default_model_path()
        self.model_path = Path(model_path)

        # Lazy loading
        self._model = None
        self._index = None
        self._documents: List[Document] = []

        # Load existing documents
        self._load_documents()

    def _get_default_model_path(self) -> Path:
        """Get default model path based on OS."""
        home = Path.home()
        return home / ".maxclaude" / "models" / "embeddings" / "all-MiniLM-L6-v2"

    def _load_documents(self):
        """Load document metadata from disk."""
        if not self._rag_available or not self.docs_path:
            return

        if self.docs_path.exists():
            try:
                with open(self.docs_path, 'r') as f:
                    docs_data = json.load(f)
                    self._documents = [Document(**doc) for doc in docs_data]
            except Exception as e:
                # Graceful degradation - log but continue
                import sys
                print(f"Warning: Failed to load documents: {e}", file=sys.stderr)
                self._documents = []

    def _save_documents(self):
        """Save document metadata to disk."""
        if not self._rag_available or not self.docs_path:
            return

        with open(self.docs_path, 'w') as f:
            json.dump([asdict(doc) for doc in self._documents], f, indent=2)

    def _compute_hash(self, content: str) -> str:
        """Compute SHA256 hash of content."""
        return hashlib.sha256(content.encode()).hexdigest()

    def index_exists(self) -> bool:
        """
        Check if RAG index exists (fast check).

        Returns:
            True if both index and documents exist, False otherwise
        """
        return self.index_path.exists() and self.docs_path.exists()

    def model_exists(self) -> bool:
        """Check if embedding model exists."""
        return self.model_path.exists() and (self.model_path / "config.json").exists()

    def get_model(self):
        """
        Get embedding model (lazy loading).
        Raises ImportError if sentence-transformers not available.
        """
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError:
                raise ImportError(
                    "sentence-transformers not installed. "
                    "Install with: pip install sentence-transformers"
                )

            if not self.model_exists():
                raise FileNotFoundError(
                    f"Embedding model not found at {self.model_path}. "
                    f"Download with: RAGManager.download_model()"
                )

            import sys
            print(f"Loading embedding model from {self.model_path}...", file=sys.stderr)
            self._model = SentenceTransformer(str(self.model_path))

        return self._model

    def get_index(self):
        """
        Get FAISS index (lazy loading).
        Raises ImportError if faiss not available.
        """
        if self._index is None:
            try:
                import faiss
            except ImportError:
                raise ImportError(
                    "faiss-cpu not installed. "
                    "Install with: pip install faiss-cpu"
                )

            if self.index_path.exists():
                # Load existing index
                self._index = faiss.read_index(str(self.index_path))
            else:
                # Create new index (384 dimensions for all-MiniLM-L6-v2)
                dimension = 384
                self._index = faiss.IndexFlatL2(dimension)

        return self._index

    def download_model(self, target_path: Optional[Path] = None) -> Path:
        """
        Download embedding model from Hugging Face.

        Args:
            target_path: Where to save model (None = default)

        Returns:
            Path where model was saved
        """
        if target_path is None:
            target_path = self.model_path

        target_path = Path(target_path)
        target_path.mkdir(parents=True, exist_ok=True)

        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError(
                "sentence-transformers not installed. "
                "Install with: pip install sentence-transformers"
            )

        import sys
        print(f"Downloading {self.model_name} (80MB)...", file=sys.stderr)
        print("This may take a few minutes...", file=sys.stderr)

        # Download and save
        model = SentenceTransformer(self.model_name)
        model.save(str(target_path))

        print(f"✅ Model saved to {target_path}", file=sys.stderr)

        return target_path

    def chunk_text(self, text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Text to chunk
            chunk_size: Max characters per chunk
            overlap: Characters to overlap between chunks

        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap

        return chunks

    def index_file(self, file_path: Path) -> int:
        """
        Index a single file.

        Args:
            file_path: Path to file

        Returns:
            Number of chunks indexed
        """
        try:
            content = file_path.read_text(errors='ignore')
        except Exception as e:
            import sys
            print(f"Warning: Failed to read {file_path}: {e}", file=sys.stderr)
            return 0

        # Skip empty files
        if not content.strip():
            return 0

        # Compute hash
        content_hash = self._compute_hash(content)

        # Check if already indexed with same content
        relative_path = str(file_path.relative_to(self.project_root))
        existing = [doc for doc in self._documents if doc.file_path == relative_path]

        if existing and existing[0].hash == content_hash:
            # Already indexed, skip
            return 0

        # Remove old chunks if file was previously indexed
        if existing:
            self._documents = [
                doc for doc in self._documents
                if doc.file_path != relative_path
            ]

        # Chunk text
        chunks = self.chunk_text(content)

        # Get model and index
        model = self.get_model()
        index = self.get_index()

        # Encode chunks
        embeddings = model.encode(chunks, show_progress_bar=False)

        # Add to index
        import faiss
        index.add(embeddings)

        # Save document metadata
        for i, chunk in enumerate(chunks):
            doc = Document(
                file_path=relative_path,
                content=chunk,
                hash=content_hash,
                indexed_at=time.time(),
                chunk_id=i
            )
            self._documents.append(doc)

        return len(chunks)

    def index_project(
        self,
        extensions: Optional[List[str]] = None,
        exclude_dirs: Optional[List[str]] = None
    ) -> Dict[str, int]:
        """
        Index all files in project.

        Args:
            extensions: File extensions to index (None = default)
            exclude_dirs: Directories to exclude (None = default)

        Returns:
            Stats dict with files_indexed, chunks_indexed
        """
        if extensions is None:
            extensions = ['.py', '.md', '.txt', '.json', '.yaml', '.yml']

        if exclude_dirs is None:
            exclude_dirs = [
                '.git', '__pycache__', '.pytest_cache',
                'node_modules', 'venv', '.venv',
                '.claude', 'dist', 'build'
            ]

        files_indexed = 0
        chunks_indexed = 0

        # Find all matching files
        files_to_index = []
        for ext in extensions:
            for file_path in self.project_root.rglob(f"*{ext}"):
                # Skip excluded directories
                if any(excluded in file_path.parts for excluded in exclude_dirs):
                    continue
                files_to_index.append(file_path)

        import sys
        print(f"Indexing {len(files_to_index)} files...", file=sys.stderr)

        start_time = time.time()

        for file_path in files_to_index:
            chunks = self.index_file(file_path)
            if chunks > 0:
                files_indexed += 1
                chunks_indexed += chunks

        # Save everything
        self._save_documents()

        import faiss
        faiss.write_index(self.get_index(), str(self.index_path))

        elapsed = time.time() - start_time

        print(f"✅ Indexed {files_indexed} files ({chunks_indexed} chunks) in {elapsed:.1f}s", file=sys.stderr)

        return {
            'files_indexed': files_indexed,
            'chunks_indexed': chunks_indexed,
            'elapsed': elapsed
        }

    def search(self, query: str, top_k: int = 3) -> List[Tuple[Document, float]]:
        """
        Search for relevant documents.

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of (document, distance) tuples, sorted by relevance
        """
        # Fast check - return empty if no index
        if not self.index_exists():
            return []

        if not self._documents:
            return []

        # Get model and index
        model = self.get_model()
        index = self.get_index()

        # Encode query
        query_embedding = model.encode([query], show_progress_bar=False)

        # Search
        distances, indices = index.search(query_embedding, min(top_k, len(self._documents)))

        # Return results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx >= 0 and idx < len(self._documents):
                results.append((self._documents[idx], float(dist)))

        return results

    def get_stats(self) -> Dict[str, any]:
        """Get RAG statistics."""
        return {
            'model_path': str(self.model_path),
            'model_exists': self.model_exists(),
            'index_path': str(self.index_path),
            'index_exists': self.index_exists(),
            'num_documents': len(self._documents),
            'num_files': len(set(doc.file_path for doc in self._documents)),
        }
