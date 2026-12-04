# AI SQL Agent

Ask questions in plain English and get answers from a PostgreSQL sales database.

A language model generates SQL queries, a validation layer checks them before execution, and the results are returned as a table and chart. The agent can run from the command line or through a web interface.

## Two Implementations, One Agent

This repository contains two implementations of the same AI SQL Agent.

Both versions share the same core functionality:

- SQL generation using Groq.
- SQL validation before execution.
- Read-only PostgreSQL query execution.
- Database schema loading.
- Chart selection and visualization rules.
- Command-line and web interfaces.
- The same sample database and environment settings.

The only difference is **orchestration**: how the agent controls the execution flow, handles errors, and decides what happens next.

| Project | Orchestration | |
|---|---|---|
| [loop-sql-agent](loop-sql-agent/README.md) | Hand-written loop | Uses regular Python functions and `if` statements to control the workflow. |
| [langgraph-sql-agent](langgraph-sql-agent/README.md) | LangGraph state graph | Uses four nodes and conditional edges to manage execution and retries. |

Each folder is a complete, self-contained implementation with its own README, setup instructions, and entry points.

## Why Two Implementations?

The goal is to compare what changes when an AI agent moves from a traditional Python loop to LangGraph.

By keeping the core functionality consistent, the comparison focuses on orchestration:

- **The loop version** keeps the workflow straightforward and uses ordinary Python control flow.
- **The LangGraph version** represents the workflow as a state graph, making execution paths and retry logic explicit and easier to visualize.

For a workflow this small, the loop is simpler. The graph, however, provides a structure that is easier to extend as the workflow becomes more complex.

Both approaches have their advantages, and this repository demonstrates them side by side.

## Which Version Should You Explore?

- Start with [loop-sql-agent](loop-sql-agent/README.md) if you want to understand the basic agent workflow with minimal abstraction.
- Explore [langgraph-sql-agent](langgraph-sql-agent/README.md) if you want to understand state-based orchestration, conditional routing, and graph-based retries.

You can run both implementations against the same database and compare their behavior.

## Common Requirements

Both projects require:

- Python 3.11 or newer.
- PostgreSQL.
- A database named `company`.
- A Groq API key.

Each implementation has its own setup instructions. Follow the README inside the corresponding project folder.

## Testing Status

The `loop-sql-agent` implementation was built first and has been run and reviewed.

The `langgraph-sql-agent` implementation has been executed end to end from the command line against a PostgreSQL database using a valid Groq API key.

The following areas still need verification in the LangGraph version:

- Complete web interface workflow.
- Retry behavior after validation or database errors.
- Rejection of write queries by the SQL guard.

Neither implementation currently has an automated test suite.

For detailed testing information and implementation-specific limitations, refer to the README inside each project folder.