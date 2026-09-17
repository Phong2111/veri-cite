import React, { useState } from 'react';
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  FileText,
  History,
  Settings,
  LogOut,
  ShieldCheck,
  Menu,
  X,
  Sparkles,
  ChevronRight,
} from 'lucide-react';
import { mockCurrentUser } from '../mocks/mockData';

export const MainLayout: React.FC = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => navigate('/login');

  const navItems = [
    { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard, desc: 'Upload & overview' },
    { label: 'Documents', path: '/documents', icon: FileText, desc: 'Manage essays' },
    { label: 'History', path: '/history', icon: History, desc: 'Past analyses' },
    { label: 'Settings', path: '/settings', icon: Settings, desc: 'Preferences' },
  ];

  return (
    <div className="min-h-screen flex flex-col md:flex-row" style={{ background: 'var(--bg-base)' }}>
      {/* Mobile Top Bar */}
      <div className="md:hidden sticky top-0 z-30 px-4 py-3 flex items-center justify-between"
        style={{ background: 'rgba(10,13,20,0.95)', borderBottom: '1px solid rgba(255,255,255,0.08)', backdropFilter: 'blur(12px)' }}>
        <div className="flex items-center gap-2.5">
          <div className="p-1.5 rounded-xl" style={{ background: 'linear-gradient(135deg, #3b82f6, #6366f1)' }}>
            <ShieldCheck className="w-5 h-5 text-white" />
          </div>
          <span className="font-display font-bold text-base text-white tracking-tight">VeriCite</span>
        </div>
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="p-2 rounded-xl text-slate-400 hover:text-white transition-colors"
          style={{ background: 'rgba(255,255,255,0.05)' }}
          aria-label="Toggle navigation menu"
        >
          {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {/* Sidebar */}
      <aside
        className={`fixed md:sticky top-0 inset-y-0 left-0 z-40 w-64 flex flex-col transition-transform duration-250 ease-in-out md:translate-x-0 glass-sidebar ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
        }`}
        style={{ height: '100vh' }}
      >
        {/* Brand Header */}
        <div className="p-5 flex items-center gap-3" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
          <div className="p-2 rounded-2xl flex-shrink-0"
            style={{ background: 'linear-gradient(135deg, #3b82f6 0%, #6366f1 100%)', boxShadow: '0 4px 15px rgba(59,130,246,0.3)' }}>
            <ShieldCheck className="w-5 h-5 text-white" />
          </div>
          <div>
            <span className="font-display font-bold text-lg text-white tracking-tight leading-none block">
              VeriCite
            </span>
            <span className="text-2xs font-medium tracking-wide mt-0.5 block" style={{ color: 'rgba(148,163,184,0.7)' }}>
              Neuro-Symbolic Engine
            </span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-3 space-y-0.5 overflow-y-auto">
          <div className="text-2xs font-semibold uppercase tracking-widest px-3 mb-3 mt-1"
            style={{ color: 'rgba(100,116,139,0.8)' }}>
            Navigation
          </div>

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
                className={`group flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 relative ${
                  isActive ? 'nav-active text-blue-400' : 'text-slate-400 hover:text-slate-200'
                }`}
                style={isActive ? undefined : undefined}
              >
                <div className={`p-1.5 rounded-lg transition-all ${
                  isActive
                    ? 'bg-blue-500/20 text-blue-400'
                    : 'bg-white/5 text-slate-500 group-hover:bg-white/8 group-hover:text-slate-300'
                }`}>
                  <Icon className="w-4 h-4" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className={`font-semibold text-xs ${isActive ? 'text-blue-400' : 'text-slate-300 group-hover:text-slate-100'}`}>
                    {item.label}
                  </div>
                  <div className="text-2xs truncate" style={{ color: 'rgba(100,116,139,0.7)' }}>
                    {item.desc}
                  </div>
                </div>
                {isActive && (
                  <ChevronRight className="w-3.5 h-3.5 text-blue-500/60" />
                )}
              </NavLink>
            );
          })}
        </nav>

        {/* Research Badge */}
        <div className="mx-3 mb-3 p-3 rounded-2xl" style={{ background: 'rgba(59,130,246,0.07)', border: '1px solid rgba(59,130,246,0.15)' }}>
          <div className="flex items-center gap-2 mb-1.5">
            <Sparkles className="w-3.5 h-3.5 text-blue-400" />
            <span className="text-2xs font-bold text-blue-400 tracking-wide">Research Edition</span>
          </div>
          <p className="text-2xs leading-relaxed" style={{ color: 'rgba(148,163,184,0.6)' }}>
            CrossRef • Semantic Scholar • OpenAlex • Sentence-BERT
          </p>
        </div>

        {/* User Profile */}
        <div className="p-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
          <div className="flex items-center gap-3 px-2 py-2 rounded-xl group"
            style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.06)' }}>
            <img
              src={mockCurrentUser.avatar}
              alt={mockCurrentUser.name}
              className="w-8 h-8 rounded-full object-cover flex-shrink-0 ring-1 ring-white/10"
            />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-semibold text-slate-200 truncate">{mockCurrentUser.name}</p>
              <p className="text-2xs truncate" style={{ color: 'rgba(100,116,139,0.8)' }}>{mockCurrentUser.role}</p>
            </div>
            <button
              onClick={handleLogout}
              className="p-1.5 rounded-lg text-slate-600 hover:text-rose-400 transition-colors flex-shrink-0"
              style={{ background: 'rgba(255,255,255,0.04)' }}
              title="Sign out"
            >
              <LogOut className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile Backdrop */}
      {mobileMenuOpen && (
        <div
          className="fixed inset-0 z-30 md:hidden"
          style={{ background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(4px)' }}
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-x-hidden">
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
