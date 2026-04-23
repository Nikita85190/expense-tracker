using ExpenseTracker.Api.Models;
using ExpenseTracker.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace ExpenseTracker.Api.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ExpensesController(IExpenseService service) : ControllerBase
{
    [HttpGet]
    public IActionResult GetAll(
        [FromQuery] ExpenseCategory? category,
        [FromQuery] DateOnly? startDate,
        [FromQuery] DateOnly? endDate)
    {
        return Ok(service.GetAll(category, startDate, endDate));
    }

    [HttpGet("{id:guid}")]
    public IActionResult GetById(Guid id)
    {
        var expense = service.GetById(id);
        return expense is null ? NotFound() : Ok(expense);
    }

    [HttpGet("summary")]
    public IActionResult GetSummary([FromQuery] int? year, [FromQuery] int? month)
    {
        return Ok(service.GetSummary(year, month));
    }

    [HttpPost]
    public IActionResult Create([FromBody] CreateExpenseRequest request)
    {
        if (!ModelState.IsValid)
            return BadRequest(ModelState);

        var expense = service.Create(request);
        return CreatedAtAction(nameof(GetById), new { id = expense.Id }, expense);
    }

    [HttpPut("{id:guid}")]
    public IActionResult Update(Guid id, [FromBody] UpdateExpenseRequest request)
    {
        if (!ModelState.IsValid)
            return BadRequest(ModelState);

        var expense = service.Update(id, request);
        return expense is null ? NotFound() : Ok(expense);
    }

    [HttpDelete("{id:guid}")]
    public IActionResult Delete(Guid id)
    {
        return service.Delete(id) ? NoContent() : NotFound();
    }
}
