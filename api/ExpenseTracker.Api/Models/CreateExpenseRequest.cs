using System.ComponentModel.DataAnnotations;

namespace ExpenseTracker.Api.Models;

public class CreateExpenseRequest
{
    [Required, MinLength(1), MaxLength(200)]
    public string Title { get; set; } = string.Empty;

    [Required, Range(0.01, double.MaxValue, ErrorMessage = "Amount must be positive")]
    public decimal Amount { get; set; }

    [Required]
    public ExpenseCategory Category { get; set; }

    [Required]
    public DateOnly Date { get; set; }

    [MaxLength(1000)]
    public string? Description { get; set; }
}
