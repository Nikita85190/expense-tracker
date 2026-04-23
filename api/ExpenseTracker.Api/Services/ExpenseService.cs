using System.Collections.Concurrent;
using ExpenseTracker.Api.Models;

namespace ExpenseTracker.Api.Services;

public class ExpenseService : IExpenseService
{
    private readonly ConcurrentDictionary<Guid, Expense> _store = new();

    public IReadOnlyList<Expense> GetAll(ExpenseCategory? category = null, DateOnly? startDate = null, DateOnly? endDate = null)
    {
        var query = _store.Values.AsEnumerable();

        if (category.HasValue)
            query = query.Where(e => e.Category == category.Value);

        if (startDate.HasValue)
            query = query.Where(e => e.Date >= startDate.Value);

        if (endDate.HasValue)
            query = query.Where(e => e.Date <= endDate.Value);

        return query.OrderByDescending(e => e.Date).ToList();
    }

    public Expense? GetById(Guid id) =>
        _store.TryGetValue(id, out var expense) ? expense : null;

    public Expense Create(CreateExpenseRequest request)
    {
        var expense = new Expense
        {
            Title = request.Title,
            Amount = request.Amount,
            Category = request.Category,
            Date = request.Date,
            Description = request.Description
        };
        _store[expense.Id] = expense;
        return expense;
    }

    public Expense? Update(Guid id, UpdateExpenseRequest request)
    {
        if (!_store.TryGetValue(id, out var expense))
            return null;

        if (request.Title is not null) expense.Title = request.Title;
        if (request.Amount.HasValue) expense.Amount = request.Amount.Value;
        if (request.Category.HasValue) expense.Category = request.Category.Value;
        if (request.Date.HasValue) expense.Date = request.Date.Value;
        if (request.Description is not null) expense.Description = request.Description;
        expense.UpdatedAt = DateTime.UtcNow;

        return expense;
    }

    public bool Delete(Guid id) => _store.TryRemove(id, out _);

    public ExpenseSummary GetSummary(int? year = null, int? month = null)
    {
        var query = _store.Values.AsEnumerable();

        if (year.HasValue)
            query = query.Where(e => e.Date.Year == year.Value);

        if (month.HasValue)
            query = query.Where(e => e.Date.Month == month.Value);

        var expenses = query.ToList();

        return new ExpenseSummary
        {
            GrandTotal = expenses.Sum(e => e.Amount),
            TotalCount = expenses.Count,
            ByCategory = expenses
                .GroupBy(e => e.Category)
                .Select(g => new CategoryTotal
                {
                    Category = g.Key.ToString(),
                    Total = g.Sum(e => e.Amount),
                    Count = g.Count()
                })
                .OrderByDescending(c => c.Total)
                .ToList()
        };
    }
}
