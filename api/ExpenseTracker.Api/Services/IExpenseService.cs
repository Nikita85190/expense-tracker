using ExpenseTracker.Api.Models;

namespace ExpenseTracker.Api.Services;

public interface IExpenseService
{
    IReadOnlyList<Expense> GetAll(ExpenseCategory? category = null, DateOnly? startDate = null, DateOnly? endDate = null);
    Expense? GetById(Guid id);
    Expense Create(CreateExpenseRequest request);
    Expense? Update(Guid id, UpdateExpenseRequest request);
    bool Delete(Guid id);
    ExpenseSummary GetSummary(int? year = null, int? month = null);
}
