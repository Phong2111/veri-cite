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

const KeySourceBadge: React.FC<{ source?: IntegrationKeySource; pendingClear?: boolean }> = ({
  source,
  pendingClear,
}) => {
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
        Will clear on save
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
        Saved in DB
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
        From server .env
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
      Not configured
    </span>
  );
};

export const AdminSettings: React.FC = () => {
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
    if (dirtyRef.current && !force && !window.confirm('Discard unsaved changes and reload from server?')) return;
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
      setLoadError(err instanceof Error ? err.message : 'Failed to load settings');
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
      setSaveError('Maximum file size must be a whole number between 1 and 200 MB.');
      return;
    }
    const jwtMin = Number(settings.security.jwtExpireMinutes);
    if (!Number.isInteger(jwtMin) || jwtMin < 5 || jwtMin > 43200) {
      setSaveError('JWT session lifespan must be a whole number between 5 and 43200 minutes.');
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
      triggerToast('System settings have been successfully updated.');
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : 'Failed to update system settings');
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
          Loading system configuration…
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
            System Settings & Policies
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            Configure global file upload quotas, verification algorithm thresholds, security rules, and external API keys.
          </p>
        </div>

        <div className="flex items-center gap-3 flex-wrap">
          {dirty && (
            <span className="text-2xs font-medium" style={{ color: 'var(--status-suspicious)' }}>
              ● Unsaved changes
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
            {saving ? 'Saving changes…' : 'Save All Settings'}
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
          <span>System settings were updated in another session while you have unsaved edits.</span>
          <button
            type="button"
            onClick={() => load(true)}
            className="inline-flex items-center gap-1 font-semibold underline shrink-0"
          >
            <RefreshCw className="w-3 h-3" /> Reload latest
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
              Document Upload Policy
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                Maximum File Size (MB)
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
              <span className="text-3xs text-zinc-500 block">Recommended between 10MB and 50MB</span>
            </div>

            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                Allowed File Formats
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
                    (Required by citation pipeline)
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
              Analysis & Scoring Thresholds
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  Similarity Match Threshold
                </label>
                <span className="font-mono text-amber-400 font-bold">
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
              <span className="text-3xs text-zinc-500 block">
                Applied immediately to the pipeline (range 20%–90%). Citations whose similarity falls below this are flagged as SUSPICIOUS or HALLUCINATED.
              </span>
            </div>

            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                Default Citation Style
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
                <option value="UNKNOWN">Auto-detect Style</option>
                <option value="APA">Fallback to APA 7th Edition</option>
                <option value="IEEE">Fallback to IEEE Reference Standard</option>
              </select>
              <span className="text-3xs text-zinc-500 block">
                Used when the style of a document cannot be detected automatically.
              </span>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  Multilingual / Vietnamese Threshold
                </label>
                <span className="font-mono text-amber-400 font-bold">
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
              <span className="text-3xs text-zinc-500 block">
                Cosine support floor for Vietnamese / bilingual essays using paraphrase-multilingual-MiniLM-L12-v2 (default 42%).
              </span>
            </div>

            <div className="space-y-1.5 flex flex-col justify-center">
              <label
                className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors"
                style={{ background: 'var(--bg-elevated)' }}
              >
                <div className="pr-3">
                  <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                    Multilingual NLI Verification
                  </p>
                  <p className="text-3xs text-zinc-400">
                    Run mDeBERTa XNLI on Vietnamese/non-English gray-zone claims (uses additional RAM/CPU; when off, skips English-only NLI safely)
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
              Notifications & Alerts
            </h2>
          </div>

          <div className="space-y-3 text-xs">
            <label className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors" style={{ background: 'var(--bg-elevated)' }}>
              <div>
                <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                  Email Notifications System
                </p>
                <p className="text-3xs text-zinc-400">Email users when their analysis finishes or fails</p>
                {!settings.smtpConfigured && (
                  <p className="text-3xs mt-0.5" style={{ color: 'var(--status-suspicious)' }}>
                    SMTP is not configured on the server (SMTP_HOST) – in-app notifications only.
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
                  Notify Users upon Analysis Completion
                </p>
                <p className="text-3xs text-zinc-400">Send an instant notification when a submitted thesis or paper finish verification</p>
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
              Security & Authentication
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                JWT Session Lifespan (Minutes)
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
              <span className="text-3xs text-zinc-500 block">Valid range: 5–43200 minutes (default 1440 = 24 hours)</span>
            </div>

            <div className="space-y-1.5 flex flex-col justify-center">
              <label className="flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors" style={{ background: 'var(--bg-elevated)' }}>
                <div>
                  <p className="font-medium" style={{ color: 'var(--text-primary)' }}>
                    Public Self-Registration
                  </p>
                  <p className="text-3xs text-zinc-400">Allow students & researchers to register without admin invitation</p>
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
              External API Credentials & Integrations
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                OpenAlex Mailto Identifier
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
              <span className="text-3xs text-zinc-500 block">Enables high-rate-limit polite pool access for OpenAlex</span>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  Semantic Scholar API Key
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
                  className="absolute right-2.5 top-2.5 text-zinc-400 hover:text-zinc-200"
                >
                  {showApiKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <div className="flex items-center justify-between gap-2">
                <span className="text-3xs text-zinc-500">Leave the masked value unchanged to keep the stored key</span>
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
                    <Trash2 className="w-3 h-3" /> Clear stored key
                  </button>
                )}
              </div>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                  CORE Academic API Key (Optional)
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
                  placeholder="Optional CORE v3 Bearer API key"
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
                  className="absolute right-2.5 top-2.5 text-zinc-400 hover:text-zinc-200"
                >
                  {showCoreKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <div className="flex items-center justify-between gap-2">
                <span className="text-3xs text-zinc-500">Enables CORE Open Access repository lookup when configured</span>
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
                    <Trash2 className="w-3 h-3" /> Clear stored key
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
                    Vietnamese Local OAI-PMH Index (VJOL & National Repos)
                  </p>
                  <p className="text-3xs text-zinc-400">
                    Prioritize fast local SQLite FTS5 lookup over harvested VJOL / university OAI-PMH metadata for Vietnamese & DOI citations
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
                    DOAJ Open Access API (Keyless)
                  </p>
                  <p className="text-3xs text-zinc-400">
                    Query Directory of Open Access Journals for Vietnamese & international open-access journals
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
