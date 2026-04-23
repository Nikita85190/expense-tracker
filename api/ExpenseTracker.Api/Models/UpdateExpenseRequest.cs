using System.ComponentModel.DataAnnotations;

namespace ExpenseTracker.Api.Models;

public class UpdateExpenseRequest
{
    [MinLength(1), MaxLength(200)]
    public string? Title { get; set; }

    [Range(0.01, double.MaxValue, ErrorMessage = "Amount must be positive")]
    public decimal? Amount { get; set; }

    public ExpenseCategory? Category { get; set; }

    public DateOnly? Date { get; set; }

    [MaxLength(1000)]
    public string? Description { get; set; }
}
