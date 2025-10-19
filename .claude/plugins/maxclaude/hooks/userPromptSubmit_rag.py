#!/usr/bin/env python3
"""
UserPromptSubmit hook for RAG context injection.

Reads user prompt from stdin, searches RAG index, outputs context to stdout.
Must complete in <1500ms and never block user (always exit 0).
"""

import sys
import json
import threading
from pathlib import Path


def timeout_wrapper(func, timeout_sec=1.5):
    """
    Windows-compatible timeout wrapper (no signal module).

    Args:
        func: Function to execute
        timeout_sec: Timeout in seconds

    Returns:
        Function result or None if timeout
    """
    result = [None]
    exception = [None]

    def target():
        try:
            result[0] = func()
        except Exception as e:
            exception[0] = e

    thread = threading.Thread(target=target)
    thread.daemon = True
    thread.start()
    thread.join(timeout=timeout_sec)

    if thread.is_alive():
        sys.stderr.write("[RAG] Timeout after {:.1f}s\n".format(timeout_sec))
        return None

    if exception[0]:
        raise exception[0]

    return result[0]


def main():
    """Main hook execution."""
    try:
        # 1. Read hook input from stdin
        data = json.load(sys.stdin)
        prompt = data["prompt"]
        cwd = Path(data["cwd"])

        # 2. Initialize RAG (add parent directory to path)
        plugin_root = Path(__file__).parent.parent
        sys.path.insert(0, str(plugin_root))

        from core.rag_manager import RAGManager

        # 3. Check if index exists (fast check - no model loading)
        rag = RAGManager(project_root=cwd)

        if not rag.index_exists():
            # No index - silently skip (no stdout, no errors)
            # User can build index by asking Claude
            return

        # 4. Search for relevant context (with timeout protection)
        def search_rag():
            results = rag.search(prompt, top_k=3)
            return results

        results = timeout_wrapper(search_rag, timeout_sec=1.5)

        if results is None:
            # Timeout occurred - logged to stderr by wrapper
            return

        if not results:
            # No results found - silently continue
            return

        # 5. Format context as markdown with HTML comment delimiters
        context_lines = ["<!-- RAG Context -->", ""]

        for doc, distance in results:
            # Add file path header
            context_lines.append(f"### {doc.file_path}")

            # Add code block with language detection
            lang = detect_language(doc.file_path)
            context_lines.append(f"```{lang}")
            context_lines.append(doc.content)
            context_lines.append("```")
            context_lines.append("")

        context_lines.append("<!-- End RAG Context -->")
        context_lines.append("")

        # 6. Output to stdout (Claude Code will prepend this to user prompt)
        print("\n".join(context_lines), end="")

    except KeyError as e:
        # Missing required field in stdin JSON
        sys.stderr.write(f"[RAG] Invalid hook input: missing {e}\n")

    except ImportError as e:
        # RAG dependencies not installed
        sys.stderr.write(f"[RAG] Import error: {e}\n")
        sys.stderr.write("[RAG] Run: pip install sentence-transformers faiss-cpu\n")

    except Exception as e:
        # Any other error - log but don't block
        sys.stderr.write(f"[RAG] Error: {e}\n")

    finally:
        # ALWAYS exit 0 - never block user
        sys.exit(0)


def detect_language(file_path):
    """
    Detect programming language from file extension for syntax highlighting.

    Args:
        file_path: Path to file (string or Path)

    Returns:
        Language identifier for markdown code block
    """
    file_path = Path(file_path)
    ext = file_path.suffix.lower()

    lang_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".tsx": "tsx",
        ".jsx": "jsx",
        ".java": "java",
        ".cpp": "cpp",
        ".c": "c",
        ".h": "c",
        ".hpp": "cpp",
        ".cs": "csharp",
        ".go": "go",
        ".rs": "rust",
        ".rb": "ruby",
        ".php": "php",
        ".swift": "swift",
        ".kt": "kotlin",
        ".scala": "scala",
        ".sh": "bash",
        ".bash": "bash",
        ".zsh": "zsh",
        ".fish": "fish",
        ".ps1": "powershell",
        ".r": "r",
        ".sql": "sql",
        ".html": "html",
        ".css": "css",
        ".scss": "scss",
        ".sass": "sass",
        ".md": "markdown",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".xml": "xml",
        ".toml": "toml",
        ".ini": "ini",
        ".conf": "conf",
        ".txt": "text",
    }

    return lang_map.get(ext, "")


if __name__ == "__main__":
    main()
