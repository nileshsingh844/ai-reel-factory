# GitHub Integration Guide

This guide covers connecting your AI Reel Factory project to GitHub with secure secret management.

## Quick Start (5 Steps)

### 1. Create GitHub Repository

```bash
# Go to https://github.com/new
# Create new repository: "ai-reel-factory"
# Don't initialize with README (we have one)
# Click "Create repository"
```

### 2. Add GitHub Remote and Push Code

```bash
cd ~/Desktop/reel_project

# Add GitHub remote
git remote add origin https://github.com/YOUR_USERNAME/ai-reel-factory.git
git branch -M main

# Stage and commit all files
git add .
git commit -m "Initial commit: AI Reel Factory with LLM providers"

# Push to GitHub
git push -u origin main
```

### 3. Set Up GitHub Secrets

Navigate to your repo → Settings → Secrets and variables → Actions → New repository secret

**Add these secrets:**

#### For Groq (if using Groq provider)
- **Name**: `GROQ_API_KEY`
- **Value**: Your API key from https://console.groq.com

#### For Video Sources (optional)
- **Name**: `PEXELS_API_KEY`
- **Value**: Your key from https://www.pexels.com/api/
- **Name**: `PIXABAY_API_KEY`
- **Value**: Your key from https://pixabay.com/api/

### 4. For Ollama (if using Ollama provider)
- **Name**: `OLLAMA_API_URL`
- **Value**: `http://localhost:11434` (or your Ollama server URL)

### 5. Verify Setup

Push a test commit:
```bash
git add .
git commit -m "Update: GitHub integration complete"
git push
```

GitHub Actions will automatically run CI/CD pipeline. Check Actions tab to see status.

---

## Local Development Setup

### Create .env File (Local Only)

**Do NOT commit this file** - it's in .gitignore

```bash
cat > ~/.env << 'EOF'
# LLM Providers
API_GROQ_API_KEY=your_groq_key_here
API_OLLAMA_API_URL=http://localhost:11434

# Video Sources (optional)
API_PEXELS_API_KEY=your_pexels_key_here
API_PIXABAY_API_KEY=your_pixabay_key_here

# Application
APP_LLM_PROVIDER=groq
APP_LOG_LEVEL=INFO

# Storage
STORAGE_HOT_PATH=/home/nilesh/Desktop/reel_project/storage/hot
STORAGE_COLD_PATH=/home/nilesh/Desktop/reel_project/storage/cold
EOF
```

### Run Locally

```bash
# Install/update dependencies
pip install -r requirements.txt

# Run application
python main.py
```

The app loads `.env` automatically for local development.

---

## How GitHub Secrets Work

### In GitHub Actions (CI/CD)

GitHub Actions workflow automatically has access to secrets:

```yaml
# In .github/workflows/ci.yml
env:
  API_GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
```

The secret becomes an environment variable during workflow execution.

### In Local Development

Your `.env` file provides the same variables:

```bash
API_GROQ_API_KEY=your_actual_key
```

### In Application Code

Access secrets consistently in both environments:

```python
from config.settings import Settings

settings = Settings()
api_key = settings.api_keys.GROQ_API_KEY

# Or use the helper:
from config.secrets import get_groq_api_key
key = get_groq_api_key()
```

---

## GitHub Repository Structure

```
ai-reel-factory/
├── .github/
│   └── workflows/
│       └── ci.yml           # CI/CD pipeline
├── .gitignore               # Excludes sensitive files
├── .env.example             # Template (no secrets)
├── requirements.txt         # Python dependencies
├── main.py                  # Application entry
├── config/
│   ├── settings.py         # Configuration
│   └── secrets.py          # Secret management
├── providers/
│   ├── groq_provider.py    # Groq LLM
│   └── ollama_provider.py  # Ollama LLM
├── api/                    # API endpoints
├── ui/                     # Web interface
├── models/                 # Database models
├── db/                     # Database config
├── workflow/               # State machine
├── repositories/           # Data access
├── tests/                  # Test suite
└── README.md               # Documentation
```

