import { useMemo, useState } from "react";
import { Route, Routes } from "react-router-dom";
import { AppShell } from "./components/layout/AppShell";
import { TokenGate } from "./components/layout/TokenGate";
import { AuditPage } from "./pages/AuditPage";
import { AgentDetailsPage } from "./pages/AgentDetailsPage";
import { AgentsPage } from "./pages/AgentsPage";
import { CommandsPage } from "./pages/CommandsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { InvitesPage } from "./pages/InvitesPage";
import { QuickCommandsPage } from "./pages/QuickCommandsPage";
import { TaskDetailsPage } from "./pages/TaskDetailsPage";
import { TasksPage } from "./pages/TasksPage";
import { HostTokenContext, getStoredHostToken, storeHostToken } from "./hooks/useHostToken";

export default function App() {
  const [token, setToken] = useState<string>(() => getStoredHostToken());

  const contextValue = useMemo(
    () => ({
      token,
      setToken: (nextToken: string) => {
        storeHostToken(nextToken);
        setToken(nextToken);
      },
      clearToken: () => {
        storeHostToken("");
        setToken("");
      },
    }),
    [token],
  );

  return (
    <HostTokenContext.Provider value={contextValue}>
      {!token ? (
        <TokenGate />
      ) : (
        <AppShell>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/agents" element={<AgentsPage />} />
            <Route path="/agents/:agentId" element={<AgentDetailsPage />} />
            <Route path="/tasks" element={<TasksPage />} />
            <Route path="/tasks/:taskId" element={<TaskDetailsPage />} />
            <Route path="/commands" element={<CommandsPage />} />
            <Route path="/quick-commands" element={<QuickCommandsPage />} />
            <Route path="/invites" element={<InvitesPage />} />
            <Route path="/audit" element={<AuditPage />} />
          </Routes>
        </AppShell>
      )}
    </HostTokenContext.Provider>
  );
}
