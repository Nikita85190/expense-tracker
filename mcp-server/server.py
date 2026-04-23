"""Expense Tracker MCP Server — connects Claude Code to the Expense Tracker REST API."""

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

API_BASE = "http://localhost:5050/api"
API_KEY = "dev-secret-key"

mcp = FastMCP("expense-tracker")

_client = httpx.Client(
    base_url=API_BASE,
    headers={"X-Api-Key": API_KEY},
    timeout=10.0,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _raise_for_status(response: httpx.Response) -> dict:
    if response.status_code == 404:
        raise ValueError("Expense not found")
    response.raise_for_status()
    return response.json()


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@mcp.tool()
def get_expense(id: str) -> dict:
    """Get a single expense by its UUID."""
    return _raise_for_status(_client.get(f"/expenses/{id}"))


@mcp.tool()
def get_all_expenses(
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list:
    """
    Get all expenses with optional filters.

    Args:
        category: One of Food, Transport, Housing, Entertainment, Health, Shopping, Other
        start_date: ISO date string YYYY-MM-DD (inclusive)
        end_date: ISO date string YYYY-MM-DD (inclusive)
    """
    params: dict = {}
    if category:
        params["category"] = category
    if start_date:
        params["startDate"] = start_date
    if end_date:
        params["endDate"] = end_date
    return _raise_for_status(_client.get("/expenses", params=params))


@mcp.tool()
def add_expense(
    title: str,
    amount: float,
    category: str,
    date: str,
    description: str | None = None,
) -> dict:
    """
    Add a new expense.

    Args:
        title: Short description of the expense (max 200 chars)
        amount: Positive decimal amount
        category: One of Food, Transport, Housing, Entertainment, Health, Shopping, Other
        date: ISO date string YYYY-MM-DD
        description: Optional longer note (max 1000 chars)
    """
    payload = {
        "title": title,
        "amount": amount,
        "category": category,
        "date": date,
    }
    if description:
        payload["description"] = description
    return _raise_for_status(_client.post("/expenses", json=payload))


@mcp.tool()
def update_expense(
    id: str,
    title: str | None = None,
    amount: float | None = None,
    category: str | None = None,
    date: str | None = None,
    description: str | None = None,
) -> dict:
    """
    Update an existing expense (partial update — only pass fields to change).

    Args:
        id: UUID of the expense
        title: New title
        amount: New amount
        category: New category
        date: New date YYYY-MM-DD
        description: New description
    """
    payload: dict = {}
    if title is not None:
        payload["title"] = title
    if amount is not None:
        payload["amount"] = amount
    if category is not None:
        payload["category"] = category
    if date is not None:
        payload["date"] = date
    if description is not None:
        payload["description"] = description
    return _raise_for_status(_client.put(f"/expenses/{id}", json=payload))


@mcp.tool()
def delete_expense(id: str) -> str:
    """Delete an expense by its UUID. Returns a confirmation message."""
    response = _client.delete(f"/expenses/{id}")
    if response.status_code == 404:
        raise ValueError("Expense not found")
    response.raise_for_status()
    return f"Expense {id} deleted successfully"


@mcp.tool()
def get_summary(year: int | None = None, month: int | None = None) -> dict:
    """
    Get spending summary grouped by category.

    Args:
        year: Filter by year (e.g. 2025)
        month: Filter by month number 1-12
    """
    params: dict = {}
    if year is not None:
        params["year"] = year
    if month is not None:
        params["month"] = month
    return _raise_for_status(_client.get("/expenses/summary", params=params))


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------

@mcp.resource("expenses://all")
def resource_all_expenses() -> str:
    """All expenses as JSON."""
    expenses = _client.get("/expenses").json()
    import json
    return json.dumps(expenses, indent=2, ensure_ascii=False)


@mcp.resource("expenses://by-category/{category}")
def resource_by_category(category: str) -> str:
    """Expenses filtered by a specific category."""
    import json
    expenses = _client.get("/expenses", params={"category": category}).json()
    return json.dumps(expenses, indent=2, ensure_ascii=False)


@mcp.resource("expenses://monthly/{year}/{month}")
def resource_monthly(year: str, month: str) -> str:
    """All expenses for a specific year and month."""
    import json
    expenses = _client.get("/expenses", params={"startDate": f"{year}-{int(month):02d}-01"}).json()
    # filter locally to the exact month
    filtered = [e for e in expenses if e.get("date", "").startswith(f"{year}-{int(month):02d}")]
    return json.dumps(filtered, indent=2, ensure_ascii=False)


@mcp.resource("expenses://summary")
def resource_summary() -> str:
    """Spending summary grouped by category (all time)."""
    import json
    summary = _client.get("/expenses/summary").json()
    return json.dumps(summary, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

@mcp.prompt()
def monthly_report(year: str, month: str) -> list[base.Message]:
    """Generate a monthly spending report for a given year and month."""
    import json
    try:
        expenses = _client.get(
            "/expenses",
            params={"startDate": f"{year}-{int(month):02d}-01",
                    "endDate":   f"{year}-{int(month):02d}-31"},
        ).json()
        summary = _client.get("/expenses/summary", params={"year": year, "month": month}).json()
        data_block = (
            f"Expenses:\n{json.dumps(expenses, indent=2)}\n\n"
            f"Summary:\n{json.dumps(summary, indent=2)}"
        )
    except Exception as e:
        data_block = f"(Could not fetch data: {e})"

    return [
        base.UserMessage(
            f"Please generate a detailed monthly spending report for {year}-{int(month):02d}.\n\n"
            f"Data:\n{data_block}\n\n"
            "Include: total spent, breakdown by category with percentages, "
            "top 3 largest individual expenses, and recommendations to reduce spending."
        )
    ]


@mcp.prompt()
def spending_analysis() -> list[base.Message]:
    """Analyze overall spending patterns and suggest improvements."""
    import json
    try:
        expenses = _client.get("/expenses").json()
        summary = _client.get("/expenses/summary").json()
        data_block = (
            f"All expenses:\n{json.dumps(expenses, indent=2)}\n\n"
            f"Summary:\n{json.dumps(summary, indent=2)}"
        )
    except Exception as e:
        data_block = f"(Could not fetch data: {e})"

    return [
        base.UserMessage(
            f"Analyze my spending patterns and provide actionable insights.\n\n"
            f"Data:\n{data_block}\n\n"
            "Include: spending trends, categories with highest spend, "
            "unusual or one-off expenses, and 3 concrete tips to improve financial health."
        )
    ]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run(transport="stdio")
