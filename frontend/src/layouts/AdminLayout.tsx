import React, { useState, useEffect } from 'react';
import { Outlet, NavLink, useNavigate, useLocation, Navigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  FileText,
  GitBranch,
  BookOpen,
  Settings,
  ScrollText,
  BarChart3,
  Shield,
  ShieldAlert,
  LogOut,
  Menu,
  X,
  Sun,
  Moon,
  ChevronLeft,
  Activity,
} from 'lucide-react';
import { useTheme } from '../contexts/ThemeContext';
import { useLanguage } from '../contexts/LanguageContext';
import { TranslationKey } from '../i18n';
import { LanguageToggle } from '../components/ui/LanguageToggle';
import { api } from '../services/api';
import { User } from '../types';

// ─── Admin Guard ──────────────────────────────────────────────────────────────
export const AdminGuard: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const { t } = useLanguage();

  useEffect(() => {
    api
      .getCurrentUser()
      .then((u) => {
        setUser(u);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div
        className="min-h-screen flex items-center justify-center"
        style={{ background: 'var(--bg-base)' }}
      >
        <div className="flex flex-col items-center gap-3">
          <div
            className="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
            style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
          />
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('nav.admin.verifyingAccess')}
          </p>
        </div>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== 'admin') return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
};

// ─── Nav structure ────────────────────────────────────────────────────────────
const navGroups: {
  labelKey: TranslationKey;
  items: { labelKey: TranslationKey; path: string; icon: React.ComponentType<any>; exact?: boolean }[];
}[] = [
  {
    labelKey: 'nav.admin.overview',
    items: [
      { labelKey: 'nav.admin.dashboard', path: '/admin', icon: LayoutDashboard, exact: true },
      { labelKey: 'nav.admin.analytics', path: '/admin/analytics', icon: BarChart3 },
    ],
  },
  {
    labelKey: 'nav.admin.management',
    items: [
      { labelKey: 'nav.admin.users', path: '/admin/users', icon: Users },
      { labelKey: 'nav.admin.documents', path: '/admin/documents', icon: FileText },
      { labelKey: 'nav.admin.reports', path: '/admin/reports', icon: BookOpen },
    ],
  },
  {
    labelKey: 'nav.admin.system',
    items: [
      { labelKey: 'nav.admin.pipeline', path: '/admin/pipeline', icon: GitBranch },
      { labelKey: 'nav.admin.auditLogs', path: '/admin/audit-logs', icon: ScrollText },
      { labelKey: 'nav.admin.settings', path: '/admin/settings', icon: Settings },
    ],
  },
];

// ─── AdminLayout ──────────────────────────────────────────────────────────────
export const AdminLayout: React.FC = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const navigate = useNavigate();
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();
  const { t } = useLanguage();

  useEffect(() => {
    api.getCurrentUser().then(setCurrentUser).catch(() => {});
    const onUserUpdated = (evt: Event) => {
      const detail = (evt as CustomEvent<User>).detail;
      if (detail) setCurrentUser(detail);
    };
    window.addEventListener('vericite:user-updated', onUserUpdated);
    return () => window.removeEventListener('vericite:user-updated', onUserUpdated);
  }, []);

  const handleLogout = () => {
    api.logout();
    navigate('/login');
  };

  const isActive = (path: string, exact?: boolean) => {
    if (exact) return location.pathname === path;
    return location.pathname === path || location.pathname.startsWith(path + '/');
  };

  return (
    <div
      className="min-h-screen flex flex-col md:flex-row"
      style={{ background: 'var(--bg-base)' }}
    >
      {/* ── Mobile top bar ── */}
      <div
        className="md:hidden sticky top-0 z-30 px-4 h-12 flex items-center justify-between"
        style={{
          background: 'var(--bg-surface)',
          borderBottom: '1px solid var(--admin-accent-border)',
        }}
      >
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-4 h-4" style={{ color: 'var(--admin-accent)' }} />
          <span
            className="font-display font-semibold text-sm tracking-tight"
            style={{ color: 'var(--text-primary)' }}
          >
            {t('nav.admin.panelTitle')}
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <LanguageToggle id="admin-mobile-lang-toggle" />
          <button
            onClick={toggleTheme}
            className="p-1.5 rounded-md transition-colors"
            style={{ color: 'var(--text-muted)' }}
            aria-label={t('common.toggleTheme')}
          >
            {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="p-1.5 rounded-md transition-colors"
            style={{ color: 'var(--text-muted)' }}
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* ── Sidebar ── */}
      <aside
        className={`fixed md:sticky top-0 inset-y-0 left-0 z-40 w-60 flex flex-col transition-transform duration-250 ease-spring md:translate-x-0 ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
        }`}
        style={{
          height: '100vh',
          background: 'var(--bg-surface)',
          borderRight: '1px solid var(--border-subtle)',
        }}
      >
        {/* Brand */}
        <div
          className="h-12 px-4 flex items-center gap-2.5 flex-shrink-0"
          style={{ borderBottom: '1px solid var(--admin-accent-border)' }}
        >
          <div
            className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0"
            style={{
              background: 'var(--admin-accent-bg)',
              border: '1px solid var(--admin-accent-border)',
            }}
          >
            <ShieldAlert className="w-3.5 h-3.5" style={{ color: 'var(--admin-accent)' }} />
          </div>
          <div>
            <span
              className="font-display font-semibold text-sm tracking-tight leading-none block"
              style={{ color: 'var(--text-primary)' }}
            >
              {t('nav.admin.panelTitle')}
            </span>
            <span
              className="text-2xs block mt-0.5 font-medium"
              style={{ color: 'var(--admin-accent-text)' }}
            >
              {t('nav.admin.systemSub')}
            </span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-2 py-3 overflow-y-auto">
          {navGroups.map((group) => (
            <div key={group.labelKey} className="mb-4">
              <p
                className="text-2xs font-medium uppercase tracking-widest px-2 mb-1"
                style={{ color: 'var(--text-xmuted)' }}
              >
                {t(group.labelKey)}
              </p>
              <div className="space-y-0.5">
                {group.items.map((item) => {
                  const Icon = item.icon;
                  const active = isActive(item.path, item.exact);
                  return (
                    <NavLink
                      key={item.path}
                      to={item.path}
                      onClick={() => setMobileMenuOpen(false)}
                      end={item.exact}
                      className="w-full flex items-center gap-2.5 px-2 py-1.5 rounded-md text-xs font-medium transition-all"
                      style={
                        active
                          ? {
                              background: 'var(--admin-accent-bg)',
                              color: 'var(--admin-accent-text)',
                              border: '1px solid var(--admin-accent-border)',
                            }
                          : {
                              color: 'var(--text-secondary)',
                              border: '1px solid transparent',
                            }
                      }
                      onMouseEnter={(e) => {
                        if (!active) {
                          e.currentTarget.style.background = 'rgba(128,128,128,0.06)';
                          e.currentTarget.style.color = 'var(--text-primary)';
                        }
                      }}
                      onMouseLeave={(e) => {
                        if (!active) {
                          e.currentTarget.style.background = 'transparent';
                          e.currentTarget.style.color = 'var(--text-secondary)';
                        }
                      }}
                    >
                      <Icon
                        className="w-3.5 h-3.5 flex-shrink-0"
                        strokeWidth={active ? 2.2 : 1.75}
                        style={{ color: active ? 'var(--admin-accent)' : undefined }}
                      />
                      <span>{t(item.labelKey)}</span>
                    </NavLink>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        {/* Back to App + User */}
        <div className="px-2 pb-3 space-y-2" style={{ borderTop: '1px solid var(--border-subtle)' }}>
          {/* Back to user app */}
          <button
            onClick={() => navigate('/dashboard')}
            className="w-full flex items-center gap-2 px-2 py-1.5 rounded-md text-xs transition-all mt-2"
            style={{ color: 'var(--text-muted)', border: '1px solid transparent' }}
            onMouseEnter={(e) => {
              e.currentTarget.style.background = 'rgba(128,128,128,0.06)';
              e.currentTarget.style.color = 'var(--text-secondary)';
              e.currentTarget.style.borderColor = 'var(--border-subtle)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = 'transparent';
              e.currentTarget.style.color = 'var(--text-muted)';
              e.currentTarget.style.borderColor = 'transparent';
            }}
          >
            <ChevronLeft className="w-3 h-3 flex-shrink-0" />
            <Shield className="w-3 h-3 flex-shrink-0" />
            <span>{t('common.backToApp')}</span>
          </button>

          {/* Language toggle */}
          <LanguageToggle variant="sidebar" id="admin-lang-toggle" />

          {/* Theme toggle */}
          <button
            id="admin-theme-toggle"
            onClick={toggleTheme}
            className="w-full flex items-center gap-2.5 px-2 py-1.5 rounded-md text-xs transition-all"
            style={{ color: 'var(--text-muted)', border: '1px solid transparent' }}
            onMouseEnter={(e) => {
              e.currentTarget.style.background = 'rgba(128,128,128,0.06)';
              e.currentTarget.style.color = 'var(--text-secondary)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = 'transparent';
              e.currentTarget.style.color = 'var(--text-muted)';
            }}
            aria-label={t('common.toggleTheme')}
          >
            {theme === 'dark' ? (
              <Sun className="w-3.5 h-3.5 flex-shrink-0" />
            ) : (
              <Moon className="w-3.5 h-3.5 flex-shrink-0" />
            )}
            <span className="flex-1 text-left">
              {theme === 'dark' ? t('common.lightMode') : t('common.darkMode')}
            </span>
            <span
              className="relative w-7 h-3.5 rounded-full flex-shrink-0 transition-colors"
              style={{
                background:
                  theme === 'dark' ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.12)',
              }}
            >
              <span
                className="absolute top-0.5 w-2.5 h-2.5 rounded-full transition-all duration-200"
                style={{
                  left: theme === 'dark' ? '2px' : 'calc(100% - 12px)',
                  background: 'var(--text-secondary)',
                }}
              />
            </span>
          </button>

          {/* User card */}
          {currentUser && (
            <div
              className="flex items-center gap-2.5 px-2 py-2 rounded-lg"
              style={{
                background: 'rgba(128,128,128,0.05)',
                border: '1px solid var(--border-subtle)',
              }}
            >
              {currentUser.avatar ? (
                <img
                  src={currentUser.avatar}
                  alt={currentUser.name}
                  className="w-6 h-6 rounded-full object-cover flex-shrink-0"
                  style={{ border: '1px solid var(--border-subtle)' }}
                />
              ) : (
                <div
                  className="w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 text-2xs font-semibold"
                  style={{
                    background: 'var(--admin-accent-bg)',
                    border: '1px solid var(--admin-accent-border)',
                    color: 'var(--admin-accent-text)',
                  }}
                >
                  {currentUser.name.charAt(0)}
                </div>
              )}
              <div className="flex-1 min-w-0">
                <p className="text-xs font-medium truncate" style={{ color: 'var(--text-primary)' }}>
                  {currentUser.name}
                </p>
                <p className="text-2xs truncate" style={{ color: 'var(--admin-accent-text)' }}>
                  {t('role.admin')}
                </p>
              </div>
              <button
                id="admin-logout-btn"
                onClick={handleLogout}
                className="p-1 rounded transition-colors flex-shrink-0"
                style={{ color: 'var(--text-muted)' }}
                title={t('common.signOut')}
                onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-secondary)')}
                onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
              >
                <LogOut className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
        </div>
      </aside>

      {/* Mobile backdrop */}
      {mobileMenuOpen && (
        <div
          className="fixed inset-0 z-30 md:hidden"
          style={{ background: 'rgba(0,0,0,0.7)' }}
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-x-hidden">
        {/* Top breadcrumb bar */}
        <div
          className="hidden md:flex items-center justify-between px-8 h-10 flex-shrink-0"
          style={{
            background: 'var(--bg-surface)',
            borderBottom: '1px solid var(--border-subtle)',
          }}
        >
          <div className="flex items-center gap-2">
            <Activity className="w-3 h-3" style={{ color: 'var(--admin-accent)' }} />
            <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
              VeriCite
            </span>
            <span className="text-xs" style={{ color: 'var(--text-xmuted)' }}>
              /
            </span>
            <span className="text-xs font-medium" style={{ color: 'var(--admin-accent-text)' }}>
              {t('nav.admin.panelTitle')}
            </span>
          </div>
          <div className="flex items-center gap-2.5">
            <LanguageToggle id="admin-topbar-lang-toggle" />
            <div
              className="flex items-center gap-1.5 px-2 py-0.5 rounded-full text-2xs font-medium"
              style={{
                background: 'var(--admin-accent-bg)',
                border: '1px solid var(--admin-accent-border)',
                color: 'var(--admin-accent-text)',
              }}
            >
              <ShieldAlert className="w-2.5 h-2.5" />
              {t('nav.admin.modeBadge')}
            </div>
          </div>
        </div>

        <main className="flex-1 px-5 sm:px-7 lg:px-10 py-7 max-w-7xl mx-auto w-full">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
