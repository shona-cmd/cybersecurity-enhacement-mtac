#!/usr/bin/env bash
# Helper to initialize a git repo and create a public GitHub repository using gh CLI.
# Usage: ./scripts/create_github_repo.sh <your-github-username> <repo-name>
set -euo pipefail
if [ "$#" -ne 2 ]; then
  echo "Usage: $0 <github-username> <repo-name>"
  exit 1
fi
USER="$1"
REPO="$2"

git init
git add .
git commit -m "Initial commit - NaashonSecureIoT"

echo "Create repo on GitHub (will prompt to authenticate if needed)"
gh repo create ${USER}/${REPO} --public --source=. --remote=origin --push

echo "Repository created: https://github.com/${USER}/${REPO}" 
