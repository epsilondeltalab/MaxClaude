# Local RAG Mod

Per-project semantic search with embeddings for context-aware conversations.

## What It Does

- **Semantic search**: Find relevant code/docs using embeddings, not just keywords
- **Auto-injection**: Automatically injects relevant context before each message
- **Per-project**: Each project has its own index (no cross-contamination)
- **Shared model**: Single embedding model shared across all projects (saves space)
- **Fast**: <100ms search time, <10s indexing for 1000+ files

## Architecture

```
~/.maxclaude/models/
└── embeddings/
    └── all-MiniLM-L6-v2/  (80MB, shared)

Project/.MaxClaude/
└── rag/
    ├── index.faiss        (vector index)
    ├── docs.json          (document metadata)
    └── config.json        (indexing settings)
```

## First Run

On first use, the mod will:

1. Check dependencies (sentence-transformers, faiss-cpu)
2. Ask where to store embedding model (default: ~/.maxclaude/models/)
3. Download model (80MB, one-time)
4. Ask to index project
5. Index files (*.py, *.md, *.txt, *.json, *.yaml)

```
[RAG] Embedding model not found.
[RAG] Model: sentence-transformers/all-MiniLM-L6-v2 (80MB)
[RAG]
[RAG] Where should I store the embedding model?
[RAG] 1. ~/.maxclaude/models/ (recommended)
[RAG] 2. Custom path
[RAG]
[RAG] Choice [1]: 1
[RAG]
[RAG] Downloading model... (80MB)
[RAG] Model installed to ~/.maxclaude/models/
[RAG]
[RAG] Index this project? (y/n) [y]: y
[RAG] Indexing 342 files...
[RAG] ✅ Indexed 342 files (876 chunks) in 4.2s
[RAG]
[RAG] ✅ Ready! RAG will auto-inject relevant context.
```

## Dependencies

```bash
pip install sentence-transformers faiss-cpu
```

Optional (for GPU acceleration):
```bash
pip install faiss-gpu  # instead of faiss-cpu
```

## Configuration

Edit `mods/local-rag/mod.json`:

```json
{
  "config": {
    "model_name": "sentence-transformers/all-MiniLM-L6-v2",
    "top_k": 3,
    "auto_index": true,
    "auto_inject": true,
    "extensions": [".py", ".md", ".txt", ".json", ".yaml", ".yml"],
    "exclude_dirs": [
      ".git", "__pycache__", ".pytest_cache",
      "node_modules", "venv", ".venv",
      ".MaxClaude", "dist", "build"
    ]
  }
}
```

- `model_name`: Hugging Face model identifier
- `top_k`: Number of results to inject (default: 3)
- `auto_index`: Auto-index on first run
- `auto_inject`: Auto-inject context before each message
- `extensions`: File extensions to index
- `exclude_dirs`: Directories to skip

## CLI Tool

Manual indexing and management:

```bash
# Index current project
./bin/maxclaude-index index

# Download model manually
./bin/maxclaude-index download

# Search indexed documents
./bin/maxclaude-index search "authentication logic"

# Show stats
./bin/maxclaude-index stats
```

## How It Works

### Indexing

1. Scans project for matching file extensions
2. Chunks text into 512-char segments (50-char overlap)
3. Encodes chunks into 384-dimensional embeddings
4. Stores embeddings in FAISS index
5. Saves metadata (file path, content, hash, timestamp)

### Searching

1. User sends message to Claude
2. RAG encodes message into embedding
3. FAISS finds top-k most similar chunks
4. Injects chunks as context:

```markdown
<!-- RAG Context (relevant project files) -->

### src/auth.py (chunk 0)
\`\`\`
def authenticate_user(username, password):
    # Authentication logic...
\`\`\`

### docs/architecture.md (chunk 2)
\`\`\`
## Authentication Flow
1. User submits credentials...
\`\`\`

<!-- End RAG Context -->

[Original user message]
```

5. Claude receives enriched context

## Performance

**Embedding Model**: all-MiniLM-L6-v2
- Size: 80MB
- Speed: 14,000 sentences/sec on CPU
- Dimensions: 384
- License: Apache 2.0

**Indexing** (CPU):
- 1,000 files: ~10 seconds
- 10,000 files: ~100 seconds
- Incremental updates: <1 second

**Search** (CPU):
- <100ms per query (exact search)
- <10ms per query (approximate search, large indices)

## Incremental Updates

Future version will include file watching for automatic re-indexing:

```python
# Watch for file changes
# Debounce (5 seconds after last change)
# Re-index modified files only
```

## Embedding Model Options

**all-MiniLM-L6-v2** (default):
- ✅ Fast on CPU
- ✅ Small (80MB)
- ✅ Good quality for code
- ⚠️ English-only

**nomic-embed-text-v1.5** (alternative):
- ✅ Better quality
- ✅ Multilingual
- ⚠️ Larger (550MB)
- ⚠️ Slower on CPU (needs GPU)

To use alternative model, edit `mod.json`:
```json
{
  "config": {
    "model_name": "nomic-ai/nomic-embed-text-v1.5"
  }
}
```

## Troubleshooting

**"ModuleNotFoundError: No module named 'sentence_transformers'"**
```bash
pip install sentence-transformers
```

**"ModuleNotFoundError: No module named 'faiss'"**
```bash
pip install faiss-cpu
```

**Model download fails**
- Check internet connection
- Try manual download: `./bin/maxclaude-index download`

**Search returns no results**
- Check if project is indexed: `./bin/maxclaude-index stats`
- Re-index: `./bin/maxclaude-index index`

**Slow indexing**
- Normal for large projects (10k+ files)
- Use GPU: `pip install faiss-gpu` (requires CUDA)

## Disabling

To disable RAG:

**Option 1**: Set `enabled: false` in `mod.json`

**Option 2**: Set `auto_inject: false` to keep index but disable injection

**Option 3**: Remove mod directory: `rm -rf mods/local-rag/`

## License

Part of MaxClaude v0.08
