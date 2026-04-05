# JOPA Demo Guide

## 2-3 Minute Demo Flow

1. Open Host UI and show the dashboard.
2. Explain that JOPA manages remote agents through a central backend.
3. Open `Invites` and create a one-time invite code.
4. Open the desktop agent and show:
   - backend URL
   - host UI URL
   - invite code bootstrap
   - autostart option
5. Register the agent and start it.
6. Return to Host UI and show the agent appear in the list.
7. Launch a safe task such as `system_info`.
8. Open `Tasks`, then task details, and show the live result.
9. Open `Audit` and show the security/system events.

## Demo Talking Points

- Agents register with one-time invite codes.
- Agents receive a permanent token after registration.
- All communication is polling-based HTTP.
- Dangerous actions are validated by the backend, not trusted from the UI.
- Results survive temporary agent/network problems through local replay.

## 10-Minute Pre-Demo Checklist

1. Backend is running and database is available.
2. Host UI loads successfully.
3. Correct `HOST_API_TOKEN` is stored in the browser.
4. Desktop agent launches successfully.
5. Agent can reach the backend URL.
6. One invite can be created successfully.
7. At least one safe task has been smoke-tested.
8. Task results open correctly in the UI.
9. Browser tabs are arranged in demo order.
10. Backup invite and backup agent config are ready.

## Fallback Plan

### If backend is temporarily unavailable

- Show the disconnected state in Host UI and Agent GUI.
- Explain that the MVP detects backend loss cleanly.
- Resume the task flow after backend recovery.

### If agent registration fails

- Use a pre-registered agent with saved token.
- Start it and continue the task execution demo.

### If task execution is delayed

- Show live `pending` / `running` status updates.
- Then open a previously completed task to show real results.
