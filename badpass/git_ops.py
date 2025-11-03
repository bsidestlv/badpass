"""Git operations for syncing with GitHub."""

import os
import subprocess
from typing import Optional


def check_repo_status(repo_path: str) -> bool:
    """Check if directory is a git repository.
    
    Args:
        repo_path: Path to check
        
    Returns:
        True if directory is a git repo, False otherwise
    """
    git_dir = os.path.join(repo_path, '.git')
    return os.path.exists(git_dir) and os.path.isdir(git_dir)


def init_repo(repo_url: Optional[str], local_path: str) -> None:
    """Initialize or clone a git repository.
    
    Args:
        repo_url: GitHub repository URL (if None, initialize new repo)
        local_path: Local path for the repository
        
    Raises:
        subprocess.CalledProcessError: If git command fails
    """
    os.makedirs(local_path, exist_ok=True)
    
    if repo_url:
        # Clone existing repository
        if check_repo_status(local_path):
            raise ValueError(f"Directory {local_path} is already a git repository")
        
        subprocess.run(
            ['git', 'clone', repo_url, local_path],
            check=True,
            capture_output=True
        )
    else:
        # Initialize new repository
        if check_repo_status(local_path):
            return  # Already a git repo
        
        subprocess.run(
            ['git', 'init'],
            cwd=local_path,
            check=True,
            capture_output=True
        )


def pull_changes(repo_path: str) -> None:
    """Pull latest changes from remote repository.
    
    Args:
        repo_path: Path to git repository
        
    Raises:
        ValueError: If not a git repository or no remote configured
        subprocess.CalledProcessError: If git pull fails for other reasons
    """
    if not check_repo_status(repo_path):
        raise ValueError(f"Directory {repo_path} is not a git repository")
    
    # Check if remote is configured
    result = subprocess.run(
        ['git', 'remote'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0 or not result.stdout.strip():
        raise ValueError("No remote repository configured. Use 'git remote add origin <url>' to add one.")
    
    # Try to pull
    result = subprocess.run(
        ['git', 'pull'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        error_msg = result.stderr.strip() or result.stdout.strip()
        raise ValueError(f"Git pull failed: {error_msg}")


def push_changes(repo_path: str, message: str) -> None:
    """Commit and push changes to remote repository.
    
    Args:
        repo_path: Path to git repository
        message: Commit message
        
    Raises:
        ValueError: If not a git repository
        subprocess.CalledProcessError: If git command fails
    """
    if not check_repo_status(repo_path):
        raise ValueError(f"Directory {repo_path} is not a git repository")
    
    # Add all changes
    subprocess.run(
        ['git', 'add', '.'],
        cwd=repo_path,
        check=True,
        capture_output=True
    )
    
    # Check if there are changes to commit
    result = subprocess.run(
        ['git', 'diff', '--cached', '--quiet'],
        cwd=repo_path,
        capture_output=True
    )
    
    if result.returncode == 0:
        # No changes to commit
        return
    
    # Commit changes
    subprocess.run(
        ['git', 'commit', '-m', message],
        cwd=repo_path,
        check=True,
        capture_output=True
    )
    
    # Push to remote (if remote exists)
    try:
        subprocess.run(
            ['git', 'push'],
            cwd=repo_path,
            check=True,
            capture_output=True
        )
    except subprocess.CalledProcessError:
        # No remote configured, that's okay
        pass

