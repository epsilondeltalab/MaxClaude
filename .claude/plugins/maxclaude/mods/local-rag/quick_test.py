#!/usr/bin/env python3
"""
Quick test for Local RAG mod
"""

import sys
from pathlib import Path

# Add core to path
core_path = Path(__file__).parent.parent.parent / "core"
sys.path.insert(0, str(core_path))

from rag_manager import RAGManager


def test_rag_manager():
    """Test RAG manager basic functionality."""
    print("Testing RAG Manager...")

    # Create temp project
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        project_root = Path(tmpdir)

        # Create test file
        test_file = project_root / "test.py"
        test_file.write_text("""
def hello_world():
    print("Hello, World!")

def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
""")

        # Initialize RAG manager
        rag = RAGManager(project_root)

        # Check stats before indexing
        stats = rag.get_stats()
        assert stats['num_documents'] == 0, "Should start empty"

        print("[OK] RAG manager initialization")

        # Test chunking
        text = "A" * 1000
        chunks = rag.chunk_text(text, chunk_size=100, overlap=10)
        assert len(chunks) > 1, "Should create multiple chunks"
        assert len(chunks[0]) == 100, "First chunk should be 100 chars"

        print("[OK] Text chunking")

        # Test hash
        hash1 = rag._compute_hash("test")
        hash2 = rag._compute_hash("test")
        assert hash1 == hash2, "Same content should have same hash"

        print("[OK] Content hashing")

        print("\n[OK] All basic tests passed!")


def test_dependencies():
    """Test if optional dependencies are available."""
    print("\nChecking dependencies...")

    deps_available = True

    try:
        import sentence_transformers
        print("[OK] sentence-transformers available")
    except ImportError:
        print("[FAIL] sentence-transformers missing (optional)")
        print("   Install with: pip install sentence-transformers")
        deps_available = False

    try:
        import faiss
        print("[OK] faiss available")
    except ImportError:
        print("[FAIL] faiss-cpu missing (optional)")
        print("   Install with: pip install faiss-cpu")
        deps_available = False

    if deps_available:
        print("\n[OK] All dependencies available")
    else:
        print("\n[WARN]  Some dependencies missing (RAG features will be disabled)")


if __name__ == "__main__":
    print("=" * 60)
    print("Local RAG - Quick Functional Tests")
    print("=" * 60)

    try:
        test_rag_manager()
        test_dependencies()

        print("\n" + "=" * 60)
        print("[OK] ALL TESTS PASSED!")
        print("=" * 60)

    except Exception as e:
        print(f"\n[FAIL] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
