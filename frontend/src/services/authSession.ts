import { User } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

export const ACCESS_TOKEN_KEY = 'auth_token';
export const REFRESH_TOKEN_KEY = 'refresh_token';
export const USER_SNAPSHOT_KEY = 'vericite_user';
export const REMEMBER_ME_KEY = 'vericite_remember_me';

export const AUTH_USER_UPDATED_EVENT = 'vericite:user-updated';
export const AUTH_EXPIRED_EVENT = 'vericite:auth-expired';

export type RefreshResult =
  | { status: 'refreshed'; user: User; accessToken: string }
  | { status: 'unauthorized' }
  | { status: 'network_error'; error: unknown };

type AuthPayload = User & {
  access_token?: string | null;
  refresh_token?: string | null;
  token_type?: string | null;
};

function safeGet(storage: Storage, key: string): string | null {
  try {
    return storage.getItem(key);
  } catch {
    return null;
  }
}

function safeSet(storage: Storage, key: string, value: string): void {
  try {
    storage.setItem(key, value);
  } catch {
    /* ignore quota / privacy mode errors */
  }
}

function safeRemove(storage: Storage, key: string): void {
  try {
    storage.removeItem(key);
  } catch {
    /* ignore */
  }
}

function activeStorage(): Storage {
  if (
    safeGet(sessionStorage, ACCESS_TOKEN_KEY) ||
    safeGet(sessionStorage, REFRESH_TOKEN_KEY)
  ) {
    return sessionStorage;
  }
  return localStorage;
}

export function extractUserProfile(raw: AuthPayload): User {
  return {
    id: raw.id,
    name: raw.name,
    email: raw.email,
    avatar: raw.avatar,
    role: raw.role,
    department: raw.department,
  };
}

export function getAccessToken(): string | null {
  return safeGet(localStorage, ACCESS_TOKEN_KEY) || safeGet(sessionStorage, ACCESS_TOKEN_KEY);
}

/**
 * Lightweight client-side JWT `exp` check (no signature verification; server remains authoritative).
 * Used to decide whether to render cached session immediately or proactively refresh before mounting views.
 */
export function isAccessTokenLikelyValid(token: string | null, skewSeconds = 60): boolean {
  if (!token) return false;
  const parts = token.split('.');
  if (parts.length !== 3) return false;
  try {
    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
    const padded = base64 + '='.repeat((4 - (base64.length % 4)) % 4);
    const payload = JSON.parse(atob(padded));
    if (typeof payload?.exp !== 'number') return true;
    const nowSec = Math.floor(Date.now() / 1000);
    return payload.exp > nowSec + skewSeconds;
  } catch {
    return false;
  }
}

export function getRefreshToken(): string | null {
  return safeGet(localStorage, REFRESH_TOKEN_KEY) || safeGet(sessionStorage, REFRESH_TOKEN_KEY);
}

export function hasStoredSession(): boolean {
  return Boolean(getAccessToken() || getRefreshToken());
}

export function isRememberedPreference(): boolean {
  return safeGet(localStorage, REMEMBER_ME_KEY) !== 'false';
}

export function getCachedUser(): User | null {
  if (!hasStoredSession()) return null;
  const raw =
    safeGet(localStorage, USER_SNAPSHOT_KEY) || safeGet(sessionStorage, USER_SNAPSHOT_KEY);
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed.id === 'string' && typeof parsed.email === 'string') {
      return extractUserProfile(parsed);
    }
  } catch {
    /* corrupted snapshot */
  }
  return null;
}

export function saveSession(params: {
  accessToken?: string | null;
  refreshToken?: string | null;
  user?: AuthPayload | null;
  remember?: boolean;
}): void {
  let target: Storage;
  let other: Storage;

  if (typeof params.remember === 'boolean') {
    target = params.remember ? localStorage : sessionStorage;
    other = params.remember ? sessionStorage : localStorage;
    safeSet(localStorage, REMEMBER_ME_KEY, params.remember ? 'true' : 'false');
    // Prevent stale tokens in the opposite storage from shadowing the new session
    safeRemove(other, ACCESS_TOKEN_KEY);
    safeRemove(other, REFRESH_TOKEN_KEY);
    safeRemove(other, USER_SNAPSHOT_KEY);
  } else {
    target = activeStorage();
  }

  if (params.accessToken) {
    safeSet(target, ACCESS_TOKEN_KEY, params.accessToken);
  }
  if (params.refreshToken) {
    safeSet(target, REFRESH_TOKEN_KEY, params.refreshToken);
  }
  if (params.user) {
    const cleanUser = extractUserProfile(params.user);
    safeSet(target, USER_SNAPSHOT_KEY, JSON.stringify(cleanUser));
    window.dispatchEvent(new CustomEvent<User>(AUTH_USER_UPDATED_EVENT, { detail: cleanUser }));
  }
}

export function clearSession(emitEvent = true): void {
  for (const storage of [localStorage, sessionStorage]) {
    safeRemove(storage, ACCESS_TOKEN_KEY);
    safeRemove(storage, REFRESH_TOKEN_KEY);
    safeRemove(storage, USER_SNAPSHOT_KEY);
  }
  if (emitEvent) {
    window.dispatchEvent(new CustomEvent(AUTH_EXPIRED_EVENT));
  }
}

let inFlightRefresh: Promise<RefreshResult> | null = null;

/**
 * Single-flight refresh token exchange.
 * Concurrent 401 responses share one POST /auth/refresh request so single-use
 * refresh token rotation never races with itself.
 */
export function refreshAccessToken(): Promise<RefreshResult> {
  if (inFlightRefresh) {
    return inFlightRefresh;
  }

  inFlightRefresh = (async (): Promise<RefreshResult> => {
    const refreshToken = getRefreshToken();
    if (!refreshToken) {
      clearSession(true);
      return { status: 'unauthorized' };
    }

    try {
      const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: refreshToken }),
      });

      if (response.status === 401 || response.status === 403) {
        clearSession(true);
        return { status: 'unauthorized' };
      }

      if (!response.ok) {
        return {
          status: 'network_error',
          error: new Error(`Session refresh returned HTTP ${response.status}`),
        };
      }

      const data: AuthPayload = await response.json();
      if (!data?.access_token) {
        clearSession(true);
        return { status: 'unauthorized' };
      }

      const user = extractUserProfile(data);
      saveSession({
        accessToken: data.access_token,
        refreshToken: data.refresh_token || refreshToken,
        user,
      });

      return { status: 'refreshed', user, accessToken: data.access_token };
    } catch (error) {
      // Transient network / server cold-start failure: preserve stored tokens for retry
      return { status: 'network_error', error };
    }
  })().finally(() => {
    inFlightRefresh = null;
  });

  return inFlightRefresh;
}

export function revokeAndClearSession(): void {
  const refreshToken = getRefreshToken();
  clearSession(true);

  if (refreshToken) {
    fetch(`${API_BASE_URL}/auth/logout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refreshToken }),
      keepalive: true,
    }).catch(() => {
      /* best-effort revocation */
    });
  }
}
