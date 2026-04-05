# Agent

## Modes

The agent supports:

- desktop GUI mode
- headless runtime mode
- Windows `exe` builds

## Capabilities

- register by invite code
- store permanent token
- send heartbeat
- poll for tasks
- execute safe and dangerous task types
- replay pending results after restart
- open Host UI from the desktop app
- optional Windows autostart

## Config

Developer mode uses:

- `agent/agent_config.json`

Use the template:

- `agent/agent_config.example.json`

Fields:

- `server_url`
- `host_ui_url`
- `agent_token`
- `invite_code`
- `agent_name`
- `poll_interval`
- `auto_start`

## Local Python Run

GUI:

```bash
python -m agent.main
```

Headless:

```bash
python -m agent.main --headless
```

## Built Executables

Built files are produced in:

- `agent/dist/JOPA-Agent.exe`
- `agent/dist/JOPA-Agent-Headless.exe`

## Build

```bash
cd agent
python -m pip install -r requirements-build.txt
powershell -ExecutionPolicy Bypass -File .\\build_agent.ps1
```

## Runtime Files

For packaged `exe` builds, runtime files are stored in:

```text
%APPDATA%\JOPA\
```

That includes:

- `agent_config.json`
- `agent_runtime.log`
- pending result spool files

## Autostart

When enabled from the GUI, the agent registers itself in:

```text
HKCU\Software\Microsoft\Windows\CurrentVersion\Run
```

## Important MVP Limits

- no Windows service integration yet
- no installer yet
- no auto-update yet
- no multi-profile configuration
