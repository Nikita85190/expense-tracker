namespace ExpenseTracker.Api.Models;

public class CategoryTotal
{
    public string Category { get; set; } = string.Empty;
    public decimal Total { get; set; }
    public int Count { get; set; }
}

public class ExpenseSummary
{
    public decimal GrandTotal { get; set; }
    public int TotalCount { get; set; }
    public List<CategoryTotal> ByCategory { get; set; } = [];
}
