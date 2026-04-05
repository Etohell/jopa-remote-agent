# Host Web UI

## Stack

- React
- TypeScript
- Vite
- Tailwind CSS
- React Query

## What It Covers

- dashboard
- agents list and agent details
- tasks list and task details
- commands launch center
- quick commands
- invites
- audit

## Configuration

Optional environment file:

```text
VITE_API_BASE_URL=http://localhost:8000
```

If omitted, the UI defaults to `http://localhost:8000`.

## Local Run

```bash
cd host-web
npm install
npm run dev
```

## Production Build

```bash
npm run build
```

## Authentication

The UI asks for `HOST_API_TOKEN` on first load and stores it in browser local storage for MVP use.

## Demo Notes

- Safe and dangerous actions are separated visually.
- The UI polls core pages so agent/task updates appear during demos.
- Invalid token and backend-unreachable states are shown clearly in the top bar.
