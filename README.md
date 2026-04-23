# Expense Tracker

A full-stack expense tracking system with a C# REST API, Python MCP server, and Claude Code integration.

## Prerequisites

| Tool | Version |
|------|---------|
| .NET SDK | 10.0+ |
| Python | 3.12+ |
| Claude Code CLI | latest |

## Installation

### 1. Clone / open the project

```powershell
cd C:\Work\anthropic
```

### 2. Set up the Python virtual environment

```powershell
cd mcp-server
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

### 3. Build the API

```powershell
cd ..\api\ExpenseTracker.Api
dotnet build
```

## Running the System

### Start the API

```powershell
cd api\ExpenseTracker.Api
dotnet run
# API available at http://localhost:5050
```

### Register the MCP Server with Claude Code

Run this once from the project root:

```powershell
claude mcp add expense-tracker `
  --transport stdio `
  -- C:\Work\anthropic\mcp-server\.venv\Scripts\python.exe `
     C:\Work\anthropic\mcp-server\server.py
```

Verify registration:

```powershell
claude mcp list
```

### Inspect MCP tools with MCP Inspector

```powershell
cd mcp-server
npx @modelcontextprotocol/inspector .\.venv\Scripts\python.exe server.py
```

## Usage Examples

### Via Claude Code (natural language)

Once the MCP server is registered, Claude can:

```
Add expense: lunch at cafe, $12.50, Food category, today
Show me all expenses this month
Summarize my spending by category
Delete expense <id>
```

### Direct API calls

```powershell
$headers = @{ "X-Api-Key" = "dev-secret-key"; "Content-Type" = "application/json" }

# Create expense
$body = '{"title":"Coffee","amount":4.50,"category":"Food","date":"2025-04-23"}'
Invoke-RestMethod -Method Post -Uri http://localhost:5050/api/expenses -Headers $headers -Body $body

# List all expenses
Invoke-RestMethod -Uri http://localhost:5050/api/expenses -Headers $headers

# Get summary
Invoke-RestMethod -Uri "http://localhost:5050/api/expenses/summary" -Headers $headers
```

## Project Layout

```
├── api/ExpenseTracker.Api/   C# ASP.NET REST API
├── mcp-server/               Python MCP server
├── scripts/                  Hook scripts
├── .claude/
│   ├── settings.json         Hook configuration
│   ├── commands/             Skills (/git-commit, /add-test)
│   └── agents/               Sub-agents (code-reviewer, test-writer)
├── CLAUDE.md                 Developer reference for Claude Code
└── README.md                 This file
```

## Claude Code Productivity Features

| Feature | How to use |
|---------|-----------|
| `/git-commit` | Auto-generate conventional commit message |
| `/add-test` | Generate test skeleton for a file |
| `code-reviewer` agent | Ask: "review this code" |
| `test-writer` agent | Ask: "write tests for ExpenseService" |
| Pre-edit hook | Automatically blocks hardcoded secrets |
| Post-edit hook | Automatically runs ruff lint + dotnet build |

## API Authentication

All API requests require the header:

```
X-Api-Key: dev-secret-key
```

To change the key, update `ApiKey` in `api/ExpenseTracker.Api/appsettings.json`.

## MCP Prompts

Use these prompts inside Claude Code after registering the server:

- **Monthly report** — `monthly_report(year="2025", month="4")`
- **Spending analysis** — `spending_analysis()`
