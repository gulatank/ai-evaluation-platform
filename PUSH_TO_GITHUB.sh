#!/bin/bash
# Script to push code to GitHub
# GitHub account: https://github.com/gulatank

# Step 1: Create repository on GitHub first at https://github.com/new
# Repository name suggestion: ai-evaluation-platform

# Step 2: Add remote (replace REPO_NAME with your chosen name)
REPO_NAME="ai-evaluation-platform"  # Change this to your preferred name

echo "Adding remote repository..."
git remote add origin https://github.com/gulatank/${REPO_NAME}.git

# Step 3: Push to GitHub
echo "Pushing to GitHub..."
git branch -M main
git push -u origin main

echo "✅ Done! Check your repository at: https://github.com/gulatank/${REPO_NAME}"

