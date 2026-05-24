import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── 1. Configuration ───────────────────────────────────────────────────────
MODEL = "gemma4"
PROJECT_DIR = os.path.expanduser("~/ask-my-database")

# Files to read (skip large/binary files)
INCLUDE_EXTENSIONS = [".py", ".md", ".txt", ".yml", ".yaml", 
                      "Dockerfile", ".env.example"]
SKIP_FILES = ["venv", "venv311", "__pycache__", ".git", 
              "oracle-dba-model", ".pyc"]

# ── 2. Read project files ──────────────────────────────────────────────────
def read_project():
    project_context = {}
    path = Path(PROJECT_DIR)
    
    for file in path.rglob("*"):
        # Skip unwanted directories and files
        if any(skip in str(file) for skip in SKIP_FILES):
            continue
        if not file.is_file():
            continue
        if file.suffix not in INCLUDE_EXTENSIONS and file.name not in INCLUDE_EXTENSIONS:
            continue
        if file.stat().st_size > 50000:  # Skip files over 50KB
            continue
            
        try:
            content = file.read_text(encoding="utf-8")
            relative_path = str(file.relative_to(path))
            project_context[relative_path] = content
        except Exception:
            pass
    
    return project_context

# ── 3. Build context string ────────────────────────────────────────────────
def build_context(project_files):
    context = "PROJECT FILES:\n" + "="*50 + "\n\n"
    for filename, content in project_files.items():
        context += f"FILE: {filename}\n"
        context += "-"*40 + "\n"
        context += content[:2000]  # First 2000 chars per file
        context += "\n\n"
    return context

# ── 4. Ask Ollama ──────────────────────────────────────────────────────────
def ask_ollama(prompt):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=120
    )
    return response.json()["response"].strip()

# ── 5. Code Assistant ──────────────────────────────────────────────────────
def code_assistant(question, project_context):
    prompt = f"""You are an expert AI code assistant analyzing a Python project.

{project_context}

Based on the project files above, answer this question:
{question}

Be specific and reference actual code from the files when relevant."""

    return ask_ollama(prompt)

# ── 6. Special Commands ────────────────────────────────────────────────────
def explain_file(filename, project_files):
    if filename not in project_files:
        return f"File '{filename}' not found in project."
    
    content = project_files[filename]
    prompt = f"""You are an expert Python developer.
Explain what this file does, its main functions, and how it fits into the project:

FILE: {filename}
{content}

Provide a clear explanation with:
1. Purpose of the file
2. Main functions/classes
3. How it connects to other parts of the project"""
    
    return ask_ollama(prompt)

def suggest_improvements(filename, project_files):
    if filename not in project_files:
        return f"File '{filename}' not found in project."
    
    content = project_files[filename]
    prompt = f"""You are a senior Python developer doing a code review.
Review this file and suggest specific improvements:

FILE: {filename}
{content}

Provide:
1. Code quality improvements
2. Performance optimizations  
3. Security considerations
4. Best practices not followed
5. Specific code snippets showing the improvements"""
    
    return ask_ollama(prompt)

def generate_tests(filename, project_files):
    if filename not in project_files:
        return f"File '{filename}' not found in project."
    
    content = project_files[filename]
    prompt = f"""You are a Python testing expert.
Write unit tests for this file using pytest:

FILE: {filename}
{content}

Generate complete, runnable pytest tests covering:
1. Main functions
2. Edge cases
3. Error handling
Return only the test code."""
    
    return ask_ollama(prompt)


# ── 7. Main Loop ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🤖 Local AI Code Assistant (powered by Ollama + gemma4)")
    print("="*60)
    print("📁 Reading project files...")
    
    project_files = read_project()
    project_context = build_context(project_files)
    
    print(f"✅ Loaded {len(project_files)} files:")
    for f in project_files.keys():
        print(f"   • {f}")
    
    print("\n" + "="*60)
    print("Commands:")
    print("  ask <question>     — Ask anything about the project")
    print("  explain <file>     — Explain a specific file")
    print("  improve <file>     — Get improvement suggestions")
    print("  tests <file>       — Generate unit tests")
    print("  files              — List all loaded files")
    print("  quit               — Exit")
    print("="*60 + "\n")
    
    while True:
        try:
            user_input = input("🤖 You: ").strip()
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
            
        if not user_input:
            continue
            
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
            
        elif user_input.lower() == "files":
            print("\n📁 Loaded files:")
            for f in project_files.keys():
                print(f"   • {f}")
            print()
            
        elif user_input.lower().startswith("explain "):
            filename = user_input[8:].strip()
            print(f"\n⏳ Explaining {filename}...\n")
            result = explain_file(filename, project_files)
            print(f"🤖 Assistant:\n{result}\n")
            
        elif user_input.lower().startswith("improve "):
            filename = user_input[8:].strip()
            print(f"\n⏳ Reviewing {filename}...\n")
            result = suggest_improvements(filename, project_files)
            print(f"🤖 Assistant:\n{result}\n")
            
        elif user_input.lower().startswith("tests "):
            filename = user_input[6:].strip()
            print(f"\n⏳ Generating tests for {filename}...\n")
            result = generate_tests(filename, project_files)
            print(f"🤖 Assistant:\n{result}\n")
            
        elif user_input.lower().startswith("ask "):
            question = user_input[4:].strip()
            print(f"\n⏳ Thinking...\n")
            result = code_assistant(question, project_context)
            print(f"🤖 Assistant:\n{result}\n")
            
        else:
            # Default to asking
            print(f"\n⏳ Thinking...\n")
            result = code_assistant(user_input, project_context)
            print(f"🤖 Assistant:\n{result}\n")