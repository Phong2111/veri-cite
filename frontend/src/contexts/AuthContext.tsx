import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Shield } from 'lucide-react';
import { User } from '../types';
import { api, IS_MOCK_MODE } from '../services/api';
import {
  ACCESS_TOKEN_KEY,
  AUTH_EXPIRED_EVENT,
  AUTH_USER_UPDATED_EVENT,
  REFRESH_TOKEN_KEY,
  getAccessToken,
  getCachedUser,
  hasStoredSession,
  isAccessTokenLikelyValid,
} from '../services/authSession';
import { mockCurrentUser } from '../mocks/mockData';
import { useLanguage } from './LanguageContext';

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  setUser: (user: User | null) => void;
  refreshUser: () => Promise<User | null>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  setUser: () => {},
  refreshUser: async () => null,
  logout: () => {},
});

export const useAuth = () => useContext(AuthContext);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUserState] = useState<User | null>(() => {
    if (IS_MOCK_MODE) return mockCurrentUser;
    const cached = getCachedUser();
    if (cached && isAccessTokenLikelyValid(getAccessToken())) {
      return cached;
    }
    return null;
  });

  const [isLoading, setIsLoading] = useState<boolean>(() => {
    if (IS_MOCK_MODE) return false;
    if (!hasStoredSession()) return false;
    // If we already have a cached user AND a non-expired access token, render immediately
    // while verifying in the background; otherwise wait briefly for refresh/validation.
    const cached = getCachedUser();
    return !(cached && isAccessTokenLikelyValid(getAccessToken()));
  });

  const restoringRef = useRef<boolean>(false);

  const runRestore = useCallback(async (showSpinner = false): Promise<User | null> => {
    if (IS_MOCK_MODE) {
      setUserState(mockCurrentUser);
      setIsLoading(false);
      return mockCurrentUser;
    }
    if (!hasStoredSession()) {
      setUserState(null);
      setIsLoading(false);
      return null;
    }
    if (restoringRef.current) return null;
    restoringRef.current = true;
    if (showSpinner) setIsLoading(true);

    try {
      const result = await api.restoreSession();
      if (result.status === 'authenticated') {
        setUserState(result.user);
        return result.user;
      }
      if (result.status === 'unauthenticated') {
        setUserState(null);
        return null;
      }
      // Transient offline / server cold-start: keep cached profile if available, preserve tokens
      const fallback = getCachedUser();
      if (fallback) {
        setUserState((prev) => prev || fallback);
        return fallback;
      }
      return null;
    } finally {
      restoringRef.current = false;
      setIsLoading(false);
    }
  }, []);

  // Initial session restore on mount (auto-login)
  useEffect(() => {
    runRestore(false);
  }, [runRestore]);

  // Listen for profile updates, session expiration, tab focus after expiry, and multi-tab sync
  useEffect(() => {
    const onUserUpdated = (evt: Event) => {
      const detail = (evt as CustomEvent<User>).detail;
      if (detail) {
        setUserState(detail);
        setIsLoading(false);
      }
    };

    const onAuthExpired = () => {
      setUserState(null);
      setIsLoading(false);
    };

    const onStorage = (evt: StorageEvent) => {
      if (
        evt.key !== null &&
        evt.key !== ACCESS_TOKEN_KEY &&
        evt.key !== REFRESH_TOKEN_KEY
      ) {
        return;
      }
      if (!hasStoredSession()) {
        setUserState(null);
        setIsLoading(false);
      } else {
        const cached = getCachedUser();
        if (cached) setUserState(cached);
        runRestore(false);
      }
    };

    const onVisibilityChange = () => {
      if (
        document.visibilityState === 'visible' &&
        hasStoredSession() &&
        !isAccessTokenLikelyValid(getAccessToken())
      ) {
        runRestore(false);
      }
    };

    const onOnline = () => {
      if (hasStoredSession() && (!user || !isAccessTokenLikelyValid(getAccessToken()))) {
        runRestore(false);
      }
    };

    window.addEventListener(AUTH_USER_UPDATED_EVENT, onUserUpdated);
    window.addEventListener(AUTH_EXPIRED_EVENT, onAuthExpired);
    window.addEventListener('storage', onStorage);
    document.addEventListener('visibilitychange', onVisibilityChange);
    window.addEventListener('online', onOnline);

    return () => {
      window.removeEventListener(AUTH_USER_UPDATED_EVENT, onUserUpdated);
      window.removeEventListener(AUTH_EXPIRED_EVENT, onAuthExpired);
      window.removeEventListener('storage', onStorage);
      document.removeEventListener('visibilitychange', onVisibilityChange);
      window.removeEventListener('online', onOnline);
    };
  }, [runRestore, user]);

  const setUser = useCallback((next: User | null) => {
    setUserState(next);
    setIsLoading(false);
  }, []);

  const refreshUser = useCallback(async () => {
    return runRestore(false);
  }, [runRestore]);

  const logout = useCallback(() => {
    api.logout();
    setUserState(null);
    setIsLoading(false);
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        isLoading,
        setUser,
        refreshUser,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

const SessionLoadingScreen: React.FC = () => {
  const { t } = useLanguage();
  return (
    <div
      className="min-h-screen flex items-center justify-center"
      style={{ background: 'var(--bg-base)' }}
    >
      <div className="flex flex-col items-center gap-3">
        <div
          className="w-9 h-9 rounded-lg flex items-center justify-center relative"
          style={{
            background: 'rgba(128,128,128,0.06)',
            border: '1px solid var(--border-subtle)',
          }}
        >
          <Shield className="w-4 h-4" style={{ color: 'var(--text-secondary)' }} />
        </div>
        <div className="flex items-center gap-2">
          <div
            className="w-3.5 h-3.5 rounded-full border-2 border-t-transparent animate-spin"
            style={{
              borderColor: 'var(--border-default)',
              borderTopColor: 'var(--text-primary)',
            }}
          />
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('auth.session.restoring')}
          </p>
        </div>
      </div>
    </div>
  );
};

export const RequireAuth: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return <SessionLoadingScreen />;
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
};

export const GuestOnly: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return <SessionLoadingScreen />;
  }

  if (user) {
    const state = location.state as { from?: { pathname?: string; search?: string } } | null;
    const fromPath = state?.from?.pathname;
    const target =
      fromPath && fromPath !== '/login' && fromPath !== '/register'
        ? `${fromPath}${state?.from?.search || ''}`
        : '/dashboard';
    return <Navigate to={target} replace />;
  }

  return <>{children}</>;
};
