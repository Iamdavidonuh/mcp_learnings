# Agent Instructions

## Communication Style
- Short and concise responses only
- Explain only when necessary
- No jargon without definition
- No em-dashes
- No emojis unless explicitly asked
- Validate online if uncertain; always provide sources

## Standards
Full standards live at ~/Sandbox/Standards.md. Summary:
- Brainstorm before building. Attack proposals, find failure modes.
- Use superpowers workflow (docs/superpowers/specs/ and docs/superpowers/plans/) for any multi-file or non-obvious change.
- Simplest solution wins. Complexity must earn its place.
- Every error path has a message. No secrets in git.
- Self-review as a hostile reviewer before declaring done.

## Session Goal
Teach MCP, agent gateways, and AI gateways from first principles.
Build a platform (gateway) that allows multiple applications to connect to MCP servers.
Platform should have custody over the connections (not the clients).

## Repo Purpose
Experiments and examples to learn and demonstrate concepts.
Each concept gets its own example directory.

## User's Starting Knowledge
- Basic Kubernetes
- MCP: client = app implementing MCP client, server = hosts tools agents can call
