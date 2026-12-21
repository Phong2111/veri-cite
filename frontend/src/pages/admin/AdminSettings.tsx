import React, { useEffect, useRef, useState } from 'react';
import {
  UploadCloud,
  Sliders,
  Bell,
  Shield,
  Key,
  Eye,
  EyeOff,
  Save,
  Check,
  Trash2,
  RefreshCw,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { subscribeAdminEvents } from '../../services/adminEvents';
import { IntegrationKeySource, SystemSettings } from '../../types/admin';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { useLanguage } from '../../contexts/LanguageContext';

const KeySourceBadge: React.FC<{ source?: IntegrationKeySource; pendingClear?: boolean }> = ({
  source,
  pendingClear,
}) => {
  const { t } = useLanguage();
  if (pendingClear) {
    return (
      <span
        className="text-3xs font-mono px-1.5 py-0.5 rounded"
        style={{
          background: 'var(--status-suspicious-bg)',
          color: 'var(--status-suspicious)',
          border: '1px solid var(--status-suspicious-border)',
        }}
      >
        {t('admin.settings.keySource.clearing')}
      </span>
    );
  }
  if (source === 'database') {
    return (
      <span
        className="text-3xs font-mono px-1.5 py-0.5 rounded"
        style={{
          background: 'var(--status-verified-bg)',
          color: 'var(--status-verified)',
          border: '1px solid var(--status-verified-border)',
        }}
      >
        {t('admin.settings.keySource.db')}
      </span>
    );
  }
  if (source === 'env') {
    return (
      <span
        className="text-3xs font-mono px-1.5 py-0.5 rounded"
        style={{
          background: 'rgba(59,130,246,0.1)',
          color: '#60a5fa',
          border: '1px solid rgba(59,130,246,0.24)',
        }}
      >
        {t('admin.settings.keySource.env')}
      </span>
    );
  }
  return (
    <span
      className="text-3xs font-mono px-1.5 py-0.5 rounded"
      style={{
        background: 'rgba(128,128,128,0.08)',
        color: 'var(--text-xmuted)',
        border: '1px solid var(--border-subtle)',
      }}
    >
      {t('admin.settings.keySource.none')}
    </span>
  );
};

export const AdminSettings: React.FC = () => {
  const { t } = useLanguage();
  const [settings, setSettings] = useState<SystemSettings | null>(null);
  const [saved, setSaved] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [showApiKey, setShowApiKey] = useState(false);
  const [showCoreKey, setShowCoreKey] = useState(false);
  const [clearS2Key, setClearS2Key] = useState(false);
  const [clearCoreKey, setClearCoreKey] = useState(false);
  const [remoteChanged, setRemoteChanged] = useState(false);

  const dirty = !!settings && (JSON.stringify(settings) !== saved || clearS2Key || clearCoreKey);
  const dirtyRef = useRef(dirty);
  dirtyRef.current = dirty;

  const load = async (force = false) => {
    if (dirtyRef.current && !force && !window.confirm(t('admin.settings.discardConfirm'))) return;
    setRefreshing(true);
    try {
      const s = await adminApi.getSettings();
      setSettings(s);
      setSaved(JSON.stringify(s));
      setClearS2Key(false);
      setClearCoreKey(false);
      setRemoteChanged(false);
      setLoadError(null);
      setLastUpdated(new Date());
    } catch (err) {
      setLoadError(err instanceof Error ? err.message : t('admin.settings.loadError'));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    load(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Real-time push (SSE): reload silently when clean, or show banner when dirty
  useEffect(() => {
    let debounce: ReturnType<typeof setTimeout> | undefined;
    const unsub = subscribeAdminEvents((topics) => {
      if (!topics.includes('settings')) return;
      if (debounce) clearTimeout(debounce);
      debounce = setTimeout(() => {
        if (dirtyRef.current) {
          setRemoteChanged(true);
        } else {
          load(true);
        }
      }, 300);
    });
    return () => {
      if (debounce) clearTimeout(debounce);
      unsub();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const triggerToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const handleSaveAll = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settings) return;

    const maxMb = Number(settings.uploadPolicy.maxFileSizeMB);
    if (!Number.isInteger(maxMb) || maxMb < 1 || maxMb > 200) {
      setSaveError(t('admin.settings.errMaxSize'));
      return;
    }
    const jwtMin = Number(settings.security.jwtExpireMinutes);
    if (!Number.isInteger(jwtMin) || jwtMin < 5 || jwtMin > 43200) {
      setSaveError(t('admin.settings.errJwt'));
      return;
    }

    setSaving(true);
    setSaveError(null);
    try {
      const payload: Partial<SystemSettings> = {
        ...settings,
        uploadPolicy: {
          maxFileSizeMB: maxMb,
          allowedFormats: Array.from(new Set([...settings.uploadPolicy.allowedFormats, '.pdf'])),
        },
        security: {
          ...settings.security,
          jwtExpireMinutes: jwtMin,
        },
        integrations: {
          ...settings.integrations,
          ...(clearS2Key ? { semanticScholarApiKey: '', clearSemanticScholarApiKey: true } : {}),
          ...(clearCoreKey ? { coreApiKey: '', clearCoreApiKey: true } : {}),
        },
      };
      const updated = await adminApi.updateSettings(payload);
      setSettings(updated);
      setSaved(JSON.stringify(updated));
      setClearS2Key(false);
      setClearCoreKey(false);
      setRemoteChanged(false);
      setLastUpdated(new Date());
      triggerToast(t('admin.settings.savedToast'));
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : t('admin.settings.saveError'));
    } finally {
      setSaving(false);
    }
  };

  if (loading && !settings) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] gap-3">
        <div
          className="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
          style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
        />
        <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
          {t('admin.settings.loading')}
        </p>
      </div>
    );
  }

  if (!settings) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] gap-3">
        <p className="text-xs" style={{ color: 'var(--status-hallucinated)' }}>{loadError}</p>
        <RefreshControl refreshing={refreshing} lastUpdated={lastUpdated} onRefresh={() => load(true)} error={loadError} />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Toast Alert */}
      {toastMessage && (
        <div
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-medium border shadow-sm animate-in fade-in"
          style={{
            background: 'var(--status-verified-bg)',
            borderColor: 'var(--status-verified-border)',
            color: 'var(--status-verified)',
          }}
        >
          <Check className="w-4 h-4 shrink-0" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.settings.title')}
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            {t('admin.settings.subtitle')}
          </p>
        </div>

        <div className="flex items-center gap-3 flex-wrap">
          {dirty && (
            <span className="text-2xs font-medium" style={{ color: 'var(--status-suspicious)' }}>
              {t('admin.settings.unsaved')}
            </span>
          )}
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={() => load()}
            error={loadError}
          />
          <button
            type="button"
            onClick={handleSaveAll}
            disabled={saving || !dirty}
            className="px-4 py-2 rounded-lg text-xs font-semibold flex items-center gap-2 transition-all shadow-sm hover:opacity-95"
            style={{
              background: 'var(--admin-accent)',
              color: '#000',
              opacity: saving || !dirty ? 0.6 : 1,
            }}
          >
            <Save className="w-4 h-4" />
            {saving ? t('admin.settings.savingAll') : t('admin.settings.saveAll')}
          </button>
        </div>
      </div>

      {remoteChanged && (
        <div
          className="flex items-center justify-between gap-3 px-4 py-2.5 rounded-xl text-xs border"
          style={{
            background: 'var(--status-suspicious-bg)',
            borderColor: 'var(--status-suspicious-border)',
            color: 'var(--status-suspicious)',
          }}
        >
          <span>{t('admin.settings.remoteBanner')}</span>
          <button
            type="button"
            onClick={() => load(true)}
            className="inline-flex items-center gap-1 font-semibold underline shrink-0"
          >
            <RefreshCw className="w-3 h-3" /> {t('admin.settings.reloadLatest')}
          </button>
        </div>
      )}

      {saveError && (
        <div
          className="px-4 py-2.5 rounded-xl text-xs border"
          style={{
            background: 'var(--status-hallucinated-bg)',
            borderColor: 'var(--status-hallucinated-border)',
            color: 'var(--status-hallucinated)',
          }}
        >
          {saveError}
        </div>
      )}

      <form onSubmit={handleSaveAll} className="space-y-6">
        {/* Section 1: Upload Policy */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center gap-2 pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
            <UploadCloud className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {t('admin.settings.sec1')}
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.settings.maxSize')}
              </label>
              <input
                type="number"
                min={1}
                max={200}
                value={Number.isFinite(settings.uploadPolicy.maxFileSizeMB) ? settings.uploadPolicy.maxFileSizeMB : ''}
                onChange={(e) => {
                  const parsed = e.target.value === '' ? NaN : parseInt(e.target.value, 10);
                  setSettings({
                    ...settings,
                    uploadPolicy: { ...settings.uploadPolicy, maxFileSizeMB: parsed },
                  });
                }}
                className="w-full px-3 py-2 rounded-lg outline-none font-mono text-xs"
                style={{
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-primary)',
                }}
              />
              <span className="text-3xs block" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.maxSizeHint')}</span>
            </div>

            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.settings.allowedFormats')}
              </label>
              <div className="flex items-center gap-3 pt-2">
                <label className="flex items-center gap-1.5 select-none opacity-85 cursor-not-allowed">
                  <input
                    type="checkbox"
                    checked
                    disabled
                    className="rounded accent-amber-500"
                  />
                  <span className="font-mono text-2xs uppercase" style={{ color: 'var(--text-primary)' }}>.pdf</span>
                  <span className="text-3xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.settings.pdfRequired')}
                  </span>
                </label>
              </div>
            </div>
          </div>
        </div>

        {/* Section 2: Analysis Thresholds */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center gap-2 pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
            <Sliders className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {t('admin.settings.sec2')}
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.settings.simThreshold')}
                </label>
                <span className="font-mono font-bold" style={{ color: 'var(--admin-accent-text)' }}>
                  {(settings.analysisDefaults.similarityThreshold * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min={0.2}
                max={0.9}
                step={0.01}
                value={settings.analysisDefaults.similarityThreshold}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    analysisDefaults: {
                      ...settings.analysisDefaults,
                      similarityThreshold: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full accent-amber-500"
              />
              <span className="text-3xs block" style={{ color: 'var(--text-muted)' }}>
                {t('admin.settings.simThresholdHint')}
              </span>
            </div>

            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.settings.defaultStyle')}
              </label>
              <select
                value={settings.analysisDefaults.citationStyle}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    analysisDefaults: {
                      ...settings.analysisDefaults,
                      citationStyle: e.target.value as any,
                    },
                  })
                }
                className="w-full px-3 py-2 rounded-lg outline-none text-xs"
                style={{
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-primary)',
                }}
              >
                <option value="UNKNOWN">{t('admin.settings.styleAuto')}</option>
                <option value="APA">{t('admin.settings.styleApa')}</option>
                <option value="IEEE">{t('admin.settings.styleIeee')}</option>
              </select>
              <span className="text-3xs block" style={{ color: 'var(--text-muted)' }}>
                {t('admin.settings.defaultStyleHint')}
              </span>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.settings.multiThreshold')}
                </label>
                <span className="font-mono font-bold" style={{ color: 'var(--admin-accent-text)' }}>
                  {((settings.analysisDefaults.multilingualSimilarityThreshold ?? 0.42) * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min={0.2}
                max={0.9}
                step={0.01}
                value={settings.analysisDefaults.multilingualSimilarityThreshold ?? 0.42}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    analysisDefaults: {
                      ...settings.analysisDefaults,
                      multilingualSimilarityThreshold: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full accent-amber-500"
              />
              <span className="text-3xs block" style={{ color: 'var(--text-muted)' }}>
                {t('admin.settings.multiThresholdHint')}
              </span>
            </div>

            <div className="space-y-1.5 flex flex-col justify-center">
              <label
                className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors"
                style={{ background: 'var(--bg-elevated)' }}
              >
                <div className="pr-3">
                  <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                    {t('admin.settings.multiNli')}
                  </p>
                  <p className="text-3xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.settings.multiNliHint')}
                  </p>
                </div>
                <input
                  type="checkbox"
                  checked={settings.analysisDefaults.multilingualNliEnabled ?? false}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      analysisDefaults: {
                        ...settings.analysisDefaults,
                        multilingualNliEnabled: e.target.checked,
                      },
                    })
                  }
                  className="w-4 h-4 rounded accent-amber-500 shrink-0"
                />
              </label>
            </div>
          </div>
        </div>

        {/* Section 3: Notification System */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center gap-2 pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
            <Bell className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {t('admin.settings.sec3')}
            </h2>
          </div>

          <div className="space-y-3 text-xs">
            <label className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors" style={{ background: 'var(--bg-elevated)' }}>
              <div>
                <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                  {t('admin.settings.emailNotif')}
                </p>
                <p className="text-3xs" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.emailNotifHint')}</p>
                {!settings.smtpConfigured && (
                  <p className="text-3xs mt-0.5" style={{ color: 'var(--status-suspicious)' }}>
                    {t('admin.settings.smtpMissing')}
                  </p>
                )}
              </div>
              <input
                type="checkbox"
                checked={settings.notifications.emailNotificationsEnabled}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    notifications: {
                      ...settings.notifications,
                      emailNotificationsEnabled: e.target.checked,
                    },
                  })
                }
                className="w-4 h-4 rounded accent-amber-500"
              />
            </label>

            <label className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors" style={{ background: 'var(--bg-elevated)' }}>
              <div>
                <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                  {t('admin.settings.inAppNotif')}
                </p>
                <p className="text-3xs" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.inAppNotifHint')}</p>
              </div>
              <input
                type="checkbox"
                checked={settings.notifications.notifyOnComplete}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    notifications: {
                      ...settings.notifications,
                      notifyOnComplete: e.target.checked,
                    },
                  })
                }
                className="w-4 h-4 rounded accent-amber-500"
              />
            </label>
          </div>
        </div>

        {/* Section 4: Security & Access */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center gap-2 pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
            <Shield className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {t('admin.settings.sec4')}
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.settings.jwtMinutes')}
              </label>
              <input
                type="number"
                min={5}
                max={43200}
                value={Number.isFinite(settings.security.jwtExpireMinutes) ? settings.security.jwtExpireMinutes : ''}
                onChange={(e) => {
                  const parsed = e.target.value === '' ? NaN : parseInt(e.target.value, 10);
                  setSettings({
                    ...settings,
                    security: {
                      ...settings.security,
                      jwtExpireMinutes: parsed,
                    },
                  });
                }}
                className="w-full px-3 py-2 rounded-lg outline-none font-mono text-xs"
                style={{
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-primary)',
                }}
              />
              <span className="text-3xs block" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.jwtHint')}</span>
            </div>

            <div className="space-y-1.5 flex flex-col justify-center">
              <label className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors" style={{ background: 'var(--bg-elevated)' }}>
                <div>
                  <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                    {t('admin.settings.publicReg')}
                  </p>
                  <p className="text-3xs" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.publicRegHint')}</p>
                </div>
                <input
                  type="checkbox"
                  checked={settings.security.allowPublicRegistration}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      security: {
                        ...settings.security,
                        allowPublicRegistration: e.target.checked,
                      },
                    })
                  }
                  className="w-4 h-4 rounded accent-amber-500"
                />
              </label>
            </div>
          </div>
        </div>

        {/* Section 5: API Integrations */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center gap-2 pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
            <Key className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {t('admin.settings.sec5')}
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.settings.openAlexMailto')}
              </label>
              <input
                type="email"
                value={settings.integrations.openAlexMailto}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    integrations: {
                      ...settings.integrations,
                      openAlexMailto: e.target.value,
                    },
                  })
                }
                placeholder="admin@university.edu"
                className="w-full px-3 py-2 rounded-lg outline-none font-mono text-xs"
                style={{
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-primary)',
                }}
              />
              <span className="text-3xs block" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.openAlexHint')}</span>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.settings.s2Key')}
                </label>
                <KeySourceBadge source={settings.semanticScholarKeySource} pendingClear={clearS2Key} />
              </div>
              <div className="relative">
                <input
                  type={showApiKey ? 'text' : 'password'}
                  value={settings.integrations.semanticScholarApiKey}
                  onChange={(e) => {
                    setClearS2Key(false);
                    setSettings({
                      ...settings,
                      integrations: {
                        ...settings.integrations,
                        semanticScholarApiKey: e.target.value,
                      },
                    });
                  }}
                  placeholder="sec_..."
                  className="w-full pl-3 pr-10 py-2 rounded-lg outline-none font-mono text-xs"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                />
                <button
                  type="button"
                  onClick={() => setShowApiKey(!showApiKey)}
                  className="absolute right-2.5 top-2.5 hover:opacity-80"
                  style={{ color: 'var(--text-muted)' }}
                >
                  {showApiKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <div className="flex items-center justify-between gap-2">
                <span className="text-3xs" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.s2Hint')}</span>
                {settings.semanticScholarKeySource === 'database' && !clearS2Key && (
                  <button
                    type="button"
                    onClick={() => {
                      setClearS2Key(true);
                      setSettings({
                        ...settings,
                        integrations: { ...settings.integrations, semanticScholarApiKey: '' },
                      });
                    }}
                    className="inline-flex items-center gap-1 text-3xs font-medium shrink-0 hover:underline"
                    style={{ color: 'var(--status-hallucinated)' }}
                  >
                    <Trash2 className="w-3 h-3" /> {t('admin.settings.clearKey')}
                  </button>
                )}
              </div>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.settings.coreKey')}
                </label>
                <KeySourceBadge source={settings.coreKeySource} pendingClear={clearCoreKey} />
              </div>
              <div className="relative">
                <input
                  type={showCoreKey ? 'text' : 'password'}
                  value={settings.integrations.coreApiKey ?? ''}
                  onChange={(e) => {
                    setClearCoreKey(false);
                    setSettings({
                      ...settings,
                      integrations: {
                        ...settings.integrations,
                        coreApiKey: e.target.value,
                      },
                    });
                  }}
                  placeholder={t('admin.settings.corePlaceholder')}
                  className="w-full pl-3 pr-10 py-2 rounded-lg outline-none font-mono text-xs"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                />
                <button
                  type="button"
                  onClick={() => setShowCoreKey(!showCoreKey)}
                  className="absolute right-2.5 top-2.5 hover:opacity-80"
                  style={{ color: 'var(--text-muted)' }}
                >
                  {showCoreKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <div className="flex items-center justify-between gap-2">
                <span className="text-3xs" style={{ color: 'var(--text-muted)' }}>{t('admin.settings.coreHint')}</span>
                {settings.coreKeySource === 'database' && !clearCoreKey && (
                  <button
                    type="button"
                    onClick={() => {
                      setClearCoreKey(true);
                      setSettings({
                        ...settings,
                        integrations: { ...settings.integrations, coreApiKey: '' },
                      });
                    }}
                    className="inline-flex items-center gap-1 text-3xs font-medium shrink-0 hover:underline"
                    style={{ color: 'var(--status-hallucinated)' }}
                  >
                    <Trash2 className="w-3 h-3" /> {t('admin.settings.clearKey')}
                  </button>
                )}
              </div>
            </div>

            <div className="space-y-2 sm:col-span-2 pt-2">
              <label
                className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors"
                style={{ background: 'var(--bg-elevated)' }}
              >
                <div className="pr-3">
                  <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                    {t('admin.settings.vnLocal')}
                  </p>
                  <p className="text-3xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.settings.vnLocalHint')}
                  </p>
                </div>
                <input
                  type="checkbox"
                  checked={settings.integrations.vnLocalEnabled ?? true}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      integrations: {
                        ...settings.integrations,
                        vnLocalEnabled: e.target.checked,
                      },
                    })
                  }
                  className="w-4 h-4 rounded accent-amber-500 shrink-0"
                />
              </label>

              <label
                className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors"
                style={{ background: 'var(--bg-elevated)' }}
              >
                <div className="pr-3">
                  <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                    {t('admin.settings.doaj')}
                  </p>
                  <p className="text-3xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.settings.doajHint')}
                  </p>
                </div>
                <input
                  type="checkbox"
                  checked={settings.integrations.doajEnabled ?? true}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      integrations: {
                        ...settings.integrations,
                        doajEnabled: e.target.checked,
                      },
                    })
                  }
                  className="w-4 h-4 rounded accent-amber-500 shrink-0"
                />
              </label>
            </div>
          </div>
        </div>
      </form>
    </div>
  );
};

export default AdminSettings;
