import { createContext, useContext } from "react";
import { STORAGE_KEYS } from "../lib/constants";
import { readStorage, removeStorage, writeStorage } from "../lib/storage";

interface HostTokenContextValue {
  token: string;
  setToken: (token: string) => void;
  clearToken: () => void;
}

export const HostTokenContext = createContext<HostTokenContextValue>({
  token: "",
  setToken: () => undefined,
  clearToken: () => undefined,
});

export function getStoredHostToken() {
  return readStorage(STORAGE_KEYS.hostToken) || "";
}

export function storeHostToken(token: string) {
  if (token) {
    writeStorage(STORAGE_KEYS.hostToken, token);
  } else {
    removeStorage(STORAGE_KEYS.hostToken);
  }
}

export function useHostToken() {
  return useContext(HostTokenContext);
}
