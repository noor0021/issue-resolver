# Issue Resolver

An automated framework for benchmark problem evaluation, bug localization, agent-based patch generation, and execution evaluation.

## Features
- **Dataset Management**: Problem definitions, hidden tests, and schema validators.
- **Agent Architecture**: Fault localization, prompt generation, LLM sandbox execution, and retry loop.
- **Evaluation Harness**: Run benchmark suites and generate summary metrics.
- **API & Web Dashboard**: FastAPI endpoints, job runners, SSE event streaming, and web UI.
- **MCP Integration**: Model Context Protocol server tools.

## Results log

### Baseline (single call, no retries)
- 6/6 solved on the easy tier (p001–p006)
- ~800 tokens per problem

### Agent loop (max 3 attempts, failure feedback)
- 6/6 solved, 1 attempt each
- 2,860 tokens total across 6 problems
- Retry logic verified via mocked failures (tests/test_loop.py), not by the dataset

### Known limitation
The current dataset is too easy to distinguish baseline from loop. Both
score 6/6. Hand-planted single-operator bugs in short files are solved
in one shot by openai/gpt-oss-120b regardless of issue-text vagueness
or the number of functions in the file. A meaningful comparison requires
the hard tier planned for Step 17: multi-bug problems and 300+ line files.

The agent is also shown failure output from the hidden tests, which is
slightly generous. A stricter design would feed back visible-test
failures only and grade on hidden.
