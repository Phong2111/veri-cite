import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, Mail, Lock, User, ArrowRight, Sun, Moon } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';
import { useTheme } from '../contexts/ThemeContext';
import { useLanguage } from '../contexts/LanguageContext';
import { useAuth } from '../contexts/AuthContext';
import { LanguageToggle } from '../components/ui/LanguageToggle';

export const Register: React.FC = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { t } = useLanguage();
  const { setUser } = useAuth();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password.length < 6) { setError(t('auth.register.passwordShort')); return; }
    setError('');
    setLoading(true);
    try {
      const createdUser = await api.register(name, email, password, true);
      setUser(createdUser);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err instanceof Error && err.message ? err.message : t('auth.register.errorFallback'));
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex relative" style={{ background: 'var(--bg-base)' }}>
      {/* Language & Theme toggles — top right */}
      <div className="absolute top-4 right-4 z-10 flex items-center gap-2">
        <LanguageToggle id="register-lang-toggle" />
        <button
          id="register-theme-toggle"
          onClick={toggleTheme}
          className="p-2 rounded-lg transition-colors"
          style={{
            background: 'rgba(128,128,128,0.06)',
            border: '1px solid var(--border-subtle)',
            color: 'var(--text-muted)',
          }}
          aria-label={t('common.toggleTheme')}
          title={theme === 'dark' ? t('common.lightMode') : t('common.darkMode')}
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
      </div>
      {/* ── Left panel: branding ── */}
      <div
        className="hidden lg:flex flex-col justify-between w-[420px] flex-shrink-0 px-10 py-10"
        style={{ borderRight: '1px solid var(--border-subtle)' }}
      >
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

        <div className="space-y-4">
          <h1 className="text-3xl font-semibold tracking-tight leading-snug" style={{ color: 'var(--text-primary)' }}>
            {t('auth.register.heroTitle1')}
            <br />
            <span style={{ color: 'var(--text-muted)' }}>{t('auth.register.heroTitle2')}</span>
          </h1>
          <p className="text-sm leading-relaxed" style={{ color: 'var(--text-muted)' }}>
            {t('auth.register.heroDesc')}
          </p>
        </div>

        <div className="flex flex-col gap-2">
          {[t('auth.register.feat1'), t('auth.register.feat2'), t('auth.register.feat3')].map((feat) => (
            <div key={feat} className="flex items-center gap-2">
              <div className="w-1 h-1 rounded-full" style={{ background: 'var(--text-xmuted)' }} />
              <span className="text-xs font-mono" style={{ color: 'var(--text-xmuted)' }}>{feat}</span>
            </div>
          ))}
        </div>
      </div>

      {/* ── Right panel: register form ── */}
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
          <div className="mb-7">
            <h2 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
              {t('auth.register.title')}
            </h2>
            <p className="mt-1 text-sm" style={{ color: 'var(--text-muted)' }}>
              {t('auth.register.subtitle')}
            </p>
          </div>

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

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              id="register-name"
              type="text"
              placeholder={t('auth.register.fullNamePlaceholder')}
              value={name}
              onChange={(e) => setName(e.target.value)}
              leftIcon={<User className="w-3.5 h-3.5" />}
              label={t('auth.register.fullName')}
              required
            />
            <Input
              id="register-email"
              type="email"
              placeholder={t('auth.login.emailPlaceholder')}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              leftIcon={<Mail className="w-3.5 h-3.5" />}
              label={t('auth.login.email')}
              required
            />
            <Input
              id="register-password"
              type="password"
              placeholder={t('auth.register.passwordPlaceholder')}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              leftIcon={<Lock className="w-3.5 h-3.5" />}
              label={t('auth.login.password')}
              helper={t('auth.register.passwordHelper')}
              required
            />

            <Button
              id="register-submit-btn"
              type="submit"
              loading={loading}
              className="w-full"
              size="lg"
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              {t('auth.register.submit')}
            </Button>
          </form>

          <div className="mt-6 pt-6" style={{ borderTop: '1px solid var(--border-subtle)' }}>
            <p className="text-xs text-center" style={{ color: 'var(--text-muted)' }}>
              {t('auth.register.hasAccount')}{' '}
              <button
                type="button"
                onClick={() => navigate('/login')}
                className="font-medium transition-colors"
                style={{ color: 'var(--text-secondary)' }}
                onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-primary)')}
                onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-secondary)')}
              >
                {t('auth.register.signIn')}
              </button>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
