# OmniRoute Integration

This repository treats OmniRoute as an optional local gateway for standalone project tasks. It is not a Python dependency and it does not replace GitHub Copilot.

## How Copilot and OmniRoute work together

- GitHub Copilot Chat and inline completion continue using the GitHub Copilot service and your Copilot license through the VS Code extension.
- OmniRoute runs separately at `http://127.0.0.1:20128` and can serve project scripts or other OpenAI-compatible clients.
- The Copilot VS Code extension does not expose a supported project setting for replacing its managed backend with a custom OpenAI-compatible base URL. Do not set global proxy variables expecting that to reroute Copilot.
- The two tools can be used side by side: Copilot for interactive editor assistance, OmniRoute for explicitly invoked standalone tasks.

## Standalone project task

Start OmniRoute in `C:\Tools\OmniRoute`:

```powershell
npm start
```

In a second PowerShell session, enable the project client for an approved prompt:

```powershell
$env:BLUEPRINT_OMNIROUTE_ENABLED = "1"
$env:BLUEPRINT_OMNIROUTE_ALLOW_CONTENT = "1"
$env:BLUEPRINT_OMNIROUTE_MODEL = "auto/coding"
.\.venv\Scripts\python.exe scripts\omniroute_task.py "Summarize the current test status"
```

The client posts to `/v1/chat/completions` using the OpenAI-compatible format. It defaults to `auto` and loopback-only HTTP. An API key can be supplied through `BLUEPRINT_OMNIROUTE_API_KEY` if the local gateway requires one.

## Privacy guard

Both switches are off by default. Do not enable content forwarding for raw drawings, OCR text, crops, or extracted proprietary values. Use this integration only for approved prompts that do not contain confidential drawing content, unless an explicit egress approval changes that policy.

The client rejects non-local endpoints, HTTPS endpoints, and disabled requests. Configuration names are listed in `.env.example`; do not commit a populated `.env` or API keys.

## Failure behavior

- Disabled routing exits with a clear error.
- A gateway/network failure exits with a clear error.
- Invalid OpenAI-compatible responses are rejected.
- HTTP 401 from `/v1/models` means OmniRoute is running but requires its configured authentication; it is not a startup failure.
