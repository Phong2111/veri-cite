import React, { useState, useEffect } from 'react';
import { User as UserIcon, Sliders, Bell, Check, Info, Save } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';
import { mockCurrentUser } from '../mocks/mockData';
import { CitationStyle } from '../types';

interface ToggleProps { checked: boolean; onChange: (val: boolean) => void; id: string; }
const Toggle: React.FC<ToggleProps> = ({ checked, onChange, id }) => (
  <button
    id={id}
    type="button"
    onClick={() => onChange(!checked)}
    className="relative w-10 h-[22px] rounded-full transition-all duration-200 flex-shrink-0"
    style={{
      background: checked ? 'rgba(250,250,250,0.85)' : 'rgba(255,255,255,0.08)',
      border: `1px solid ${checked ? 'rgba(255,255,255,0.4)' : 'var(--border-default)'}`,
    }}
    aria-checked={checked}
    role="switch"
  >
    <span
      className={`absolute top-0.5 w-4 h-4 rounded-full transition-all duration-200 shadow-sm`}
      style={{
        left: checked ? 'calc(100% - 18px)' : '2px',
        background: checked ? 'var(--bg-base)' : 'var(--text-muted)',
      }}
    />
  </button>
);

export const Settings: React.FC = () => {
  const [name, setName] = useState(mockCurrentUser.name);
  const [email, setEmail] = useState(mockCurrentUser.email);
  const [citationStyle, setCitationStyle] = useState<CitationStyle>('APA');
  const [similarityThreshold, setSimilarityThreshold] = useState<number>(0.50);
  const [notifyOnComplete, setNotifyOnComplete] = useState<boolean>(true);
  const [emailNotification, setEmailNotification] = useState<boolean>(false);
  const [savedSuccess, setSavedSuccess] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    api.getCurrentUser()
      .then((u) => {
        setName(u.name);
        setEmail(u.email);
      })
      .catch(() => {});
    api.getSettings().then((s) => {
      setCitationStyle(s.citationStyle);
      setSimilarityThreshold(s.similarityThreshold);
      setNotifyOnComplete(s.notifyOnComplete);
      setEmailNotification(s.emailNotification);
    });
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setSavedSuccess(false);
    try {
      await api.updateSettings({ citationStyle, similarityThreshold, notifyOnComplete, emailNotification });
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err) { console.error(err); }
    finally { setIsSaving(false); }
  };

  const thresholdPct = Math.round(((similarityThreshold - 0.20) / 0.60) * 100);

  return (
    <div className="max-w-2xl space-y-0">
      {/* Header */}
      <div className="page-header">
        <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
          Settings
        </h1>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-muted)' }}>
          Analysis thresholds, citation styles, and preferences.
        </p>
      </div>

      {savedSuccess && (
        <div
          className="flex items-center gap-2.5 px-4 py-3 rounded-lg text-xs animate-slide-up mb-5"
          style={{ background: 'rgba(34,197,94,0.07)', border: '1px solid rgba(34,197,94,0.18)' }}
        >
          <Check className="w-3.5 h-3.5" style={{ color: 'var(--status-verified)' }} />
          <span style={{ color: 'var(--status-verified)' }}>Settings saved</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-0">
        {/* ── Profile section ── */}
        <section className="py-7" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          <div className="flex items-center gap-2 mb-5">
            <UserIcon className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
            <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>Profile</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              id="settings-name"
              label="Full name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              id="settings-email"
              label="Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
        </section>

        {/* ── Analysis settings ── */}
        <section className="py-7" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          <div className="flex items-center gap-2 mb-5">
            <Sliders className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
            <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>Analysis</h2>
          </div>

          {/* Citation style */}
          <div className="mb-6">
            <label className="block text-xs font-medium mb-3" style={{ color: 'var(--text-secondary)' }}>
              Citation parsing style
            </label>
            <div className="flex gap-2 max-w-xs">
              {(['APA', 'IEEE'] as CitationStyle[]).map((style) => (
                <label
                  key={style}
                  className="flex items-center gap-2.5 flex-1 px-4 py-3 rounded-lg border cursor-pointer transition-all"
                  style={{
                    background: citationStyle === style ? 'rgba(255,255,255,0.06)' : 'rgba(255,255,255,0.02)',
                    border: `1px solid ${citationStyle === style ? 'var(--border-strong)' : 'var(--border-subtle)'}`,
                    color: citationStyle === style ? 'var(--text-primary)' : 'var(--text-muted)',
                  }}
                >
                  <input
                    type="radio"
                    name="citationStyle"
                    checked={citationStyle === style}
                    onChange={() => setCitationStyle(style)}
                    className="sr-only"
                  />
                  <div
                    className="w-3.5 h-3.5 rounded-full border flex items-center justify-center"
                    style={{
                      borderColor: citationStyle === style ? 'var(--text-secondary)' : 'var(--text-xmuted)',
                    }}
                  >
                    {citationStyle === style && (
                      <div className="w-1.5 h-1.5 rounded-full" style={{ background: 'var(--text-secondary)' }} />
                    )}
                  </div>
                  <span className="text-xs font-medium">{style === 'APA' ? 'APA 7th' : 'IEEE'}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Similarity threshold */}
          <div className="space-y-3 pt-5" style={{ borderTop: '1px solid var(--border-subtle)' }}>
            <div className="flex items-center justify-between">
              <label htmlFor="threshold-range" className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                Semantic similarity threshold
              </label>
              <span
                className="font-mono text-xs font-semibold px-2 py-0.5 rounded"
                style={{
                  background: 'rgba(255,255,255,0.06)',
                  border: '1px solid var(--border-subtle)',
                  color: 'var(--text-primary)',
                }}
              >
                {similarityThreshold.toFixed(2)}
              </span>
            </div>

            <input
              id="threshold-range"
              type="range"
              min="0.20"
              max="0.80"
              step="0.05"
              value={similarityThreshold}
              onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
              className="w-full h-1 rounded-full appearance-none cursor-pointer"
              style={{
                background: `linear-gradient(to right, var(--text-secondary) ${thresholdPct}%, var(--border-subtle) ${thresholdPct}%)`,
                accentColor: 'var(--text-primary)',
              }}
            />

            <div className="flex justify-between text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
              <span>0.20 (lenient)</span>
              <span style={{ color: 'var(--text-muted)' }}>0.50 recommended</span>
              <span>0.80 (strict)</span>
            </div>

            <div
              className="flex items-start gap-2 px-3 py-2.5 rounded-lg text-2xs leading-relaxed"
              style={{
                background: 'rgba(255,255,255,0.02)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-muted)',
              }}
            >
              <Info className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" style={{ color: 'var(--text-xmuted)' }} />
              <span>
                Citations verified via API but scoring below this threshold are flagged as{' '}
                <strong style={{ color: 'var(--status-suspicious)' }}>SUSPICIOUS</strong> (context mismatch).
              </span>
            </div>
          </div>
        </section>

        {/* ── Notifications ── */}
        <section className="py-7" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          <div className="flex items-center gap-2 mb-5">
            <Bell className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
            <h2 className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>Notifications</h2>
          </div>

          <div className="space-y-0">
            {[
              {
                id: 'notify-complete',
                label: 'Analysis completed',
                desc: 'Show in-app notification when essay processing finishes',
                checked: notifyOnComplete,
                onChange: setNotifyOnComplete,
              },
              {
                id: 'notify-email',
                label: 'Email notifications',
                desc: `Receive summary reports at ${email}`,
                checked: emailNotification,
                onChange: setEmailNotification,
              },
            ].map((item, i) => (
              <label
                key={item.id}
                htmlFor={item.id}
                className="flex items-center justify-between gap-4 cursor-pointer py-4"
                style={i > 0 ? { borderTop: '1px solid var(--border-subtle)' } : undefined}
              >
                <div>
                  <p className="text-xs font-medium" style={{ color: 'var(--text-primary)' }}>{item.label}</p>
                  <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>{item.desc}</p>
                </div>
                <Toggle id={item.id} checked={item.checked} onChange={item.onChange} />
              </label>
            ))}
          </div>
        </section>

        {/* Save button */}
        <div className="pt-6 flex justify-end">
          <Button
            id="settings-save-btn"
            type="submit"
            loading={isSaving}
            leftIcon={<Save className="w-3.5 h-3.5" />}
          >
            Save settings
          </Button>
        </div>
      </form>
    </div>
  );
};
