# How to Create Dynamic Agents

## 🎯 Quick Start Guide

### Method 1: Register Existing Dify Agent (Recommended)

This is the **easiest and most reliable** method.

#### Step 1: Create Agent in Dify
1. Go to your Dify dashboard
2. Click "Create Application" or "New Agent"
3. Configure your agent:
   - Set the name
   - Add instructions/prompts
   - Configure model settings
4. Save the agent

#### Step 2: Get the App ID
1. In Dify, open your agent
2. Look for the **App ID** (usually starts with `app-`)
3. Copy the App ID

#### Step 3: Register in Agent Builder
1. Open the web interface: `http://localhost:8501`
2. Go to **"Create Agent"** tab
3. Select **"📝 Register Existing Dify Agent (Recommended)"**
4. Fill in:
   - **Agent Name**: Give it a descriptive name
   - **Description**: What does this agent do?
   - **Keywords**: Comma-separated keywords (e.g., "translate, language, convert")
   - **Dify App ID**: Paste the App ID you copied
5. Click **"✨ Create Agent"**
6. Done! Your agent is now available

### Method 2: Auto-create Dify App (Experimental)

⚠️ **Note:** This may not work with all Dify configurations.

1. Open the web interface
2. Go to **"Create Agent"** tab
3. Select **"🤖 Auto-create Dify App (Experimental)"**
4. Fill in:
   - **Agent Name**
   - **Description**
   - **Keywords**
5. Click **"✨ Create Agent"**

If you get a 404 error, use Method 1 instead.

## 📋 Example: Creating a Translation Agent

### In Dify Dashboard:
1. Create new application
2. Name: "Translation Agent"
3. Instructions: "You are a professional translator. Translate text between languages accurately."
4. Model: GPT-4 or your preferred model
5. Save and copy the App ID: `app-xyz123abc`

### In Agent Builder:
1. Agent Name: `Translation Agent`
2. Description: `Translates text between different languages`
3. Keywords: `translate, translation, language, convert, interpret`
4. Dify App ID: `app-xyz123abc`
5. Click Create

### Test It:
Ask: "Translate 'Hello, how are you?' to Spanish"

The system will automatically select your Translation Agent!

## 🎨 Agent Ideas

### Language & Communication
- **Translation Agent**: Keywords: `translate, language, convert`
- **Grammar Checker**: Keywords: `grammar, spelling, proofread`
- **Email Writer**: Keywords: `email, letter, message, correspondence`

### Code & Development
- **Code Review Agent**: Keywords: `code, review, bug, refactor`
- **Documentation Writer**: Keywords: `document, readme, api, docs`
- **Debugging Assistant**: Keywords: `debug, error, fix, troubleshoot`

### Content Creation
- **Blog Writer**: Keywords: `blog, article, post, write`
- **Social Media**: Keywords: `tweet, post, social, caption`
- **Summarizer**: Keywords: `summarize, summary, tldr, brief`

### Business & Analysis
- **Data Analyst**: Keywords: `data, analyze, statistics, metrics`
- **Market Research**: Keywords: `market, research, trends, competitor`
- **Report Generator**: Keywords: `report, generate, document, analysis`

## 🔍 How Agent Selection Works

The system uses **keyword matching** to select agents:

1. User asks: "Translate this to French"
2. System finds keywords: "translate"
3. Matches with Translation Agent (keywords: translate, language, convert)
4. Routes query to Translation Agent
5. Returns response

**Tips for Keywords:**
- Use 5-10 relevant keywords
- Include synonyms (e.g., "translate" and "convert")
- Use lowercase
- Be specific but not too narrow

## 🛠️ Managing Agents

### View All Agents
Go to **"Manage Agents"** tab to see:
- All registered agents
- Agent status (Active/Inactive)
- Agent details and keywords
- Dify App IDs

### Activate/Deactivate
- Click **"🚫 Deactivate"** to temporarily disable an agent
- Click **"✅ Activate"** to re-enable it

### Reload Agents
Click **"🔄 Reload Agents"** in the sidebar after creating new agents to refresh the system.

## ❓ Troubleshooting

### "404 Not Found" Error
**Solution:** Use Method 1 (Register Existing Dify Agent) instead of auto-create.

### Agent Not Being Selected
**Possible causes:**
1. Keywords don't match your query
2. Agent is inactive
3. Need to reload agents

**Solutions:**
- Add more relevant keywords
- Check agent status in "Manage Agents"
- Click "🔄 Reload Agents"

### Can't Find Dify App ID
**Location in Dify:**
- Check the URL when viewing your agent
- Look in agent settings
- Usually starts with `app-`

## 📊 Best Practices

1. **Clear Names**: Use descriptive agent names
2. **Good Keywords**: 5-10 relevant, specific keywords
3. **Test First**: Create agent in Dify first, test it there
4. **One Purpose**: Each agent should have a clear, focused purpose
5. **Reload After Creation**: Always reload agents after creating new ones

## 🚀 Quick Commands

```bash
# Start web interface
streamlit run dynamic_app.py

# Start CLI agent creator
python3 agent_creator.py

# Run examples
python3 example_dynamic_agent.py
```

## 🎯 Summary

**Easiest Method:**
1. Create agent in Dify → Copy App ID
2. Register in Agent Builder → Paste App ID
3. Done! Agent ready to use

**The system maintains the Dify + LangGraph architecture:**
- ✅ Dify as Agent Builder
- ✅ LangGraph as Orchestrator
- ✅ Unlimited custom agents
- ✅ Minimal effort required
