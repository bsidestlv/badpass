# Quick Start Guide

## Installation

### Option 1: Install as a package (Recommended)
```bash
cd /Users/guyh/Source/BadPass
pip install -r requirements.txt
pip install -e .
```

After installation, you can use the `badpass` command from anywhere:
```bash
badpass --help
```

### Option 2: Run directly without installation
```bash
cd /Users/guyh/Source/BadPass
pip install -r requirements.txt

# Run using Python module
PYTHONPATH=/Users/guyh/Source/BadPass python3 -m badpass.cli --help
```

## Basic Usage

### 1. Initialize a repository
```bash
# Create a new repository (in current directory)
badpass init

# Or clone from GitHub
badpass init https://github.com/yourusername/password-repo.git
```

### 2. Add your first user
```bash
badpass add-user alice
# You'll be prompted to enter and confirm a password
```

### 3. Add a password entry
```bash
badpass add-password Gmail user@example.com mypassword123 --notes "Personal email"
# You'll be prompted for your database access password
```

### 4. List all passwords
```bash
badpass list-passwords
```

### 5. Get a password
```bash
badpass get-password Gmail
# You'll be prompted for your database access password
```

### 6. Delete a password
```bash
badpass delete-password Gmail
# You'll be prompted for your database access password
```

### 7. Sync with GitHub
```bash
badpass sync
```

## Example Workflow

```bash
# 1. Navigate to where you want your password database
cd ~/Documents
mkdir my-passwords
cd my-passwords

# 2. Initialize repository
badpass init

# 3. Add yourself as the first user
badpass add-user alice
# Enter password when prompted

# 4. Add some passwords
badpass add-password Gmail alice@gmail.com mygmailpass --notes "Personal"
badpass add-password GitHub alice mygithubpass --notes "Development"

# 5. List them
badpass list-passwords

# 6. Retrieve a password
badpass get-password Gmail

# 7. If using GitHub, commit and push
git add .
git commit -m "Add passwords"
git push
```

## Troubleshooting

### If `badpass` command not found:
- Make sure you ran `pip install -e .`
- Or use: `PYTHONPATH=/Users/guyh/Source/BadPass python3 -m badpass.cli`

### If you get "Database file not found":
- Make sure you're in a directory where you ran `badpass init`
- Or navigate to the directory containing `passwords.json`

### If you get import errors:
- Make sure you installed dependencies: `pip install -r requirements.txt`
- Make sure you're using Python 3.8+

