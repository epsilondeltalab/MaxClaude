#!/usr/bin/env python3
"""
Local RAG Mod for MaxClaude v0.10
Injects relevant project context before sending to Claude
"""

import sys
from pathlib import Path

# Add core to path
core_path = Path(__file__).parent.parent.parent / "core"
sys.path.insert(0, str(core_path))

from mod_loader import ModContext

# Lazy import RAGManager (expensive to import - loads torch/sentence-transformers)
_RAGManager = None

def get_rag_manager_class():
    """Lazy load RAGManager class."""
    global _RAGManager
    if _RAGManager is None:
        from rag_manager import RAGManager as RM
        _RAGManager = RM
    return _RAGManager


class Mod:
    """
    Per-project RAG with automatic context injection.

    First run:
    - Asks user where to store embedding model
    - Downloads model (80MB)
    - Indexes project

    Runtime:
    - Searches for relevant chunks on each message
    - Injects top-k results into context
    """

    def __init__(self, mod_path: Path):
        """Initialize Local RAG mod.

        Args:
            mod_path: Path to this mod's directory
        """
        self.mod_path = Path(mod_path)

        # Load config from mod.json
        config_file = mod_path / "mod.json"
        if config_file.exists():
            import json
            with open(config_file) as f:
                metadata = json.load(f)
        else:
            metadata = {}

        self.name = metadata.get('name', 'local-rag')
        self.metadata = metadata
        self.config = metadata.get('config', {})

        # RAG manager (lazy init)
        self._rag_manager = None

        # First-run flag
        self.first_run_completed = False

    def get_rag_manager(self, project_root: Path):
        """Get RAG manager (lazy init).

        Args:
            project_root: Project root directory

        Returns:
            RAG manager instance
        """
        if self._rag_manager is None:
            RAGManager = get_rag_manager_class()
            model_name = self.config.get('model_name', 'sentence-transformers/all-MiniLM-L6-v2')
            self._rag_manager = RAGManager(
                project_root=project_root,
                model_name=model_name
            )
        return self._rag_manager

    def check_dependencies(self) -> tuple:
        """
        Check if RAG dependencies are available.

        Returns:
            (available, message) tuple
        """
        try:
            import sentence_transformers
            import faiss
            return True, "Dependencies available"
        except ImportError:
            missing = []
            try:
                import sentence_transformers
            except ImportError:
                missing.append("sentence-transformers")

            try:
                import faiss
            except ImportError:
                missing.append("faiss-cpu")

            return False, f"Missing dependencies: {', '.join(missing)}"

    def on_session_start(self, context: ModContext) -> ModContext:
        """Called when session starts.

        Offers to index the project if not already done.

        Args:
            context: Shared context

        Returns:
            Modified context
        """
        # Check dependencies first
        deps_ok, deps_msg = self.check_dependencies()
        if not deps_ok:
            sys.stderr.write("\n[RAG] Missing dependencies:\n")
            sys.stderr.write(f"[RAG] {deps_msg}\n")
            sys.stderr.write("[RAG]\n")
            sys.stderr.write("[RAG] Install with:\n")
            sys.stderr.write("[RAG]   pip install sentence-transformers faiss-cpu\n")
            sys.stderr.write("[RAG]\n")
            sys.stderr.write("[RAG] RAG features disabled until dependencies installed.\n")
            return context

        rag = self.get_rag_manager(context.cwd)

        # Check if already indexed
        if rag.index_path.exists() and rag.docs_path.exists():
            stats = rag.get_stats()
            sys.stderr.write(f"\n[RAG] Index exists: {stats['num_files']} files, {stats['num_documents']} chunks\n")
            sys.stderr.write("[RAG] RAG features ready!\n\n")
            self.first_run_completed = True
            return context

        # First time - offer to index
        sys.stderr.write("\n[RAG] Local RAG not set up for this project.\n")

        # Check if model exists
        if not rag.model_exists():
            sys.stderr.write(f"[RAG] Embedding model needed: {rag.model_name} (80MB)\n")
            sys.stderr.write("[RAG]\n")
            sys.stderr.write("[RAG] Where should I store the embedding model?\n")
            sys.stderr.write(f"[RAG] 1. {rag._get_default_model_path()} (recommended)\n")
            sys.stderr.write("[RAG] 2. Custom path\n")
            sys.stderr.write("[RAG]\n")

            choice = input("[RAG] Choice [1]: ").strip() or "1"

            if choice == "2":
                custom_path = input("[RAG] Enter custom path: ").strip()
                model_path = Path(custom_path)
            else:
                model_path = rag._get_default_model_path()

            # Download model
            sys.stderr.write("[RAG]\n")
            try:
                rag.download_model(model_path)
                rag.model_path = model_path
            except Exception as e:
                sys.stderr.write(f"[RAG] Failed to download model: {e}\n")
                sys.stderr.write("[RAG] RAG features disabled.\n")
                return context

        # Ask to index project
        sys.stderr.write("[RAG]\n")
        index_choice = input("[RAG] Index this project for semantic search? (y/n) [y]: ").strip().lower() or "y"

        if index_choice == 'y':
            sys.stderr.write("[RAG]\n")
            try:
                stats = rag.index_project(
                    extensions=self.config.get('extensions'),
                    exclude_dirs=self.config.get('exclude_dirs')
                )
                sys.stderr.write(f"[RAG] Indexed {stats['files_indexed']} files " +
                      f"({stats['chunks_indexed']} chunks) in {stats['elapsed']:.1f}s\n")
                sys.stderr.write("[RAG]\n")
                sys.stderr.write("[RAG] Ready! RAG will auto-inject relevant context.\n")
                sys.stderr.write("[RAG]\n")
                self.first_run_completed = True
            except Exception as e:
                sys.stderr.write(f"[RAG] Failed to index project: {e}\n")
                import traceback
                traceback.print_exc()
        else:
            sys.stderr.write("[RAG] Skipping indexing. RAG features disabled.\n")
            sys.stderr.write("[RAG] Re-run with --manage to enable later.\n")
            sys.stderr.write("[RAG]\n")

        return context

    def on_user_prompt_submit(self, context: ModContext) -> ModContext:
        """Called before user prompt sent to Claude.

        Searches for relevant context and injects it.

        Args:
            context: Shared context

        Returns:
            Modified context with RAG results injected
        """
        # Skip if disabled
        if not self.config.get('auto_inject', True):
            return context

        # Skip if no prompt
        if not context.prompt:
            return context

        # Check dependencies FIRST (before any RAG operations)
        deps_ok, _ = self.check_dependencies()
        if not deps_ok:
            # Silently skip if dependencies missing
            return context

        # Quick model check (just file existence, no loading)
        home = Path.home()
        model_path = home / ".maxclaude" / "models" / "embeddings" / "all-MiniLM-L6-v2"
        if not model_path.exists():
            # Model not downloaded yet, skip silently
            return context

        # Quick index check (just file existence)
        index_path = context.cwd / ".claude" / "plugins" / "maxclaude" / "rag_data" / "index.faiss"
        if not index_path.exists():
            # Not indexed yet, skip silently
            return context

        # Both model and index exist - safe to initialize RAG
        try:
            rag = self.get_rag_manager(context.cwd)
            top_k = self.config.get('top_k', 3)

            results = rag.search(context.prompt, top_k=top_k)

            if not results:
                # No results, pass through
                return context

            # Build context injection
            injection = "\n\n<!-- RAG Context (relevant project files) -->\n"

            for doc, distance in results:
                injection += f"\n### {doc.file_path} (chunk {doc.chunk_id})\n"
                injection += f"```\n{doc.content}\n```\n"

            injection += "\n<!-- End RAG Context -->\n"

            # Prepend to any existing response
            if context.response:
                context.response = f"{injection}\n\n{context.response}"
            else:
                context.response = injection

            return context

        except Exception as e:
            # Silently fail on errors (don't break conversation)
            sys.stderr.write(f"[RAG] Warning: Search failed: {e}\n")
            import traceback
            traceback.print_exc(file=sys.stderr)
            return context
