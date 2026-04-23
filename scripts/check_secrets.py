#!/usr/bin/env python3
"""Pre-edit hook: scan files passed as arguments for hardcoded secrets."""

import re
import sys
import json

# Patterns that indicate hardcoded secrets
PATTERNS = [
    (r'(?i)(api[_-]?key|apikey)\s*[=:]\s*["\'](?!dev-secret-key)[A-Za-z0-9_\-]{8,}', "Hardcoded API key"),
    (r'(?i)(password|passwd|pwd)\s*[=:]\s*["\'][^"\']{4,}', "Hardcoded password"),
    (r'(?i)(secret|token)\s*[=:]\s*["\'][^"\']{8,}', "Hardcoded secret/token"),
    (r'(?i)bearer\s+[A-Za-z0-9\-_\.]{20,}', "Hardcoded Bearer token"),
    (r'AKIA[0-9A-Z]{16}', "AWS Access Key"),
    (r'sk-[A-Za-z0-9]{32,}', "OpenAI/Anthropic API key"),
]

def check_file(path: str) -> list[str]:
    violations = []
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for i, line in enumerate(f, 1):
                for pattern, label in PATTERNS:
                    if re.search(pattern, line):
                        violations.append(f"{path}:{i} — {label}")
    except (OSError, PermissionError):
        pass
    return violations

def main():
    files = sys.argv[1:]
    if not files:
        # Claude Code may pass JSON on stdin
        try:
            data = json.loads(sys.stdin.read())
            files = data.get("file_paths", [])
        except Exception:
            sys.exit(0)

    all_violations = []
    for f in files:
        all_violations.extend(check_file(f))

    if all_violations:
        print("BLOCKED: Hardcoded secrets detected:", file=sys.stderr)
        for v in all_violations:
            print(f"  {v}", file=sys.stderr)
        sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    main()
