# Fix Push Error

The remote repository has changes that your local doesn't have (likely a README or license file was created on GitHub).

## Option 1: Pull and Merge (Recommended)

```bash
cd /Users/guyh/Source/BadPass
git pull origin main --allow-unrelated-histories
# Resolve any merge conflicts if they occur
git push -u origin main
```

## Option 2: Force Push (Overwrites remote - use with caution!)

Only use this if you're sure you want to overwrite what's on GitHub:

```bash
cd /Users/guyh/Source/BadPass
git push -u origin main --force
```

## Option 3: Pull with Rebase

```bash
cd /Users/guyh/Source/BadPass
git pull --rebase origin main
git push -u origin main
```

I recommend Option 1 to preserve any files that might have been created on GitHub.

