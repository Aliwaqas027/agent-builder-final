# Security Best Practices

## 🔐 API Key Management

### ✅ DO

1. **Store all API keys in `.env` file**
   ```bash
   cp .env.example .env
   # Edit .env with your actual keys
   ```

2. **Never commit `.env` to version control**
   - The `.gitignore` file already excludes `.env`
   - Always verify before committing: `git status`

3. **Use environment variables in code**
   ```python
   import os
   from dotenv import load_dotenv
   
   load_dotenv()
   api_key = os.getenv("OPENAI_API_KEY")
   ```

4. **Rotate keys regularly**
   - Change API keys every 90 days
   - Immediately rotate if compromised

5. **Use different keys for different environments**
   - Development: Use test/limited keys
   - Production: Use production keys with appropriate limits

### ❌ DON'T

1. **Never hardcode API keys in source code**
   ```python
   # BAD - Never do this!
   api_key = "sk-proj-XXXXXXXXXXXXXXXX"
   ```

2. **Never commit API keys to Git**
   - Check files before committing
   - Use `git diff` to review changes

3. **Never share API keys in chat, email, or screenshots**
   - Keys can be extracted from images
   - Always redact sensitive information

4. **Never log API keys**
   ```python
   # BAD
   print(f"Using key: {api_key}")
   
   # GOOD
   print(f"Using key: {api_key[:8]}...")
   ```

## 🛡️ Current Security Measures

### Protected Files (in `.gitignore`)

- `.env` - Environment variables with API keys
- `final_config.py` - Configuration files with sensitive data
- `*.log` - Log files that might contain sensitive info

### Configuration Files

- **`.env.example`** - Template without real keys (safe to commit)
- **`.env`** - Your actual keys (never commit)

## 🚨 If API Keys Are Exposed

### Immediate Actions

1. **Revoke the exposed key immediately**
   - OpenAI: https://platform.openai.com/api-keys
   - Dify: Your Dify dashboard

2. **Generate new keys**
   - Create new API keys
   - Update your `.env` file

3. **Check for unauthorized usage**
   - Review API usage logs
   - Look for unusual activity

4. **Update your repository**
   ```bash
   # If key was committed to Git
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch .env" \
     --prune-empty --tag-name-filter cat -- --all
   ```

## 📋 Security Checklist

Before deploying or sharing your code:

- [ ] All API keys are in `.env` file
- [ ] `.env` is in `.gitignore`
- [ ] No hardcoded keys in source code
- [ ] No keys in comments or documentation
- [ ] `.env.example` has placeholder values only
- [ ] Verified with: `git grep -i "sk-proj"` (should return nothing)
- [ ] Verified with: `git grep -i "dify-"` (should return nothing)

## 🔍 Verify Your Setup

Run these commands to check for exposed keys:

```bash
# Check if .env is ignored
git check-ignore .env

# Search for potential API keys in tracked files
git grep -i "sk-proj"
git grep -i "dify-"

# Check what files are staged
git status
```

## 📚 Additional Resources

- [OpenAI API Key Best Practices](https://platform.openai.com/docs/guides/production-best-practices)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [GitHub Secret Scanning](https://docs.github.com/en/code-security/secret-scanning)

## ⚠️ Known Issues

**CRITICAL**: If you have a file named `final_config.py` with hardcoded keys:
- This file is already in `.gitignore`
- Delete it and use `.env` instead
- Never recreate it with real keys

## 🔄 Regular Maintenance

- **Weekly**: Review API usage logs
- **Monthly**: Check for exposed secrets in commits
- **Quarterly**: Rotate all API keys
- **Annually**: Security audit of the entire system
