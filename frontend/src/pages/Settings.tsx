import React, { useState, useEffect, useCallback } from 'react';
import {
  User as UserIcon,
  Sliders,
  Bell,
  Check,
  Info,
  Save,
  Lock,
  RotateCcw,
  AlertTriangle,
  Eye,
  EyeOff,
  Building,
  Globe,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';
import { AnalysisSettings, CitationStyle, User } from '../types';
import { useLanguage } from '../contexts/LanguageContext';
import { Language, roleLabel } from '../i18n';

interface ToggleProps {
  checked: boolean;
  onChange: (val: boolean) => void;
  id: string;
  disabled?: boolean;
}

const Toggle: React.FC<ToggleProps> = ({ checked, onChange, id, disabled = false }) => (
  <button
    id={id}
    type="button"
    disabled={disabled}
    onClick={() => !disabled && onChange(!checked)}
    className="relative w-10 h-[22px] rounded-full transition-all duration-200 flex-shrink-0 disabled:opacity-45 disabled:cursor-not-allowed"
    style={{
      background: checked ? 'var(--text-primary)' : 'rgba(128,128,128,0.18)',
      border: `1px solid ${checked ? 'var(--text-primary)' : 'var(--border-default)'}`,
    }}
    aria-checked={checked}
    role="switch"
  >
    <span
      className="absolute top-0.5 w-4 h-4 rounded-full transition-all duration-200 shadow-sm"
      style={{
        left: checked ? 'calc(100% - 18px)' : '2px',
        background: checked ? 'var(--bg-base)' : 'var(--text-muted)',
      }}
    />
  </button>
);

export const Settings: React.FC = () => {
  const { lang, setLang, t } = useLanguage();
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  // Profile state
  const [user, setUser] = useState<User | null>(null);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [department, setDepartment] = useState('');
  const [savingProfile, setSavingProfile] = useState(false);
  const [profileMsg, setProfileMsg] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);

  // Password state
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showCurrentPw, setShowCurrentPw] = useState(false);
  const [showNewPw, setShowNewPw] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);
  const [passwordMsg, setPasswordMsg] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);

  // Analysis & notification preferences state
  const [serverSettings, setServerSettings] = useState<AnalysisSettings | null>(null);
  const [citationStyle, setCitationStyle] = useState<CitationStyle>('UNKNOWN');
  const [similarityThreshold, setSimilarityThreshold] = useState<number>(0.45);
  const [notifyOnComplete, setNotifyOnComplete] = useState<boolean>(true);
  const [emailNotification, setEmailNotification] = useState<boolean>(true);
  const [savingPrefs, setSavingPrefs] = useState(false);
  const [resettingDefaults, setResettingDefaults] = useState(false);
  const [prefsMsg, setPrefsMsg] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);

  const styleOptions: { value: CitationStyle; label: string; hint: string }[] = [
    { value: 'UNKNOWN', label: t('settings.analysis.style.auto'), hint: t('settings.analysis.style.autoHint') },
    { value: 'APA', label: t('settings.analysis.style.apa'), hint: t('settings.analysis.style.apaHint') },
    { value: 'IEEE', label: t('settings.analysis.style.ieee'), hint: t('settings.analysis.style.ieeeHint') },
  ];

  const applyServerSettings = useCallback((s: AnalysisSettings) => {
    setServerSettings(s);
    setCitationStyle(s.citationStyle || 'UNKNOWN');
    setSimilarityThreshold(s.similarityThreshold ?? 0.45);
    setNotifyOnComplete(s.notifyOnComplete ?? true);
    setEmailNotification(s.emailNotification ?? true);
  }, []);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [u, s] = await Promise.all([api.getCurrentUser(), api.getSettings()]);
      setUser(u);
      setName(u.name || '');
      setEmail(u.email || '');
      setDepartment(u.department || '');
      applyServerSettings(s);
    } catch (err) {
      setLoadError(err instanceof Error ? err.message : t('settings.loadError'));
    } finally {
      setLoading(false);
    }
  }, [applyServerSettings, t]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const profileDirty =
    !!user &&
    (name.trim() !== (user.name || '').trim() ||
      email.trim().toLowerCase() !== (user.email || '').trim().toLowerCase() ||
      department.trim() !== (user.department || '').trim());

  const prefsDirty =
    !!serverSettings &&
    (citationStyle !== serverSettings.citationStyle ||
      Math.abs(similarityThreshold - serverSettings.similarityThreshold) > 0.001 ||
      notifyOnComplete !== serverSettings.notifyOnComplete ||
      emailNotification !== serverSettings.emailNotification);

  const hasCustomAnalysis = !!(
    serverSettings?.isCustomCitationStyle || serverSettings?.isCustomSimilarityThreshold
  );

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profileDirty) return;
    setProfileMsg(null);
    if (!name.trim()) {
      setProfileMsg({ type: 'err', text: t('settings.profile.nameEmpty') });
      return;
    }
    if (!email.trim() || !email.includes('@')) {
      setProfileMsg({ type: 'err', text: t('settings.profile.emailInvalid') });
      return;
    }
    setSavingProfile(true);
    try {
      const updated = await api.updateProfile({
        name: name.trim(),
        email: email.trim(),
        department: department.trim(),
      });
      setUser(updated);
      setName(updated.name);
      setEmail(updated.email);
      setDepartment(updated.department);
      setProfileMsg({ type: 'ok', text: t('settings.profile.saved') });
      setTimeout(() => setProfileMsg(null), 3500);
    } catch (err) {
      setProfileMsg({
        type: 'err',
        text: err instanceof Error ? err.message : t('settings.loadError'),
      });
    } finally {
      setSavingProfile(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPasswordMsg(null);
    if (newPassword.length < 6) {
      setPasswordMsg({ type: 'err', text: t('settings.security.shortErr') });
      return;
    }
    if (newPassword !== confirmPassword) {
      setPasswordMsg({ type: 'err', text: t('settings.security.mismatchErr') });
      return;
    }
    if (newPassword === currentPassword) {
      setPasswordMsg({ type: 'err', text: t('settings.security.sameErr') });
      return;
    }
    setSavingPassword(true);
    try {
      await api.changePassword(currentPassword, newPassword);
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      setPasswordMsg({ type: 'ok', text: t('settings.security.updated') });
      setTimeout(() => setPasswordMsg(null), 4000);
    } catch (err) {
      setPasswordMsg({
        type: 'err',
        text: err instanceof Error ? err.message : t('settings.loadError'),
      });
    } finally {
      setSavingPassword(false);
    }
  };

  const handleSavePrefs = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!serverSettings || !prefsDirty) return;
    setSavingPrefs(true);
    setPrefsMsg(null);
    try {
      const payload: Partial<AnalysisSettings> = {};
      if (citationStyle !== serverSettings.citationStyle) {
        payload.citationStyle = citationStyle;
      }
      if (Math.abs(similarityThreshold - serverSettings.similarityThreshold) > 0.001) {
        payload.similarityThreshold = similarityThreshold;
      }
      if (notifyOnComplete !== serverSettings.notifyOnComplete) {
        payload.notifyOnComplete = notifyOnComplete;
      }
      if (emailNotification !== serverSettings.emailNotification) {
        payload.emailNotification = emailNotification;
      }
      const updated = await api.updateSettings(payload);
      applyServerSettings(updated);
      setPrefsMsg({ type: 'ok', text: t('settings.prefs.saved') });
      setTimeout(() => setPrefsMsg(null), 3500);
    } catch (err) {
      setPrefsMsg({
        type: 'err',
        text: err instanceof Error ? err.message : t('settings.loadError'),
      });
    } finally {
      setSavingPrefs(false);
    }
  };

  const handleResetToSystemDefaults = async () => {
    setResettingDefaults(true);
    setPrefsMsg(null);
    try {
      const updated = await api.updateSettings({ resetToDefaults: true });
      applyServerSettings(updated);
      setPrefsMsg({ type: 'ok', text: t('settings.analysis.resetSuccess') });
      setTimeout(() => setPrefsMsg(null), 3500);
    } catch (err) {
      setPrefsMsg({
        type: 'err',
        text: err instanceof Error ? err.message : t('settings.loadError'),
      });
    } finally {
      setResettingDefaults(false);
    }
  };

  const thresholdPct = Math.max(0, Math.min(100, Math.round(((similarityThreshold - 0.2) / 0.7) * 100)));
  const sysDefaultThreshold = serverSettings?.systemDefaults?.similarityThreshold ?? 0.45;
  const sysDefaultStyle = serverSettings?.systemDefaults?.citationStyle ?? 'UNKNOWN';
  const adminNotifyAllowed = serverSettings?.adminNotifyOnComplete ?? true;
  const adminEmailAllowed = serverSettings?.adminEmailNotificationsEnabled ?? true;
  const smtpConfigured = serverSettings?.smtpConfigured ?? true;

  if (loading) {
    return (
      <div className="max-w-2xl space-y-6">
        <div className="page-header">
          <div className="h-7 w-32 rounded animate-pulse" style={{ background: 'var(--bg-card)' }} />
          <div className="h-4 w-72 rounded animate-pulse mt-2" style={{ background: 'var(--bg-card)' }} />
        </div>
        {[0, 1, 2].map((idx) => (
          <div
            key={idx}
            className="h-40 rounded-xl animate-pulse"
            style={{ background: 'var(--bg-card)', border: '1px solid var(--border-subtle)' }}
          />
        ))}
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="max-w-2xl space-y-4">
        <div className="page-header">
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('settings.title')}
          </h1>
        </div>
        <div
          className="p-4 rounded-xl flex items-center justify-between gap-3 text-xs"
          style={{
            background: 'rgba(239,68,68,0.07)',
            border: '1px solid rgba(239,68,68,0.18)',
            color: 'var(--status-hallucinated)',
          }}
        >
          <span>{loadError}</span>
          <Button size="sm" variant="secondary" onClick={loadAll}>
            {t('common.retry')}
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl space-y-0">
      {/* Header */}
      <div className="page-header">
        <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
          {t('settings.title')}
        </h1>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-muted)' }}>
          {t('settings.subtitle')}
        </p>
      </div>

      {/* ── Language Selection ── */}
      <section className="py-7 space-y-4" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
        <div className="flex items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <Globe className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
              <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
                {t('settings.language.title')}
              </h2>
            </div>
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              {t('settings.language.desc')}
            </p>
          </div>
          <div
            className="inline-flex items-center p-1 rounded-lg text-xs font-medium flex-shrink-0"
            style={{ background: 'rgba(128,128,128,0.08)', border: '1px solid var(--border-default)' }}
          >
            {(['vi', 'en'] as Language[]).map((code) => {
              const active = lang === code;
              return (
                <button
                  key={code}
                  type="button"
                  id={`settings-lang-${code}`}
                  onClick={() => setLang(code)}
                  className="px-3 py-1.5 rounded-md transition-all"
                  style={
                    active
                      ? { background: 'var(--text-primary)', color: 'var(--bg-base)' }
                      : { color: 'var(--text-muted)' }
                  }
                >
                  {code === 'vi' ? t('settings.language.vi') : t('settings.language.en')}
                </button>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Section 1: Profile ── */}
      <form
        onSubmit={handleSaveProfile}
        className="py-7 space-y-5"
        style={{ borderBottom: '1px solid var(--border-subtle)' }}
      >
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <UserIcon className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
            <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
              {t('settings.profile.title')}
            </h2>
          </div>
          {user && (
            <span
              className="text-2xs font-mono px-2 py-0.5 rounded-full"
              style={{
                background: 'rgba(128,128,128,0.08)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-secondary)',
              }}
            >
              {roleLabel(lang, user.role)}
            </span>
          )}
        </div>

        {profileMsg && (
          <div
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-lg text-xs"
            style={
              profileMsg.type === 'ok'
                ? {
                    background: 'rgba(34,197,94,0.07)',
                    border: '1px solid rgba(34,197,94,0.18)',
                    color: 'var(--status-verified)',
                  }
                : {
                    background: 'rgba(239,68,68,0.07)',
                    border: '1px solid rgba(239,68,68,0.18)',
                    color: 'var(--status-hallucinated)',
                  }
            }
          >
            {profileMsg.type === 'ok' ? (
              <Check className="w-3.5 h-3.5 shrink-0" />
            ) : (
              <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
            )}
            <span>{profileMsg.text}</span>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Input
            id="settings-name"
            label={t('settings.profile.fullName')}
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
          <Input
            id="settings-email"
            label={t('settings.profile.email')}
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <div className="sm:col-span-2">
            <Input
              id="settings-department"
              label={t('settings.profile.department')}
              type="text"
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              leftIcon={<Building className="w-3.5 h-3.5" />}
              placeholder={t('settings.profile.deptPlaceholder')}
            />
          </div>
        </div>

        <div className="flex items-center justify-between pt-1">
          <span className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
            {profileDirty ? t('settings.profile.dirty') : t('settings.profile.clean')}
          </span>
          <Button
            id="profile-save-btn"
            type="submit"
            size="sm"
            loading={savingProfile}
            disabled={!profileDirty}
            leftIcon={<Save className="w-3.5 h-3.5" />}
          >
            {t('settings.profile.saveBtn')}
          </Button>
        </div>
      </form>

      {/* ── Section 2: Security / Change Password ── */}
      <form
        onSubmit={handleChangePassword}
        className="py-7 space-y-5"
        style={{ borderBottom: '1px solid var(--border-subtle)' }}
      >
        <div className="flex items-center gap-2">
          <Lock className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
          <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
            {t('settings.security.title')}
          </h2>
        </div>

        {passwordMsg && (
          <div
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-lg text-xs"
            style={
              passwordMsg.type === 'ok'
                ? {
                    background: 'rgba(34,197,94,0.07)',
                    border: '1px solid rgba(34,197,94,0.18)',
                    color: 'var(--status-verified)',
                  }
                : {
                    background: 'rgba(239,68,68,0.07)',
                    border: '1px solid rgba(239,68,68,0.18)',
                    color: 'var(--status-hallucinated)',
                  }
            }
          >
            {passwordMsg.type === 'ok' ? (
              <Check className="w-3.5 h-3.5 shrink-0" />
            ) : (
              <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
            )}
            <span>{passwordMsg.text}</span>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2 relative">
            <Input
              id="settings-current-password"
              label={t('settings.security.currentPw')}
              type={showCurrentPw ? 'text' : 'password'}
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              placeholder={t('settings.security.currentPwPlaceholder')}
              required
            />
            <button
              type="button"
              onClick={() => setShowCurrentPw((v) => !v)}
              className="absolute right-3 top-[31px] text-xs"
              style={{ color: 'var(--text-muted)' }}
              aria-label="Toggle current password visibility"
            >
              {showCurrentPw ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
            </button>
          </div>
          <div className="relative">
            <Input
              id="settings-new-password"
              label={t('settings.security.newPw')}
              type={showNewPw ? 'text' : 'password'}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder={t('settings.security.newPwPlaceholder')}
              required
            />
            <button
              type="button"
              onClick={() => setShowNewPw((v) => !v)}
              className="absolute right-3 top-[31px] text-xs"
              style={{ color: 'var(--text-muted)' }}
              aria-label="Toggle new password visibility"
            >
              {showNewPw ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
            </button>
          </div>
          <Input
            id="settings-confirm-password"
            label={t('settings.security.confirmPw')}
            type={showNewPw ? 'text' : 'password'}
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            placeholder={t('settings.security.confirmPwPlaceholder')}
            required
          />
        </div>

        <div className="flex justify-end pt-1">
          <Button
            id="password-save-btn"
            type="submit"
            size="sm"
            variant="secondary"
            loading={savingPassword}
            disabled={!currentPassword || !newPassword || !confirmPassword}
            leftIcon={<Lock className="w-3.5 h-3.5" />}
          >
            {t('settings.security.updateBtn')}
          </Button>
        </div>
      </form>

      {/* ── Section 3 & 4: Analysis Preferences + Notifications ── */}
      <form onSubmit={handleSavePrefs} className="space-y-0">
        {prefsMsg && (
          <div
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-lg text-xs mt-6"
            style={
              prefsMsg.type === 'ok'
                ? {
                    background: 'rgba(34,197,94,0.07)',
                    border: '1px solid rgba(34,197,94,0.18)',
                    color: 'var(--status-verified)',
                  }
                : {
                    background: 'rgba(239,68,68,0.07)',
                    border: '1px solid rgba(239,68,68,0.18)',
                    color: 'var(--status-hallucinated)',
                  }
            }
          >
            {prefsMsg.type === 'ok' ? (
              <Check className="w-3.5 h-3.5 shrink-0" />
            ) : (
              <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
            )}
            <span>{prefsMsg.text}</span>
          </div>
        )}

        {/* Analysis Preferences */}
        <section className="py-7" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          <div className="flex items-center justify-between gap-3 mb-5">
            <div className="flex items-center gap-2">
              <Sliders className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
              <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
                {t('settings.analysis.title')}
              </h2>
              <span
                className="text-2xs px-1.5 py-0.5 rounded font-mono"
                style={{
                  background: hasCustomAnalysis ? 'rgba(59,130,246,0.1)' : 'rgba(128,128,128,0.08)',
                  color: hasCustomAnalysis ? '#60a5fa' : 'var(--text-xmuted)',
                }}
              >
                {hasCustomAnalysis ? t('settings.analysis.customized') : t('settings.analysis.systemDefault')}
              </span>
            </div>
            {hasCustomAnalysis && (
              <button
                type="button"
                id="reset-defaults-btn"
                onClick={handleResetToSystemDefaults}
                disabled={resettingDefaults}
                className="inline-flex items-center gap-1.5 text-2xs font-medium px-2.5 py-1 rounded-md transition-opacity hover:opacity-80 disabled:opacity-50"
                style={{
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-secondary)',
                }}
              >
                <RotateCcw className="w-3 h-3" />
                {resettingDefaults ? t('settings.analysis.resetting') : t('settings.analysis.resetBtn')}
              </button>
            )}
          </div>

          {/* Citation style */}
          <div className="mb-6">
            <div className="flex items-center justify-between mb-3">
              <label className="block text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('settings.analysis.styleLabel')}
              </label>
              <span className="text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
                {t('settings.analysis.sysDefaultPrefix')}{' '}
                {sysDefaultStyle === 'UNKNOWN' ? t('settings.analysis.style.auto') : sysDefaultStyle}
              </span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              {styleOptions.map((opt) => {
                const selected = citationStyle === opt.value;
                return (
                  <label
                    key={opt.value}
                    className="flex items-start gap-2.5 px-3.5 py-3 rounded-lg border cursor-pointer transition-all"
                    style={{
                      background: selected ? 'rgba(128,128,128,0.1)' : 'rgba(128,128,128,0.03)',
                      border: `1px solid ${selected ? 'var(--border-strong)' : 'var(--border-subtle)'}`,
                      color: selected ? 'var(--text-primary)' : 'var(--text-muted)',
                    }}
                  >
                    <input
                      type="radio"
                      name="citationStyle"
                      checked={selected}
                      onChange={() => setCitationStyle(opt.value)}
                      className="sr-only"
                    />
                    <div
                      className="w-3.5 h-3.5 rounded-full border flex items-center justify-center mt-0.5 flex-shrink-0"
                      style={{
                        borderColor: selected ? 'var(--text-primary)' : 'var(--text-xmuted)',
                      }}
                    >
                      {selected && (
                        <div className="w-1.5 h-1.5 rounded-full" style={{ background: 'var(--text-primary)' }} />
                      )}
                    </div>
                    <div className="min-w-0">
                      <span className="text-xs font-medium block">{opt.label}</span>
                      <span className="text-2xs block mt-0.5 leading-snug" style={{ color: 'var(--text-xmuted)' }}>
                        {opt.hint}
                      </span>
                    </div>
                  </label>
                );
              })}
            </div>
          </div>

          {/* Similarity threshold */}
          <div className="space-y-3 pt-5" style={{ borderTop: '1px solid var(--border-subtle)' }}>
            <div className="flex items-center justify-between">
              <label htmlFor="threshold-range" className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('settings.analysis.thresholdLabel')}
              </label>
              <div className="flex items-center gap-2">
                <span className="text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
                  {t('settings.analysis.defaultTag', { val: sysDefaultThreshold.toFixed(2) })}
                </span>
                <span
                  className="font-mono text-xs font-semibold px-2 py-0.5 rounded"
                  style={{
                    background: 'rgba(128,128,128,0.1)',
                    border: '1px solid var(--border-subtle)',
                    color: 'var(--text-primary)',
                  }}
                >
                  {similarityThreshold.toFixed(2)}
                </span>
              </div>
            </div>

            <input
              id="threshold-range"
              type="range"
              min="0.20"
              max="0.90"
              step="0.01"
              value={similarityThreshold}
              onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
              className="w-full h-1 rounded-full appearance-none cursor-pointer"
              style={{
                background: `linear-gradient(to right, var(--text-secondary) ${thresholdPct}%, var(--border-subtle) ${thresholdPct}%)`,
                accentColor: 'var(--text-primary)',
              }}
            />

            <div className="flex justify-between text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
              <span>{t('settings.analysis.lenient')}</span>
              <span style={{ color: 'var(--text-muted)' }}>
                {t('settings.analysis.sysDefaultTick', { val: sysDefaultThreshold.toFixed(2) })}
              </span>
              <span>{t('settings.analysis.strict')}</span>
            </div>

            <div
              className="flex items-start gap-2 px-3 py-2.5 rounded-lg text-2xs leading-relaxed"
              style={{
                background: 'rgba(128,128,128,0.04)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-muted)',
              }}
            >
              <Info className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" style={{ color: 'var(--text-xmuted)' }} />
              <span>{t('settings.analysis.thresholdNote')}</span>
            </div>
          </div>
        </section>

        {/* Notifications */}
        <section className="py-7" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          <div className="flex items-center gap-2 mb-5">
            <Bell className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
            <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
              {t('settings.notif.title')}
            </h2>
          </div>

          <div className="space-y-0">
            <div className="py-4 flex items-center justify-between gap-4">
              <div>
                <p className="text-xs font-medium" style={{ color: 'var(--text-primary)' }}>
                  {t('settings.notif.inAppLabel')}
                </p>
                <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                  {t('settings.notif.inAppDesc')}
                </p>
                {!adminNotifyAllowed && (
                  <p className="text-2xs mt-1" style={{ color: 'var(--status-suspicious)' }}>
                    {t('settings.notif.adminDisabledInApp')}
                  </p>
                )}
              </div>
              <Toggle
                id="notify-complete"
                checked={notifyOnComplete}
                onChange={setNotifyOnComplete}
                disabled={!adminNotifyAllowed}
              />
            </div>

            <div
              className="py-4 flex items-center justify-between gap-4"
              style={{ borderTop: '1px solid var(--border-subtle)' }}
            >
              <div>
                <p className="text-xs font-medium" style={{ color: 'var(--text-primary)' }}>
                  {t('settings.notif.emailLabel')}
                </p>
                <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                  {t('settings.notif.emailDesc', { email: email || user?.email || '' })}
                </p>
                {!adminEmailAllowed ? (
                  <p className="text-2xs mt-1" style={{ color: 'var(--status-suspicious)' }}>
                    {t('settings.notif.adminDisabledEmail')}
                  </p>
                ) : !smtpConfigured ? (
                  <p className="text-2xs mt-1" style={{ color: 'var(--status-suspicious)' }}>
                    {t('settings.notif.smtpNotConfigured')}
                  </p>
                ) : null}
              </div>
              <Toggle
                id="notify-email"
                checked={emailNotification}
                onChange={setEmailNotification}
                disabled={!adminEmailAllowed}
              />
            </div>
          </div>
        </section>

        {/* Save preferences button */}
        <div className="pt-6 flex items-center justify-between gap-3">
          <span className="text-2xs" style={{ color: prefsDirty ? 'var(--status-suspicious)' : 'var(--text-xmuted)' }}>
            {prefsDirty ? t('settings.prefs.dirty') : t('settings.prefs.clean')}
          </span>
          <Button
            id="settings-save-btn"
            type="submit"
            loading={savingPrefs}
            disabled={!prefsDirty}
            leftIcon={<Save className="w-3.5 h-3.5" />}
          >
            {t('settings.prefs.saveBtn')}
          </Button>
        </div>
      </form>
    </div>
  );
};
