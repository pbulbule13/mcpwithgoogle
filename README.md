# MCP Server for Google Services

A production-grade Model Context Protocol (MCP) server that integrates Google services with Claude Desktop. Provides 80+ tools for Gmail, Calendar, Drive, Sheets, and Docs operations with intelligent LLM fallback capabilities.

## Features

- **Gmail Integration**: Search, read, send, reply, categorize emails with AI assistance
- **Google Calendar**: Create events, detect conflicts, find free slots, manage reminders
- **Google Drive**: Search documents, get summaries, manage files
- **Google Sheets**: Read, write, append data, create trackers
- **Google Docs**: Create and edit documents
- **LLM Fallback System**: Multi-provider fallback (Euri -> Deepseek -> Gemini -> Claude)
- **Production Features**: Circuit breakers, rate limiting, health monitoring

## Repository Structure

```
mcpwithgoogle/
├── mcppractical/          # Primary implementation (actively used)
│   ├── src/
│   │   ├── mcp_server.py  # Main MCP server with 80+ tools
│   │   ├── google_*.py    # Google service integrations
│   │   ├── memory_system.py
│   │   └── local_storage.py
│   ├── config.example.json
│   └── requirements.txt
├── src/                   # Enhanced implementation with LLM fallback
│   ├── mcp_server.py
│   ├── adapters/
│   ├── agents/
│   ├── models/
│   └── utils/
├── config/
│   └── config.yaml
├── .env.example
└── requirements.txt
```

## Prerequisites

- Python 3.8+
- Claude Desktop
- Google Cloud Project with APIs enabled:
  - Gmail API
  - Google Calendar API
  - Google Drive API
  - Google Sheets API

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/pbulbule13/mcpwithgoogle.git
cd mcpwithgoogle
```

### Step 2: Install Dependencies

```bash
# For mcppractical (recommended - currently in use)
cd mcppractical
pip install -r requirements.txt

# Or for enhanced version
cd ..
pip install -r requirements.txt
```

### Step 3: Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the following APIs:
   - Gmail API
   - Google Calendar API
   - Google Drive API
   - Google Sheets API
4. Go to **Credentials** > **Create Credentials** > **OAuth 2.0 Client ID**
5. Select **Desktop app** as application type
6. Download the credentials and save as `credentials.json` in the project folder

### Step 4: Configure Environment

For mcppractical:
```bash
cd mcppractical
cp config.example.json config.json
# Edit config.json with your Google OAuth credentials
```

For enhanced version:
```bash
cp .env.example .env
# Edit .env with your API keys
```

Required environment variables (.env):
```
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8080

# LLM Providers (at least one required for enhanced version)
EURI_API_KEY=your-euri-key
DEEPSEEK_API_KEY=your-deepseek-key
GEMINI_API_KEY=your-gemini-key
ANTHROPIC_API_KEY=your-claude-key
```

### Step 5: Authenticate with Google

```bash
# For mcppractical
cd mcppractical
python authenticate.py

# For enhanced version
python src/setup.py
```

This opens a browser window for Google OAuth. After authorization, tokens are saved locally.

### Step 6: Configure Claude Desktop

Locate your Claude Desktop configuration file:

| OS | Path |
|----|------|
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

Add the MCP server configuration:

**For mcppractical (recommended):**
```json
{
  "mcpServers": {
    "google-workspace": {
      "command": "python",
      "args": [
        "C:\\path\\to\\mcpwithgoogle\\mcppractical\\src\\mcp_server.py"
      ],
      "env": {},
      "cwd": "C:\\path\\to\\mcpwithgoogle\\mcppractical"
    }
  }
}
```

**For enhanced version:**
```json
{
  "mcpServers": {
    "google-services": {
      "command": "python",
      "args": [
        "C:\\path\\to\\mcpwithgoogle\\src\\mcp_server.py"
      ],
      "env": {}
    }
  }
}
```

Replace `C:\\path\\to\\` with your actual absolute path.

### Step 7: Restart Claude Desktop

1. Completely quit Claude Desktop (check system tray)
2. Restart Claude Desktop
3. The MCP tools will be automatically available

## Verify Installation

In Claude Desktop, type:
```
Show me available tools
```

You should see 30-80+ tools listed depending on which implementation you use.

## Available Tools

### Email Tools
- `search_emails` - Search Gmail with queries
- `get_email` - Get email content by ID
- `send_email` - Send new email
- `reply_to_email` - Reply to existing email
- `categorize_emails` - AI categorization of emails

### Calendar Tools
- `get_calendar_events` - List calendar events
- `create_calendar_event` - Create new event
- `update_calendar_event` - Modify existing event
- `delete_calendar_event` - Remove event
- `find_free_slots` - Find available time slots

### Drive Tools
- `search_drive` - Search files in Google Drive
- `get_document_content` - Read document content
- `list_drive_files` - List files in folder

### Sheets Tools
- `read_sheet` - Read spreadsheet data
- `write_sheet` - Write to spreadsheet
- `append_sheet` - Append rows to spreadsheet

### Memory/Storage Tools (mcppractical)
- `remember` - Store information
- `recall` - Retrieve stored information
- `forget` - Remove stored information

## Example Usage

In Claude Desktop:

```
"Show my unread emails from today"
"Schedule a meeting with john@example.com tomorrow at 2 PM"
"Find documents about 'project proposal' in my Drive"
"What meetings do I have this week?"
"Send an email to team@example.com about the project update"
```

## Troubleshooting

### MCP Server Not Appearing

1. Check the path in `claude_desktop_config.json` is absolute and correct
2. Ensure Python is in your system PATH
3. Check Claude Desktop logs for errors
4. Restart Claude Desktop completely

### Authentication Errors

1. Verify `credentials.json` exists in the correct folder
2. Delete `tokens.json` and re-authenticate
3. Check Google Cloud Console for API quota issues

### Import Errors

```bash
pip install --upgrade -r requirements.txt
```

## Configuration

### config.yaml (Enhanced Version)

```yaml
llm:
  providers:
    - name: euri
      priority: 1
      enabled: true
  circuit_breaker:
    failure_threshold: 5
    timeout: 60
  rate_limit:
    calls_per_minute: 100
```

### config.json (mcppractical)

```json
{
  "google": {
    "clientId": "YOUR_CLIENT_ID",
    "clientSecret": "YOUR_CLIENT_SECRET",
    "redirectUri": "http://localhost"
  }
}
```

## Security Notes

- Never commit `credentials.json`, `tokens.json`, or `config.json` to git
- Store API keys in environment variables or `.env` file
- The `.gitignore` file excludes sensitive files by default

## License

MIT License

## Acknowledgments

- Anthropic for Claude Desktop and MCP protocol
- Google for comprehensive API ecosystem
