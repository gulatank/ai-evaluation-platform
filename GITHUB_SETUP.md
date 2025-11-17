# GitHub Setup Guide

## ✅ Security Check Complete

Your API key is **safe**:
- ✅ `.env` file is in `.gitignore` (will NOT be committed)
- ✅ API key is only in `.env` (not hardcoded in code)
- ✅ `.env.example` template is included (without real key)

## Next Steps to Push to GitHub

### 1. Create a GitHub Repository

1. Go to https://github.com/new
2. Create a new repository (e.g., `ai-evaluation-platform`)
3. **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. Copy the repository URL

### 2. Add Remote and Push

Run these commands (replace `YOUR_USERNAME` and `REPO_NAME` with your actual values):

```bash
# Add remote (replace with your GitHub repo URL)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Or if using SSH:
# git remote add origin git@github.com:YOUR_USERNAME/REPO_NAME.git

# Commit all files
git commit -m "Initial commit: AI Agentic Output Evaluation Platform"

# Push to GitHub
git branch -M main
git push -u origin main
```

### 3. Verify Nothing Sensitive Was Pushed

After pushing, check on GitHub that:
- ✅ `.env` file is NOT visible
- ✅ `test_result.json` files are NOT visible
- ✅ Only code and documentation files are present

## Files That Will Be Pushed

✅ **Safe to push:**
- All Python code (`core/`, `main.py`, etc.)
- Configuration files (`config/`, `requirements.txt`)
- Documentation (`.md` files)
- `.gitignore`
- `.env.example` (template without real key)

❌ **NOT pushed (ignored):**
- `.env` (contains your API key)
- `test_result.json`, `test_results.json` (test outputs)
- `__pycache__/`, `*.pyc` (Python cache)
- `.DS_Store` (macOS files)

## If You Need to Remove Committed Secrets

If you accidentally committed `.env` before adding it to `.gitignore`:

```bash
# Remove from git history (CAREFUL - this rewrites history)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# Force push (WARNING: This will overwrite remote history)
git push origin --force --all
```

## Quick Commands Summary

```bash
# Check what will be committed
git status

# Verify .env is ignored
git check-ignore .env

# Add all files
git add .

# Commit
git commit -m "Initial commit: AI Agentic Output Evaluation Platform"

# Add remote (replace URL)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Push
git push -u origin main
```

