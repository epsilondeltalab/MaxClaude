#!/usr/bin/env python3
"""
MaxClaude Plugin Installer
Automated setup for dependencies, models, and initial configuration.
"""

import sys
import subprocess
import os
import json
from pathlib import Path
import importlib.util


def print_header(text):
    """Print section header."""
    print(f"\n{'=' * 60}")
    print(f"  {text}")
    print(f"{'=' * 60}\n")


def print_status(status, message):
    """Print status message with icon."""
    icons = {
        "success": "✅",
        "error": "❌",
        "warning": "⚠️",
        "info": "ℹ️",
        "progress": "⏳"
    }
    icon = icons.get(status, "•")
    print(f"{icon} {message}")


def check_package_installed(package_name, import_name=None):
    """
    Check if a Python package is installed.

    Args:
        package_name: Package name for pip (e.g., 'sentence-transformers')
        import_name: Module name for import (e.g., 'sentence_transformers')

    Returns:
        bool: True if installed, False otherwise
    """
    if import_name is None:
        import_name = package_name.replace('-', '_')

    spec = importlib.util.find_spec(import_name)
    return spec is not None


def install_package(package_spec):
    """
    Install a Python package using pip.

    Args:
        package_spec: Package specification (e.g., 'sentence-transformers>=2.0.0')

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", package_spec],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        return True
    except subprocess.CalledProcessError:
        return False


def check_and_install_dependencies():
    """Check and install required Python dependencies."""
    print_header("Step 1: Python Dependencies")

    dependencies = [
        ("sentence-transformers", "sentence_transformers", "sentence-transformers>=2.0.0"),
        ("faiss-cpu", "faiss", "faiss-cpu>=1.7.0"),
        ("numpy", "numpy", "numpy>=1.19.0"),
        ("torch", "torch", "torch>=1.9.0"),
    ]

    missing = []
    installed = []

    # Check what's installed
    for pkg_name, import_name, pip_spec in dependencies:
        if check_package_installed(pkg_name, import_name):
            print_status("success", f"{pkg_name} is already installed")
            installed.append(pkg_name)
        else:
            print_status("warning", f"{pkg_name} is NOT installed")
            missing.append((pkg_name, pip_spec))

    if not missing:
        print_status("success", "All dependencies are installed!")
        return True

    # Ask to install missing packages
    print(f"\nMissing packages: {', '.join([pkg for pkg, _ in missing])}")
    print("Total download size: ~500-800MB (includes PyTorch)")

    response = input("\nInstall missing packages now? [Y/n]: ").strip().lower()
    if response and response != 'y':
        print_status("warning", "Skipping dependency installation")
        print_status("info", "RAG features will not work until dependencies are installed")
        print_status("info", f"To install manually: pip install -r requirements.txt")
        return False

    # Install missing packages
    print()
    for pkg_name, pip_spec in missing:
        print_status("progress", f"Installing {pkg_name}... (this may take a few minutes)")
        if install_package(pip_spec):
            print_status("success", f"{pkg_name} installed successfully")
        else:
            print_status("error", f"Failed to install {pkg_name}")
            print_status("info", f"Try manually: pip install {pip_spec}")
            return False

    print_status("success", "All dependencies installed!")
    return True


def check_model_exists():
    """Check if embedding model exists."""
    home = Path.home()
    model_path = home / ".maxclaude" / "models" / "embeddings" / "all-MiniLM-L6-v2"

    if model_path.exists():
        # Check if it has the required files
        required_files = ["config.json", "pytorch_model.bin"]
        if all((model_path / f).exists() for f in required_files):
            return model_path

    return None


def download_embedding_model():
    """Download the embedding model."""
    print_header("Step 2: Embedding Model")

    existing_model = check_model_exists()
    if existing_model:
        print_status("success", f"Embedding model already exists at: {existing_model}")
        return True

    print_status("info", "Embedding model not found")
    print("Model: sentence-transformers/all-MiniLM-L6-v2")
    print("Size: ~80MB")
    print("Purpose: Semantic search for code context")

    home = Path.home()
    default_path = home / ".maxclaude" / "models" / "embeddings" / "all-MiniLM-L6-v2"

    print(f"\nDefault location: {default_path}")
    response = input("Use default location? [Y/n]: ").strip().lower()

    if response and response != 'y':
        custom_path = input("Enter custom path: ").strip()
        model_path = Path(custom_path)
    else:
        model_path = default_path

    # Create directory
    try:
        model_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print_status("error", f"Cannot create directory: {e}")
        return False

    # Download model
    print_status("progress", "Downloading model... (this may take a few minutes)")

    try:
        from sentence_transformers import SentenceTransformer

        # Download to temporary location first
        print("Downloading from Hugging Face...")
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

        # Save to target location
        model.save(str(model_path))

        print_status("success", f"Model downloaded to: {model_path}")
        return True

    except ImportError:
        print_status("error", "sentence-transformers not installed")
        print_status("info", "Run this script again after installing dependencies")
        return False
    except Exception as e:
        print_status("error", f"Download failed: {e}")
        return False


def offer_project_indexing():
    """Offer to index the current project."""
    print_header("Step 3: Project Indexing (Optional)")

    cwd = Path.cwd()
    print(f"Current directory: {cwd}")
    print("\nIndexing will scan your project files and create a searchable index.")
    print("This enables RAG to auto-inject relevant code context.")

    response = input("\nIndex this project now? [Y/n]: ").strip().lower()

    if response and response != 'y':
        print_status("info", "Skipping indexing")
        print_status("info", "You can index later by asking Claude: 'Build RAG index'")
        return

    # Import RAG manager
    try:
        plugin_root = Path(__file__).parent
        sys.path.insert(0, str(plugin_root))
        from core.rag_manager import RAGManager

        print_status("progress", "Indexing project files...")

        rag = RAGManager(project_root=cwd)

        # Count files to index
        extensions = [".py", ".md", ".txt", ".json", ".yaml", ".yml", ".js", ".ts", ".tsx", ".jsx"]
        exclude_dirs = {".git", "__pycache__", "node_modules", "venv", ".venv", "dist", "build"}

        files_to_index = []
        for ext in extensions:
            for file_path in cwd.rglob(f"*{ext}"):
                if not any(excluded in file_path.parts for excluded in exclude_dirs):
                    files_to_index.append(file_path)

        if not files_to_index:
            print_status("warning", "No files found to index")
            return

        print(f"Found {len(files_to_index)} files to index")

        # Index files
        indexed_count = 0
        for file_path in files_to_index:
            try:
                content = file_path.read_text(encoding='utf-8', errors='ignore')
                rag.add_document(str(file_path.relative_to(cwd)), content)
                indexed_count += 1
            except Exception as e:
                # Skip files that can't be read
                pass

        print_status("success", f"Indexed {indexed_count} files")
        print_status("success", "RAG is now ready to use!")

    except ImportError as e:
        print_status("error", f"Cannot import RAG manager: {e}")
    except Exception as e:
        print_status("error", f"Indexing failed: {e}")


def main():
    """Main installation flow."""
    print("\n" + "=" * 60)
    print("  MaxClaude Plugin Installer")
    print("  Version 0.10.0")
    print("=" * 60)

    print("\nThis script will:")
    print("  1. Check and install Python dependencies (~500MB)")
    print("  2. Download embedding model (~80MB)")
    print("  3. Optionally index your current project")

    response = input("\nContinue? [Y/n]: ").strip().lower()
    if response and response != 'y':
        print("\nInstallation cancelled.")
        return 1

    # Step 1: Dependencies
    deps_ok = check_and_install_dependencies()

    # Step 2: Model (only if deps installed)
    model_ok = False
    if deps_ok:
        model_ok = download_embedding_model()
    else:
        print_status("warning", "Skipping model download (dependencies not installed)")

    # Step 3: Index (only if model exists)
    if model_ok:
        offer_project_indexing()
    else:
        print_status("warning", "Skipping project indexing (model not available)")

    # Enable RAG mod if installation successful
    if deps_ok and model_ok:
        print("\nEnabling RAG mod...")
        try:
            plugin_root = Path(__file__).parent
            config_path = plugin_root / "config.json"

            with open(config_path, 'r') as f:
                config = json.load(f)

            if "local-rag" not in config.get("enabled_mods", []):
                config["enabled_mods"].append("local-rag")

                with open(config_path, 'w') as f:
                    json.dump(config, f, indent=2)

                print_status("success", "RAG mod enabled in config.json")
        except Exception as e:
            print_status("warning", f"Could not enable RAG mod: {e}")
            print_status("info", "Manually add 'local-rag' to enabled_mods in config.json")

    # Summary
    print_header("Installation Complete")

    if deps_ok and model_ok:
        print_status("success", "MaxClaude is ready to use!")
        print("\nNext steps:")
        print("  1. Restart Claude Code to reload the plugin")
        print("  2. Start chatting - RAG will auto-inject context")
        print("  3. Ask Claude to 'Build RAG index' to index other projects")
    elif deps_ok:
        print_status("warning", "Dependencies installed, but model download failed")
        print("\nTo complete setup:")
        print("  1. Run this script again to retry model download")
        print("  2. Or manually download: python -c 'from sentence_transformers import SentenceTransformer; SentenceTransformer(\"sentence-transformers/all-MiniLM-L6-v2\")'")
    else:
        print_status("warning", "Installation incomplete")
        print("\nTo complete setup:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Run this script again")

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInstallation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
