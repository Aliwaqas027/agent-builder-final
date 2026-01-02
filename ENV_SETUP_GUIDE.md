# Environment Setup Guide

## Quick Setup

### Step 1: Copy the template
```bash
cp .env.example .env
```

### Step 2: Get your API keys

#### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-proj-` or `sk-`)
5. Paste it in your `.env` file

#### Dify API Key
1. Log in to your Dify account
2. Go to your dashboard
3. Navigate to API settings
4. Copy your API key
5. Paste it in your `.env` file

#### Dify Agent IDs
1. Create three agents in Dify:
   - Research Agent
   - Analysis Agent
   - Creative Agent
2. For each agent, copy its ID from the agent settings
3. Add them to your `.env` file

### Step 3: Verify your `.env` file

Your `.env` file should look like this:

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-proj-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# Dify Configuration
DIFY_API_KEY=your_actual_dify_key
DIFY_BASE_URL=https://api.dify.ai/v1

# Dify Agent IDs
RESEARCH_AGENT_ID=agent_id_here
ANALYSIS_AGENT_ID=agent_id_here
CREATIVE_AGENT_ID=agent_id_here

# Application Configuration
LOG_LEVEL=INFO
FLASK_PORT=5000
```

## Environment Variables Reference

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key | `sk-proj-...` |
| `DIFY_API_KEY` | Yes | Your Dify API key | `dify-...` |
| `DIFY_BASE_URL` | Yes | Dify API base URL | `https://api.dify.ai/v1` |
| `RESEARCH_AGENT_ID` | Yes | Research agent ID from Dify | `agent-...` |
| `ANALYSIS_AGENT_ID` | Yes | Analysis agent ID from Dify | `agent-...` |
| `CREATIVE_AGENT_ID` | Yes | Creative agent ID from Dify | `agent-...` |
| `LOG_LEVEL` | No | Logging level | `INFO` (default) |
| `FLASK_PORT` | No | Web server port | `5000` (default) |

## Troubleshooting

### "OPENAI_API_KEY is required" error
- Make sure your `.env` file exists in the project root
- Verify the key is correctly formatted
- Check there are no extra spaces or quotes

### "DIFY_API_KEY is required" error
- Verify you've copied the correct key from Dify
- Check the key hasn't expired
- Ensure you have API access enabled in Dify

### Agent not working
- Verify the agent ID is correct
- Check the agent is properly configured in Dify
- Ensure the agent has the necessary permissions

## Security Reminders

✅ **DO:**
- Keep your `.env` file private
- Use different keys for development and production
- Rotate keys regularly

❌ **DON'T:**
- Commit `.env` to Git (it's already in `.gitignore`)
- Share your API keys
- Hardcode keys in your code

## Testing Your Setup

Run this command to verify your configuration:

```bash
python -c "from config import load_config; config = load_config(); print('✅ Configuration loaded successfully!')"
```

If you see the success message, your environment is properly configured!

## Need Help?

- Check [SECURITY.md](SECURITY.md) for security best practices
- Review [README.md](README.md) for general setup instructions
- See [QUICK_START.md](QUICK_START.md) for a quick start guide