---

## CI/CD Pipeline

### Automatic Triggers

The workflow runs on:
- Every push to `main`, `master`, or `develop`
- Every pull request to `main`, `master`, or `develop`

### Pipeline Stages

1. **Test**
   - Install Python 3.12
   - Install dependencies
   - Run syntax checks
   - Run tests (if available)
   - Check imports

2. **Code Quality**
   - Verify all imports work
   - Basic linting

3. **Docker** (optional)
   - Build Docker image
   - Verify Dockerfile works

### View Results

Go to your repo → Actions tab → see latest workflow run

---

## Secret Management Best Practices

### ✅ DO

- ✅ Store sensitive data in GitHub Secrets
- ✅ Use environment variables to access secrets
- ✅ Keep .env in .gitignore
- ✅ Use .env.example as template with dummy values
- ✅ Rotate API keys regularly
- ✅ Use different keys for different environments

### ❌ DON'T

- ❌ Commit .env file
- ❌ Hardcode secrets in code
- ❌ Share API keys in pull requests
- ❌ Use same key for dev/prod
- ❌ Log sensitive data
- ❌ Commit secrets by accident

---

## Common Workflows

### Deploy to Heroku/Railway/Render

Add to your CI workflow:

```yaml
- name: Deploy
  run: |
    # Set environment variables
    export API_GROQ_API_KEY=${{ secrets.GROQ_API_KEY }}
    # Deploy command
    heroku deploy
```

### Run Tests with Real API Keys

```yaml
- name: Run Tests
  env:
    API_GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
  run: pytest tests/
```

### Create Release

```bash
git tag v1.0.0
git push origin v1.0.0
# GitHub automatically creates Release
```

---

## Troubleshooting

### "Secret not found in workflow"

```yaml
# Wrong:
env:
  KEY: ${{ GROQ_API_KEY }}  # No secrets. prefix!

# Correct:
env:
  KEY: ${{ secrets.GROQ_API_KEY }}
```

### "Can't load .env locally"

```bash
# Verify file exists
ls -la .env

# Check format (no spaces around =)
cat .env | grep API_GROQ_API_KEY

# Reload python environment
python -c "import os; print(os.getenv('API_GROQ_API_KEY'))"
```

### "API key not working in action"

1. Check secret is actually set: Settings → Secrets → verify name
2. Check workflow uses `${{ secrets.NAME }}`
3. Check secret doesn't have extra spaces/newlines
4. Try regenerating API key and updating secret

---

## GitHub Actions Secrets Reference

| Use | Secret Name | Example Value |
|-----|-------------|--------------|
| Groq LLM | `GROQ_API_KEY` | gsk_xxxxx... |
| Ollama URL | `OLLAMA_API_URL` | http://localhost:11434 |
| Pexels | `PEXELS_API_KEY` | xxxxx |
| Pixabay | `PIXABAY_API_KEY` | xxxxx |

---

## Next Steps

1. ✅ Create GitHub repository
2. ✅ Configure GitHub Secrets
3. ✅ Push code to main branch
4. ✅ Verify CI/CD runs successfully
5. ✅ Set up local .env for development
6. ✅ Start developing and committing!

---

## Useful GitHub Commands

```bash
# Check remote
git remote -v

# Update local from GitHub
git pull origin main

# Create new branch
git checkout -b feature/my-feature

# Push new branch
git push -u origin feature/my-feature

# Create pull request
# Go to https://github.com/USERNAME/ai-reel-factory/pulls

# Sync fork with upstream
git fetch upstream
git rebase upstream/main
git push -f origin main
```

---

## Resources

- GitHub Secrets: https://docs.github.com/en/actions/security-guides/using-secrets-in-github-actions
- GitHub Actions: https://docs.github.com/en/actions
- AI Reel Factory Repo: https://github.com/YOUR_USERNAME/ai-reel-factory
- Groq API: https://console.groq.com/docs
- Ollama: https://ollama.ai

