# Instructions to Push to GitHub

Run these commands in your terminal from the `/Users/guyh/Source/BadPass` directory:

```bash
cd /Users/guyh/Source/BadPass

# Initialize git repository (if not already initialized)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: BadPass password manager"

# Add remote repository
git remote add origin https://github.com/bsidestlv/badpass.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

If you get authentication errors, you may need to:
- Use a personal access token instead of password
- Set up SSH keys
- Or use GitHub CLI: `gh auth login` then `git push -u origin main`

