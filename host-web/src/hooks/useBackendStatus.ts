import { useQuery } from "@tanstack/react-query";
import { listAgents } from "../api/agents";
import { ApiError } from "../api/client";
import { useHostToken } from "./useHostToken";

export type BackendStatus = "checking" | "connected" | "invalid-token" | "unreachable" | "error";

export function useBackendStatus() {
  const { token } = useHostToken();
  const query = useQuery({
    queryKey: ["backend-status", token],
    queryFn: () => listAgents(token),
    enabled: Boolean(token),
    refetchInterval: 10_000,
    retry: false,
  });

  let status: BackendStatus = "checking";
  if (query.isSuccess) {
    status = "connected";
  } else if (query.isError) {
    const error = query.error;
    if (error instanceof ApiError && (error.status === 401 || error.status === 403)) {
      status = "invalid-token";
    } else if (error instanceof ApiError && error.status === 0) {
      status = "unreachable";
    } else {
      status = "error";
    }
  }

  return {
    ...query,
    status,
  };
}
