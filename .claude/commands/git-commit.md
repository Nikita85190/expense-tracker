Generate a conventional commit message for the current staged changes.

Steps:
1. Run `git diff --cached --stat` to see which files are staged
2. Run `git diff --cached` to read the actual diff
3. Analyse the changes and write a commit message following the Conventional Commits spec:
   - Format: `<type>(<optional scope>): <short description>`
   - Types: feat, fix, refactor, test, docs, chore, style
   - Body (optional): explain the *why*, not the *what*
   - Keep the subject line under 72 characters
4. Show the proposed commit message to the user and ask for confirmation before running `git commit -m "..."`

Do NOT commit automatically — always ask first.
