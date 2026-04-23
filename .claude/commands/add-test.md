Create a unit test skeleton for the selected code or file specified by the user.

Steps:
1. Read the target file/function to understand its interface and behaviour
2. Identify edge cases: happy path, empty input, invalid input, boundary values
3. For C# files — create an xUnit test class using `Moq` for dependencies:
   ```csharp
   public class <ClassName>Tests
   {
       [Fact]
       public void MethodName_Scenario_ExpectedResult() { ... }

       [Theory]
       [InlineData(...)]
       public void MethodName_MultipleScenarios(...) { ... }
   }
   ```
4. For Python files — create a pytest module:
   ```python
   def test_function_name_scenario():
       # Arrange
       # Act
       # Assert
   ```
5. Place the test file next to the source in a `Tests/` or `tests/` directory
6. Fill method bodies with `// TODO: implement` or `pass` — do NOT write logic for the user
7. Show the generated file and ask if the location is correct before writing
