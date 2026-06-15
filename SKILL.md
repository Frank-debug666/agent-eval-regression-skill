---
name: agent-eval-regression-skill
description: Run deterministic evaluations and regression comparisons for command-line agent skills and automation projects. Use to verify exit codes, output files, content, safety invariants, runtime, and behavior changes before publishing or merging an agent update.
---

# Agent Eval Regression Skill

Evaluate a command-line skill with repeatable JSON cases and deterministic assertions.

```bash
python scripts/evaluate_agent.py --cases examples/eval_cases.json --output_dir outputs
python scripts/compare_versions.py --baseline baseline.json --candidate outputs/evaluation_results.json
```

## Workflow

1. Review commands before running cases because evaluation executes them.
2. Run cases in isolated temporary working directories when possible.
3. Check exit codes, required and forbidden files, output text, and runtime.
4. Save JSON, Markdown, HTML, and JUnit-compatible results.
5. Compare candidate results with an approved baseline.

## Safety Rules

- Treat case commands as executable code and review them first.
- Set timeouts for every case.
- Never place secrets in test cases.
- Prefer fixtures and temporary directories over production data.
- Fail regression checks when success rate declines.

