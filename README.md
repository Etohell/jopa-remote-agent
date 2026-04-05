# JOPA

JOPA is an MVP remote infrastructure management system built for hackathon demo use.

It contains three working parts:

- `backend/` - FastAPI + PostgreSQL control plane
- `host-web/` - React host dashboard for operators
- `agent/` - desktop/headless Python agent for managed machines

## What It Does

The system allows a central host to:

- generate one-time invite codes
- register remote agents
- track online/offline status
- create safe and dangerous tasks
- dispatch tasks through HTTP polling
- collect execution results
- review audit events

## Product Highlights

- Safe vs dangerous task separation
- Backend-side admin password validation for dangerous actions
- Agent token authentication
- Invite-based agent bootstrap
- Task result persistence and replay on the agent
- Host web UI for demo-friendly control
- Desktop agent GUI with autostart support

## Repository Structure

```text
backend/   FastAPI API, database models, migrations
host-web/  React + Vite host control UI
agent/     Python agent core, desktop GUI, Windows builds
```

## Quick Start

### 1. Backend

Read [backend/README.md](backend/README.md).

### 2. Host UI

Read [host-web/README.md](host-web/README.md).

### 3. Agent

Read [agent/README.md](agent/README.md).

## Hackathon Demo

Use [DEMO_GUIDE.md](DEMO_GUIDE.md) for the live presentation flow.

## Security Notes

This is an MVP, not a production-hardened platform.

Important operational rules:

- do not commit `backend/.env` or `backend/.env1`
- do not commit live `agent/agent_config.json`
- rotate `HOST_API_TOKEN`, `ADMIN_PASSWORD_HASH`, and encryption keys before any public deployment
- use HTTPS outside local development

## Current MVP Scope

Included:

- backend API
- host web dashboard
- desktop agent GUI
- headless agent runtime
- end-to-end task execution

Not included:

- user auth / RBAC
- installer packaging pipeline
- service/daemon integration
- self-update
- advanced fleet orchestration
