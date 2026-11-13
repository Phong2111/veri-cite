import React, { useEffect, useState } from 'react';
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
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { SystemSettings } from '../../types/admin';
import { RefreshControl } from '../../components/ui/RefreshControl';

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

  const dirty = !!settings && JSON.stringify(settings) !== saved;

  const load = async (force = false) => {
    if (dirty && !force && !window.confirm('Discard unsaved changes and reload from server?')) return;
    setRefreshing(true);
    try {
      const s = await adminApi.getSettings();
      setSettings(s);
      setSaved(JSON.stringify(s));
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

  const triggerToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const handleSaveAll = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settings) return;
    setSaving(true);
    setSaveError(null);
    try {
      const updated = await adminApi.updateSettings(settings);
      setSettings(updated);
      setSaved(JSON.stringify(updated));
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
                value={settings.uploadPolicy.maxFileSizeMB}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    uploadPolicy: { ...settings.uploadPolicy, maxFileSizeMB: Number(e.target.value) },
                  })
                }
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
                {['.pdf'].map((ext) => {
                  const checked = settings.uploadPolicy.allowedFormats.includes(ext);
                  return (
                    <label key={ext} className="flex items-center gap-1.5 cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={checked}
                        onChange={() => {
                          const current = settings.uploadPolicy.allowedFormats;
                          const next = checked ? current.filter((x) => x !== ext) : [...current, ext];
                          setSettings({
                            ...settings,
                            uploadPolicy: { ...settings.uploadPolicy, allowedFormats: next },
                          });
                        }}
                        className="rounded accent-amber-500"
                      />
                      <span className="font-mono text-2xs uppercase text-zinc-300">{ext}</span>
                    </label>
                  );
                })}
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
                min={15}
                max={10080}
                value={settings.security.jwtExpireMinutes}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    security: {
                      ...settings.security,
                      jwtExpireMinutes: Number(e.target.value),
                    },
                  })
                }
                className="w-full px-3 py-2 rounded-lg outline-none font-mono text-xs"
                style={{
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-primary)',
                }}
              />
              <span className="text-3xs text-zinc-500 block">Default 1440 minutes (24 hours)</span>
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
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                Semantic Scholar API Key
              </label>
              <div className="relative">
                <input
                  type={showApiKey ? 'text' : 'password'}
                  value={settings.integrations.semanticScholarApiKey}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      integrations: {
                        ...settings.integrations,
                        semanticScholarApiKey: e.target.value,
                      },
                    })
                  }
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
              <span className="text-3xs text-zinc-500 block">Leave the masked value unchanged to keep the stored key</span>
            </div>

            <div className="space-y-1.5">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                CORE Academic API Key (Optional)
              </label>
              <div className="relative">
                <input
                  type={showCoreKey ? 'text' : 'password'}
                  value={settings.integrations.coreApiKey ?? ''}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      integrations: {
                        ...settings.integrations,
                        coreApiKey: e.target.value,
                      },
                    })
                  }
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
              <span className="text-3xs text-zinc-500 block">Enables CORE Open Access repository lookup when configured</span>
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
