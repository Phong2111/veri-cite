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
    className={`relative w-11 h-6 rounded-full transition-all duration-200 flex-shrink-0 ${checked ? 'bg-blue-600' : 'bg-white/10'}`}
    style={{ border: `1px solid ${checked ? 'rgba(59,130,246,0.5)' : 'rgba(255,255,255,0.12)'}` }}
    aria-checked={checked}
    role="switch"
  >
    <span className={`absolute top-0.5 left-0.5 w-4 h-4 rounded-full bg-white shadow transition-transform duration-200 ${checked ? 'translate-x-5' : ''}`} />
  </button>
);

const SectionHeader: React.FC<{ icon: React.ReactNode; title: string; subtitle?: string }> = ({ icon, title, subtitle }) => (
  <div className="flex items-start gap-3 pb-4" style={{ borderBottom: '1px solid rgba(255,255,255,0.07)' }}>
    <div className="p-2 rounded-xl mt-0.5" style={{ background: 'rgba(59,130,246,0.08)', border: '1px solid rgba(59,130,246,0.2)' }}>
      <span className="text-blue-400">{icon}</span>
    </div>
    <div>
      <h2 className="text-sm font-display font-bold text-white">{title}</h2>
      {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
    </div>
  </div>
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
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="font-display text-3xl font-bold text-white tracking-tight">Settings</h1>
        <p className="mt-1 text-sm text-slate-500">Configure analysis thresholds, citation styles, and profile preferences.</p>
      </div>

      {savedSuccess && (
        <div className="flex items-center gap-3 p-4 rounded-2xl text-sm animate-slide-up"
          style={{ background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.2)' }}>
          <Check className="w-4 h-4 text-emerald-400" />
          <span className="text-emerald-400 font-semibold">Settings saved successfully!</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-5">
        {/* Profile Section */}
        <div className="glass rounded-2xl p-6 space-y-5">
          <SectionHeader
            icon={<UserIcon className="w-4 h-4" />}
            title="Lecturer Profile"
            subtitle="Your institutional identity displayed in audit reports"
          />
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input label="Full Name" type="text" value={name} onChange={(e) => setName(e.target.value)} />
            <Input label="Institutional Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>
        </div>

        {/* Analysis Settings */}
        <div className="glass rounded-2xl p-6 space-y-6">
          <SectionHeader
            icon={<Sliders className="w-4 h-4" />}
            title="Analysis Configuration"
            subtitle="Controls how the neuro-symbolic pipeline classifies citations"
          />

          {/* Citation Style */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-3">Default Citation Parsing Style</label>
            <div className="flex gap-3 max-w-xs">
              {(['APA', 'IEEE'] as CitationStyle[]).map((style) => (
                <label key={style}
                  className={`flex items-center gap-2.5 flex-1 p-3 rounded-xl border cursor-pointer transition-all ${
                    citationStyle === style
                      ? 'text-blue-300'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                  style={{
                    background: citationStyle === style ? 'rgba(59,130,246,0.08)' : 'rgba(255,255,255,0.03)',
                    border: `1px solid ${citationStyle === style ? 'rgba(59,130,246,0.3)' : 'rgba(255,255,255,0.08)'}`,
                  }}>
                  <input type="radio" name="citationStyle" checked={citationStyle === style}
                    onChange={() => setCitationStyle(style)} className="sr-only" />
                  <div className={`w-3.5 h-3.5 rounded-full border flex items-center justify-center ${citationStyle === style ? 'border-blue-500 bg-blue-500/30' : 'border-slate-600'}`}>
                    {citationStyle === style && <div className="w-1.5 h-1.5 rounded-full bg-blue-400" />}
                  </div>
                  <span className="text-xs font-semibold">{style === 'APA' ? 'APA 7th' : 'IEEE'}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Similarity Threshold Slider */}
          <div className="pt-5 space-y-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <div className="flex items-center justify-between">
              <label htmlFor="threshold-range" className="text-xs font-semibold text-slate-300">
                Semantic Similarity Threshold
              </label>
              <span className="font-mono text-xs font-bold px-2.5 py-1 rounded-lg text-blue-400"
                style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)' }}>
                {similarityThreshold.toFixed(2)}
              </span>
            </div>

            <div className="relative">
              <input id="threshold-range" type="range" min="0.20" max="0.80" step="0.05"
                value={similarityThreshold}
                onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
                className="w-full h-2 rounded-full appearance-none cursor-pointer accent-blue-500"
                style={{ background: `linear-gradient(to right, #3b82f6 ${thresholdPct}%, rgba(255,255,255,0.08) ${thresholdPct}%)` }}
              />
            </div>

            <div className="flex justify-between text-2xs font-mono text-slate-600">
              <span>0.20 (Lenient)</span>
              <span className="text-blue-500">0.50 (Recommended)</span>
              <span>0.80 (Strict)</span>
            </div>

            <div className="flex items-start gap-2.5 p-3 rounded-xl text-2xs text-slate-400 leading-relaxed"
              style={{ background: 'rgba(59,130,246,0.05)', border: '1px solid rgba(59,130,246,0.12)' }}>
              <Info className="w-3.5 h-3.5 text-blue-500 flex-shrink-0 mt-0.5" />
              <span>Citations verified via API but scoring below this threshold will be flagged as <strong className="text-amber-400">SUSPICIOUS</strong> (context mismatch).</span>
            </div>
          </div>
        </div>

        {/* Notifications */}
        <div className="glass rounded-2xl p-6 space-y-5">
          <SectionHeader icon={<Bell className="w-4 h-4" />} title="Notifications" />

          <div className="space-y-4">
            {[
              { id: 'notify-complete', label: 'Analysis completed alert', desc: 'Show in-app notification when essay processing finishes', checked: notifyOnComplete, onChange: setNotifyOnComplete },
              { id: 'notify-email', label: 'Email notifications', desc: `Receive summary audit reports at ${email}`, checked: emailNotification, onChange: setEmailNotification },
            ].map((item, i) => (
              <label key={item.id} htmlFor={item.id}
                className={`flex items-center justify-between gap-4 cursor-pointer ${i > 0 ? 'pt-4' : ''}`}
                style={i > 0 ? { borderTop: '1px solid rgba(255,255,255,0.06)' } : undefined}>
                <div>
                  <p className="text-sm font-semibold text-slate-200">{item.label}</p>
                  <p className="text-xs text-slate-500 mt-0.5">{item.desc}</p>
                </div>
                <Toggle id={item.id} checked={item.checked} onChange={item.onChange} />
              </label>
            ))}
          </div>
        </div>

        {/* Save */}
        <div className="flex justify-end">
          <Button type="submit" loading={isSaving} leftIcon={<Save className="w-4 h-4" />}>
            Save Settings
          </Button>
        </div>
      </form>
    </div>
  );
};
