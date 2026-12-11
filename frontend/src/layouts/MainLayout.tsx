import React, { useState, useEffect } from 'react';
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  FileText,
  History,
  Settings,
  LogOut,
  Menu,
  X,
  Shield,
  Sun,
  Moon,
} from 'lucide-react';
import { mockCurrentUser } from '../mocks/mockData';
import { useTheme } from '../contexts/ThemeContext';
import { useLanguage } from '../contexts/LanguageContext';
import { roleLabel } from '../i18n';
import { api, IS_MOCK_MODE } from '../services/api';
import { User } from '../types';
import { NotificationBell } from '../components/layout/NotificationBell';
import { LanguageToggle } from '../components/ui/LanguageToggle';

export const MainLayout: React.FC = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(
    IS_MOCK_MODE ? mockCurrentUser : null,
  );
  const navigate = useNavigate();
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();
  const { lang, t } = useLanguage();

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

  const navItems = [
    { label: t('nav.dashboard'), path: '/dashboard', icon: LayoutDashboard },
    { label: t('nav.documents'), path: '/documents', icon: FileText },
    { label: t('nav.history'), path: '/history', icon: History },
    { label: t('nav.settings'), path: '/settings', icon: Settings },
  ];

  return (
    <div className="min-h-screen flex flex-col md:flex-row" style={{ background: 'var(--bg-base)' }}>
      {/* ── Mobile top bar ── */}
      <div
        className="md:hidden sticky top-0 z-30 px-4 h-12 flex items-center justify-between"
        style={{
          background: 'var(--bg-surface)',
          borderBottom: '1px solid var(--border-subtle)',
        }}
      >
        <div className="flex items-center gap-2">
          <Shield className="w-4 h-4" style={{ color: 'var(--text-secondary)' }} />
          <span className="font-display font-semibold text-sm tracking-tight" style={{ color: 'var(--text-primary)' }}>
            VeriCite
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <LanguageToggle id="mobile-lang-toggle" />
          <NotificationBell placement="topbar" />
          {/* Theme toggle — mobile */}
          <button
            id="mobile-theme-toggle"
            onClick={toggleTheme}
            className="p-1.5 rounded-md transition-colors"
            style={{ color: 'var(--text-muted)' }}
            aria-label={t('common.toggleTheme')}
            title={theme === 'dark' ? t('common.lightMode') : t('common.darkMode')}
          >
            {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>
          <button
            id="mobile-menu-toggle"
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
        className={`fixed md:sticky top-0 inset-y-0 left-0 z-40 w-56 flex flex-col transition-transform duration-250 ease-spring md:translate-x-0 sidebar ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
        }`}
        style={{ height: '100vh' }}
      >
        {/* Brand */}
        <div
          className="h-12 px-4 flex items-center justify-between flex-shrink-0"
          style={{ borderBottom: '1px solid var(--border-subtle)' }}
        >
          <div className="flex items-center gap-2.5">
            <div
              className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0"
              style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid var(--border-default)' }}
            >
              <Shield className="w-3.5 h-3.5" style={{ color: 'var(--text-secondary)' }} />
            </div>
            <div>
              <span className="font-display font-semibold text-sm tracking-tight leading-none block" style={{ color: 'var(--text-primary)' }}>
                VeriCite
              </span>
              <span className="text-2xs block mt-0.5" style={{ color: 'var(--text-xmuted)' }}>
                {t('common.appTagline')}
              </span>
            </div>
          </div>
          <NotificationBell placement="sidebar" />
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-2 py-3 overflow-y-auto space-y-0.5">
          <p className="text-2xs font-medium uppercase tracking-widest px-2 mb-2 mt-1" style={{ color: 'var(--text-xmuted)' }}>
            {t('common.menu')}
          </p>
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive =
              location.pathname === item.path ||
              (item.path === '/documents' && location.pathname.startsWith('/reports/'));

            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={() => setMobileMenuOpen(false)}
                className={`nav-item w-full ${isActive ? 'active' : ''}`}
              >
                <Icon className="w-4 h-4 flex-shrink-0" strokeWidth={isActive ? 2 : 1.75} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Tech stack info */}
        <div className="px-3 py-3" style={{ borderTop: '1px solid var(--border-subtle)' }}>
          <p className="text-2xs px-1 mb-2" style={{ color: 'var(--text-xmuted)' }}>
            {t('common.poweredBy')}
          </p>
          <div className="flex flex-wrap gap-1 px-1">
            {['CrossRef', 'Sem. Scholar', 'SBERT'].map((tag) => (
              <span
                key={tag}
                className="text-2xs px-1.5 py-0.5 rounded"
                style={{
                  background: 'rgba(255,255,255,0.04)',
                  border: '1px solid var(--border-subtle)',
                  color: 'var(--text-xmuted)',
                }}
              >
                {tag}
              </span>
            ))}
          </div>
        </div>

        {/* User + logout */}
        <div className="px-2 pb-3 space-y-2">
          {/* Language toggle */}
          <LanguageToggle variant="sidebar" id="sidebar-lang-toggle" />

          {/* Theme toggle */}
          <button
            id="theme-toggle-btn"
            onClick={toggleTheme}
            className="w-full flex items-center gap-2.5 px-2 py-2 rounded-lg transition-all group"
            style={{ border: '1px solid var(--border-subtle)', color: 'var(--text-muted)' }}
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
            <span className="flex items-center justify-center w-5 h-5 flex-shrink-0">
              {theme === 'dark'
                ? <Sun className="w-3.5 h-3.5" />
                : <Moon className="w-3.5 h-3.5" />}
            </span>
            <span className="text-xs font-medium flex-1 text-left">
              {theme === 'dark' ? t('common.lightMode') : t('common.darkMode')}
            </span>
            {/* Toggle pill */}
            <span
              className="relative w-8 h-4 rounded-full flex-shrink-0 transition-colors duration-200"
              style={{ background: theme === 'dark' ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.12)' }}
            >
              <span
                className="absolute top-0.5 w-3 h-3 rounded-full transition-all duration-200"
                style={{
                  left: theme === 'dark' ? '2px' : 'calc(100% - 14px)',
                  background: 'var(--text-secondary)',
                }}
              />
            </span>
          </button>

          {currentUser?.role === 'admin' && (
            <NavLink
              to="/admin"
              className="w-full flex items-center justify-between px-2.5 py-1.5 rounded-lg text-xs font-medium transition-all hover:opacity-90"
              style={{
                background: 'var(--admin-accent-bg)',
                border: '1px solid var(--admin-accent-border)',
                color: 'var(--admin-accent-text)',
              }}
            >
              <div className="flex items-center gap-2">
                <Shield className="w-3.5 h-3.5" />
                <span>{t('common.adminConsole')}</span>
              </div>
              <span className="text-3xs font-mono px-1 py-0.5 rounded bg-amber-500/20 text-amber-300">
                PRO
              </span>
            </NavLink>
          )}

          <div
            className="flex items-center gap-2.5 px-2 py-2 rounded-lg"
            style={{ background: 'rgba(128,128,128,0.05)', border: '1px solid var(--border-subtle)' }}
          >
            {currentUser ? (
              <>
                <img
                  src={currentUser.avatar}
                  alt={currentUser.name}
                  className="w-6 h-6 rounded-full object-cover flex-shrink-0"
                  style={{ border: '1px solid var(--border-subtle)' }}
                />
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium truncate" style={{ color: 'var(--text-primary)' }}>
                    {currentUser.name}
                  </p>
                  <p className="text-2xs truncate" style={{ color: 'var(--text-xmuted)' }}>
                    {roleLabel(lang, currentUser.role)}
                  </p>
                </div>
              </>
            ) : (
              <>
                <div className="w-6 h-6 rounded-full animate-pulse flex-shrink-0" style={{ background: 'var(--border-subtle)' }} />
                <div className="flex-1 min-w-0 space-y-1">
                  <div className="h-2.5 w-20 rounded animate-pulse" style={{ background: 'var(--border-subtle)' }} />
                  <div className="h-2 w-12 rounded animate-pulse" style={{ background: 'var(--border-subtle)' }} />
                </div>
              </>
            )}
            <button
              id="logout-btn"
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
        <main className="flex-1 px-5 sm:px-7 lg:px-10 py-7 max-w-6xl mx-auto w-full">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
