# Learning Progress

## What We've Covered

### MCP (Model Context Protocol)
- MCP is a standard protocol for AI apps to call tools on external servers
- Wire format: JSON-RPC 2.0
- Two roles: client (any app that connects and calls tools) and server (hosts tools, responds to calls)
- Three transports: stdio (subprocess pipes), SSE (deprecated), Streamable HTTP (current standard for remote)

### Transports
- **stdio** -- client launches server as subprocess, they talk via stdin/stdout. Local only.
- **Streamable HTTP** -- server runs independently on a port, client connects via URL. Works across machines and networks.

### Gateway Pattern
- A gateway is a middleman -- all requests go through it before reaching the destination
- From the client's perspective: the gateway IS the MCP server
- From the backend servers' perspective: the gateway IS the MCP client
- Gateway connects to all backends on startup, discovers their tools, builds a routing table
- When a tool call comes in: gateway looks up which backend owns that tool, forwards the call, returns the result
- Client never knows the backends exist

### Tool Discovery
- Gateway asks each backend `list_tools()` on startup
- Builds a map: `tool_name -> backend session`
- Registers all discovered tools on itself so clients see them via `list_tools()`

### Why a Gateway
- Without it: every app manages its own connections to every MCP server
- With it: apps connect to one place, gateway handles everything behind it
- Centralizes: auth, token custody, logging, rate limiting, routing

### Gateways -- Three Distinct Types
- **AI Gateway** -- sits in front of LLM APIs (OpenAI, Anthropic, Gemini). Handles model routing, fallback, cost tracking. Examples: LiteLLM, Portkey, Envoy AI Gateway.
- **Agent Gateway** -- sits in front of AI agents. Manages multi-turn conversations, agent orchestration, audit trails. Example: agentgateway.dev
- **MCP Gateway** -- sits in front of MCP servers. Manages tool access, auth, routing. What we built.
- They are independent but compose well. You can use one, two, or all three.

### Proxies
- **Nginx** -- old school reverse proxy, config files, HTTP focused
- **Envoy** -- modern programmable proxy built for microservices. Engine behind many gateways including Istio and Envoy AI Gateway
- **Istio** -- service mesh that uses Envoy under the hood. Envoy is the engine, Istio is the management layer on top.

### Key Concepts
- **Async context manager** (`async with`) -- used for anything that holds resources (sessions, connections). Sets up and tears down cleanly.
- **Session** -- the live connection between client and server. Holds in-flight request tracking and negotiated capabilities. When it dies, all in-flight requests die with it.
- **Token custody** -- gateway holds backend credentials. Clients only ever present their own identity token. Backend tokens never leave the gateway.
- **Dynamic signature building** -- gateway builds forwarder functions with the exact signature of each backend tool so the MCP server can validate arguments correctly.
- **ExtMCP (MCP Guardrails)** -- agentgateway's extensibility model for MCP. You write an external gRPC server that agentgateway calls on every MCP method. It can Pass, Mutate, or Deny. This is where custom authorization logic lives.

### agentgateway
- Open source gateway that handles MCP, LLM, and agent (A2A) traffic in one data plane
- Built on top of Envoy principles but not WASM -- uses ExtProc/ExtMCP (external gRPC servers) for extensibility
- CEL expressions for simple inline policy rules
- ExtMCP for custom authorization logic per tool call

## Examples Built
- `01_mcp_basics/` -- minimal MCP server + client over stdio
- `02_multi_server/` -- one client connecting to two servers directly
- `03_gateway/` -- gateway proxying two backend servers
- `04_platform_gateway/` -- gateway with token validation and tool-level access control
- `05_http_transport/` -- MCP server and client over HTTP instead of stdio

---

## What to Read Next in agentgateway Docs

### Must Read
- [Architecture](https://agentgateway.dev/docs/standalone/latest/about/architecture.md) -- understand the full picture
- [MCP configuration modes](https://agentgateway.dev/docs/standalone/latest/mcp/configuration-modes.md) -- how to wire up MCP servers
- [MCP authorization](https://agentgateway.dev/docs/standalone/latest/mcp/mcp-authz.md) -- tool-level access control via CEL
- [MCP guardrails setup](https://agentgateway.dev/docs/standalone/latest/mcp/guardrails/setup.md) -- how to build and plug in an ExtMCP server
- [JWT authentication](https://agentgateway.dev/docs/standalone/latest/configuration/security/jwt-authn.md) -- how platform tokens get validated at the gateway

### Read When Relevant
- [Kubernetes deployment](https://agentgateway.dev/docs/kubernetes/latest/) -- when ready to deploy
- [Observability](https://agentgateway.dev/docs/standalone/latest/integrations/observability/opentelemetry.md) -- when you need metrics and traces
- [Rate limiting](https://agentgateway.dev/docs/standalone/latest/configuration/resiliency/rate-limits.md) -- when enforcing quotas per app

### Skip for Now
- LLM providers, LLM guardrails, agent/A2A -- not relevant yet

---

## Next Steps (Pick Up From Here)

### Step 1 -- Read agentgateway docs (45 mins)
Read the 5 must-read links above in order. Nothing will be foreign -- you have the concepts.

### Step 2 -- Run agentgateway locally
Install the binary and point it at the MCP servers in `02_multi_server/`.
See how its config (YAML) maps to everything we built in code.
Quickstart: https://agentgateway.dev/docs/standalone/latest/quickstart/mcp.md

### Step 3 -- Learn JWT
JWT (JSON Web Token) is how platform tokens work properly in production.
Covers: what a JWT is, how it's signed, how the gateway validates it without calling a database.
This replaces the naive dict lookup in `04_platform_gateway/gateway.py`.
Start here: https://jwt.io/introduction

### Step 4 -- Kubernetes basics for this use case
You need: Deployment, Service, ConfigMap, Secret.
Not all of Kubernetes -- just enough to deploy the gateway as a cluster service.
Start here: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/

### Step 5 -- Build a minimal ExtMCP server
Write a gRPC server that receives tool call checks and returns Pass or Deny.
Plug it into agentgateway config.
Start here: https://agentgateway.dev/docs/standalone/latest/mcp/guardrails/setup.md

### Step 6 -- Wire it all together
Deploy agentgateway in k8s, point it at real MCP servers, validate JWT tokens,
enforce tool-level access via ExtMCP. That's the platform.
