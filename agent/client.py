from __future__ import annotations

from typing import Any

import httpx


class BackendClient:
    def __init__(self, server_url: str, agent_token: str | None = None, timeout: float = 30.0) -> None:
        self._agent_token = agent_token
        self._client = httpx.AsyncClient(
            base_url=server_url.rstrip("/"),
            timeout=httpx.Timeout(timeout),
            headers={"Accept": "application/json"},
        )

    async def __aenter__(self) -> "BackendClient":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.close()

    async def close(self) -> None:
        await self._client.aclose()

    def set_agent_token(self, token: str) -> None:
        self._agent_token = token

    def _auth_headers(self) -> dict[str, str]:
        if not self._agent_token:
            raise RuntimeError("Agent token is not set")
        return {"Authorization": f"Bearer {self._agent_token}"}

    async def register_agent(
        self,
        invite_code: str,
        *,
        name: str,
        hostname: str,
        os_type: str,
        ip_address: str,
    ) -> str:
        response = await self._client.post(
            "/api/agent/register",
            json={
                "invite_code": invite_code,
                "name": name,
                "hostname": hostname,
                "os_type": os_type,
                "ip_address": ip_address,
            },
        )
        response.raise_for_status()
        data = response.json()
        return str(data["agent_token"])

    async def heartbeat(self) -> dict[str, Any]:
        response = await self._client.post("/api/agent/heartbeat", headers=self._auth_headers())
        response.raise_for_status()
        return response.json()

    async def get_next_task(self) -> dict[str, Any] | None:
        response = await self._client.get("/api/agent/tasks/next", headers=self._auth_headers())
        if response.status_code == httpx.codes.NO_CONTENT:
            return None
        response.raise_for_status()
        return response.json()

    async def submit_task_result(
        self,
        task_id: str,
        *,
        stdout: str,
        stderr: str,
        exit_code: int,
        success: bool,
    ) -> dict[str, Any]:
        response = await self._client.post(
            f"/api/agent/tasks/{task_id}/result",
            headers=self._auth_headers(),
            json={
                "stdout": stdout,
                "stderr": stderr,
                "exit_code": exit_code,
                "success": success,
            },
        )
        response.raise_for_status()
        return response.json()
