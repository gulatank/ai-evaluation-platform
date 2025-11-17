# Final Step: Push to GitHub

The remote is configured! Now you need to authenticate and push.

## Run This Command:

```bash
git push -u origin main
```

## When Prompted:

1. **Username**: `gulatank`
2. **Password**: Use a **Personal Access Token** (NOT your GitHub password)

## Get a Personal Access Token:

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Name it: `AI Evaluation Platform`
4. Select scope: **`repo`** (check the box)
5. Click **"Generate token"**
6. **Copy the token** (you'll only see it once!)
7. Use this token as your password when pushing

## Alternative: Use GitHub CLI (if installed)

```bash
gh auth login
git push -u origin main
```

## After Pushing:

Your code will be at: https://github.com/gulatank/ai-evaluation-platform

---

**Quick Command:**
```bash
git push -u origin main
```

Then enter:
- Username: `gulatank`  
- Password: `[paste your personal access token]`

