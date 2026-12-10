import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, Mail, Lock, ArrowRight, Sun, Moon } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';
import { useTheme } from '../contexts/ThemeContext';

export const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [showForgotHelp, setShowForgotHelp] = useState(false);
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.login(email, password);
      navigate('/dashboard');
    } catch (err) {
      setError(err instanceof Error && err.message ? err.message : 'Invalid email or password.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="min-h-screen flex relative"
      style={{ background: 'var(--bg-base)' }}
    >
      {/* Theme toggle — top right */}
      <button
        id="auth-theme-toggle"
        onClick={toggleTheme}
        className="absolute top-4 right-4 z-10 p-2 rounded-lg transition-colors"
        style={{
          background: 'rgba(128,128,128,0.06)',
          border: '1px solid var(--border-subtle)',
          color: 'var(--text-muted)',
        }}
        aria-label="Toggle theme"
        title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
      >
        {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
      </button>
      {/* ── Left panel: editorial branding ── */}
      <div
        className="hidden lg:flex flex-col justify-between w-[420px] flex-shrink-0 px-10 py-10"
        style={{ borderRight: '1px solid var(--border-subtle)' }}
      >
        {/* Brand */}
        <div className="flex items-center gap-2.5">
          <div
            className="w-7 h-7 rounded-lg flex items-center justify-center"
            style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid var(--border-default)' }}
          >
            <Shield className="w-4 h-4" style={{ color: 'var(--text-secondary)' }} />
          </div>
          <span className="font-display font-semibold text-sm tracking-tight" style={{ color: 'var(--text-primary)' }}>
            VeriCite
          </span>
        </div>

        {/* Tagline */}
        <div className="space-y-4">
          <h1 className="text-3xl font-semibold tracking-tight leading-snug" style={{ color: 'var(--text-primary)' }}>
            Academic citation
            <br />
            <span style={{ color: 'var(--text-muted)' }}>integrity, automated.</span>
          </h1>
          <p className="text-sm leading-relaxed" style={{ color: 'var(--text-muted)' }}>
            Detect hallucinated, misattributed, and suspicious sources in student essays using neuro-symbolic AI and cross-referencing across CrossRef, Semantic Scholar, and OpenAlex.
          </p>
        </div>

        {/* Footer note */}
        <div className="flex flex-col gap-2">
          {['CrossRef database', 'Semantic Scholar', 'OpenAlex', 'Sentence-BERT'].map((tech) => (
            <div key={tech} className="flex items-center gap-2">
              <div className="w-1 h-1 rounded-full" style={{ background: 'var(--text-xmuted)' }} />
              <span className="text-xs font-mono" style={{ color: 'var(--text-xmuted)' }}>{tech}</span>
            </div>
          ))}
        </div>
      </div>

      {/* ── Right panel: login form ── */}
      <div className="flex-1 flex flex-col items-center justify-center px-6 py-10">
        {/* Mobile brand */}
        <div className="lg:hidden flex items-center gap-2 mb-10">
          <div
            className="w-7 h-7 rounded-lg flex items-center justify-center"
            style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid var(--border-default)' }}
          >
            <Shield className="w-4 h-4" style={{ color: 'var(--text-secondary)' }} />
          </div>
          <span className="font-display font-semibold text-sm tracking-tight" style={{ color: 'var(--text-primary)' }}>
            VeriCite
          </span>
        </div>

        <div className="w-full max-w-sm animate-slide-up">
          {/* Heading */}
          <div className="mb-7">
            <h2 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
              Sign in
            </h2>
            <p className="mt-1 text-sm" style={{ color: 'var(--text-muted)' }}>
              Enter your research account credentials
            </p>
          </div>

          {/* Error */}
          {error && (
            <div
              className="mb-5 px-4 py-3 rounded-lg text-xs"
              style={{
                background: 'rgba(239,68,68,0.07)',
                border: '1px solid rgba(239,68,68,0.18)',
                color: 'var(--status-hallucinated)',
              }}
            >
              {error}
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              id="login-email"
              type="email"
              placeholder="you@institution.edu"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              leftIcon={<Mail className="w-3.5 h-3.5" />}
              label="Email"
              required
            />
            <div className="space-y-1.5">
              <Input
                id="login-password"
                type="password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                leftIcon={<Lock className="w-3.5 h-3.5" />}
                label="Password"
                required
              />
              <div className="flex justify-end">
                <button
                  type="button"
                  onClick={() => setShowForgotHelp((v) => !v)}
                  className="text-xs transition-colors"
                  style={{ color: 'var(--text-muted)' }}
                  onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-secondary)')}
                  onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                >
                  Forgot password?
                </button>
              </div>
              {showForgotHelp && (
                <div
                  className="px-3.5 py-2.5 rounded-lg text-xs leading-relaxed"
                  style={{
                    background: 'rgba(59,130,246,0.07)',
                    border: '1px solid rgba(59,130,246,0.2)',
                    color: 'var(--text-secondary)',
                  }}
                >
                  Password resets are handled by your VeriCite administrator. Ask an admin to issue a temporary password, then sign in and update it under <strong>Settings → Security</strong>.
                </div>
              )}
            </div>

            <Button
              id="login-submit-btn"
              type="submit"
              loading={loading}
              className="w-full"
              size="lg"
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              Sign in
            </Button>
          </form>

          {/* Divider + register link */}
          <div className="mt-6 pt-6" style={{ borderTop: '1px solid var(--border-subtle)' }}>
            <p className="text-xs text-center" style={{ color: 'var(--text-muted)' }}>
              No account?{' '}
              <button
                type="button"
                onClick={() => navigate('/register')}
                className="font-medium transition-colors"
                style={{ color: 'var(--text-secondary)' }}
                onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-primary)')}
                onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-secondary)')}
              >
                Create one
              </button>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
