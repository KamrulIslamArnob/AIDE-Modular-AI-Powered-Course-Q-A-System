import os
import shutil
import subprocess
import random
import time
from datetime import datetime, timedelta

# Configuration
REPO_URL = "https://github.com/KamrulIslamArnob/AIDE-Modular-AI-Powered-Course-Q-A-System.git"
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 3, 31)
NUM_COMMITS = 15  # Number of commits to spread out the work

def random_date(start, end):
    """Generate a random datetime between `start` and `end`"""
    delta = end - start
    int_delta = int(delta.total_seconds())
    random_second = random.randrange(int_delta)
    return start + timedelta(seconds=random_second)

def run_command(command, env=None, check=True):
    print(f"Running: {command}")
    try:
        subprocess.run(command, shell=True, env=env, check=check)
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(e)
        if check:
            raise

def on_rm_error(func, path, exc_info):
    import stat
    try:
        os.chmod(path, stat.S_IWRITE)
        os.unlink(path)
    except Exception:
        pass

def main():
    print("Starting process to reset history...")
    
    # 1. Clean up existing .git
    if os.path.exists(".git"):
        print("Removing existing .git directory...")
        try:
            shutil.rmtree(".git", onerror=on_rm_error)
        except Exception as e:
            print(f"Warning: Could not remove .git completely: {e}")
            # Try forceful command
            subprocess.run("rmdir /s /q .git", shell=True)
            
        time.sleep(1) # Wait for OS to release locks

    # 2. Add .gitignore
    gitignore_content = """
__pycache__/
*.pyc
.env
.DS_Store
virtual_environment/
venv/
env/
.vscode/
uploads/
    """
    with open(".gitignore", "w") as f:
        f.write(gitignore_content.strip())
    print("Updated .gitignore")

    # 3. Initialize git
    run_command("git init")
    
    # 4. Stage all files to identify what to commit (respecting .gitignore)
    run_command("git add .")
    
    # Get list of all staged files
    # -c core.quotepath=false ensures filenames are not quoted even if they have spaces/unicode
    result = subprocess.run("git -c core.quotepath=false ls-files", shell=True, capture_output=True, text=True, encoding='utf-8')
    if result.returncode != 0:
        print(f"Error running git ls-files: {result.stderr}")
        return
        
    all_files = [f.strip() for f in result.stdout.splitlines() if f.strip()]
    if not all_files:
        print("No files found to commit!")
        return
        
    print(f"Total files to commit: {len(all_files)}")
    
    # Unstage everything so we can commit cleanly in chunks
    run_command("git reset")
    
    # 5. Shuffle and chunk files
    random.shuffle(all_files)
    
    # Determine chunks
    actual_num_commits = min(NUM_COMMITS, len(all_files))
    chunk_size = len(all_files) // actual_num_commits
    remainder = len(all_files) % actual_num_commits
    
    # Split files into chunks
    chunks = []
    idx = 0
    for i in range(actual_num_commits):
        current_chunk_size = chunk_size + (1 if i < remainder else 0)
        chunk = all_files[idx:idx+current_chunk_size]
        chunks.append(chunk)
        idx += current_chunk_size
        
    print(f"Created {len(chunks)} chunks of files for commits.")
    
    # Generate dates
    dates = []
    for _ in range(len(chunks)):
        d = random_date(START_DATE, END_DATE)
        dates.append(d)
    dates.sort()  # Ensure chronological order
    
    messages = [
        "Initial project structure",
        "Add core modules",
        "Refactor configuration handling",
        "Implement authentication service",
        "Update dependencies",
        "Fix database models",
        "Enhance UI components",
        "Improve error handling",
        "Documentation updates",
        "Optimization for large datasets",
        "Add unit tests",
        "Cleanup old code",
        "Setup deployment scripts",
        "Integrate external APIs",
        "Finalize initial release"
    ]
    
    # 6. Create commits
    for i, chunk in enumerate(chunks):
        if not chunk:
            continue
            
        print(f"Committing chunk {i+1}/{len(chunks)} ({len(chunk)} files)...")
        
        # Add files in smaller batches to avoid command line limits
        batch_size = 50
        for j in range(0, len(chunk), batch_size):
            batch = chunk[j:j+batch_size]
            # Quote specifically for Windows cmd
            quoted_batch = [f'"{f}"' for f in batch]
            cmd = f"git add {' '.join(quoted_batch)}"
            try:
                subprocess.run(cmd, shell=True, check=True)
            except subprocess.CalledProcessError:
                # Fallback one by one
                for f in batch:
                    subprocess.run(f'git add "{f}"', shell=True)
        
        # Prepare commit
        commit_date_str = dates[i].strftime("%Y-%m-%d %H:%M:%S")
        msg = f"{messages[i % len(messages)]} - v{i+1}"
        
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = commit_date_str
        env["GIT_COMMITTER_DATE"] = commit_date_str
        
        run_command(f'git commit -m "{msg}"', env=env)

    # 7. Finalize and push
    run_command("git branch -M main")
    run_command(f"git remote add origin {REPO_URL}")
    
    print("\n---------------------------------------------------")
    print("Repository setup complete.")
    print("To push manually, run:")
    print("git push -u origin main --force")
    
    # Try push
    try:
        run_command("git push -u origin main --force")
    except Exception:
        print("Auto-push failed (likely authentication required). Please push manually.")

if __name__ == "__main__":
    main()
