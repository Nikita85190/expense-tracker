# Expense Tracker — Claude Code Guide

## Project Structure

```
expense-tracker/
├── api/ExpenseTracker.Api/       # C# ASP.NET 10 REST API (in-memory)
│   ├── Controllers/              # ExpensesController — CRUD + summary
│   ├── Models/                   # Expense, CreateExpenseRequest, UpdateExpenseRequest, ExpenseSummary
│   ├── Services/                 # IExpenseService / ExpenseService (ConcurrentDictionary)
│   ├── Middleware/               # ApiKeyMiddleware (X-Api-Key header)
│   └── Program.cs
├── mcp-server/                   # Python MCP server (FastMCP / stdio)
│   ├── server.py                 # Tools, resources, prompts
│   ├── requirements.txt
│   └── .venv/                    # Python 3.12 virtual environment
├── scripts/
│   ├── check_secrets.py          # Pre-edit hook — blocks hardcoded credentials
│   └── post_edit.py              # Post-edit hook — ruff lint + dotnet build
├── .claude/
│   ├── settings.json             # Hook configuration
│   ├── commands/
│   │   ├── git-commit.md         # /git-commit skill
│   │   └── add-test.md           # /add-test skill
│   └── agents/
│       ├── code-reviewer.md      # code-reviewer sub-agent
│       └── test-writer.md        # test-writer sub-agent
├── CLAUDE.md                     # This file
└── README.md
```

## Running the System

### 1. Start the API

```powershell
cd api/ExpenseTracker.Api
dotnet run
# Listens on http://localhost:5050
```

### 2. Verify the API (API key: dev-secret-key)

```powershell
curl -H "X-Api-Key: dev-secret-key" http://localhost:5050/api/expenses
```

### 3. Run the MCP Server manually (for testing)

```powershell
cd mcp-server
.\.venv\Scripts\python server.py
```

### 4. Register MCP Server in Claude Code

```powershell
claude mcp add expense-tracker `
  --transport stdio `
  -- C:\Work\anthropic\mcp-server\.venv\Scripts\python.exe `
     C:\Work\anthropic\mcp-server\server.py
```

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/expenses` | List all (filters: category, startDate, endDate) |
| GET | `/api/expenses/{id}` | Get by ID |
| GET | `/api/expenses/summary` | Spending summary by category |
| POST | `/api/expenses` | Create expense |
| PUT | `/api/expenses/{id}` | Update expense |
| DELETE | `/api/expenses/{id}` | Delete expense |

All requests require header: `X-Api-Key: dev-secret-key`

## MCP Tools

| Tool | Description |
|------|-------------|
| `get_expense(id)` | Fetch single expense |
| `get_all_expenses(category?, start_date?, end_date?)` | List with filters |
| `add_expense(title, amount, category, date, description?)` | Create |
| `update_expense(id, ...)` | Partial update |
| `delete_expense(id)` | Delete |
| `get_summary(year?, month?)` | Spending summary |

## MCP Resources

| URI | Description |
|-----|-------------|
| `expenses://all` | All expenses as JSON |
| `expenses://by-category/{category}` | Filtered by category |
| `expenses://monthly/{year}/{month}` | Specific month |
| `expenses://summary` | Category totals |

## MCP Prompts

| Prompt | Args | Description |
|--------|------|-------------|
| `monthly_report` | year, month | Detailed monthly report |
| `spending_analysis` | — | Overall spending insights |

## Skills (slash commands)

| Command | Description |
|---------|-------------|
| `/git-commit` | Generate a conventional commit message from staged diff |
| `/add-test` | Create a test skeleton for the selected file |

## Sub-agents

| Agent | Trigger | Description |
|-------|---------|-------------|
| `code-reviewer` | Ask Claude to review code | Checks correctness, security, design |
| `test-writer` | Ask Claude to write tests | Writes complete xUnit or pytest tests |

## Hooks

| Hook | Trigger | Action |
|------|---------|--------|
| Pre-edit | Before Write/Edit | `check_secrets.py` — blocks hardcoded credentials |
| Post-edit | After Write/Edit | `post_edit.py` — ruff lint (Python), dotnet build (C#) |

## Expense Categories

`Food` · `Transport` · `Housing` · `Entertainment` · `Health` · `Shopping` · `Other`

## Development Notes

- API key for development: `dev-secret-key` (set in `appsettings.json`)
- Storage is in-memory — data resets on API restart
- MCP server uses `stdio` transport — Claude Code spawns it as a subprocess
- Python venv is at `mcp-server/.venv/` — always activate before running scripts manually
