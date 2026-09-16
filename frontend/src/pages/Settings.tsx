import React, { useState, useEffect } from 'react';
import {
  User as UserIcon,
  Sliders,
  Bell,
  Check,
  Info,
  Save,
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';
import { mockCurrentUser } from '../mocks/mockData';
import { CitationStyle } from '../types';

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
    api.getSettings().then((settings) => {
      setCitationStyle(settings.citationStyle);
      setSimilarityThreshold(settings.similarityThreshold);
      setNotifyOnComplete(settings.notifyOnComplete);
      setEmailNotification(settings.emailNotification);
    });
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setSavedSuccess(false);

    try {
      await api.updateSettings({
        citationStyle,
        similarityThreshold,
        notifyOnComplete,
        emailNotification,
      });
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err) {
      console.error(err);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      {/* Title */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Settings
        </h1>
        <p className="mt-1 text-xs text-slate-500">
          Configure analysis thresholds, citation styles, and profile preferences.
        </p>
      </div>

      {savedSuccess && (
        <div className="flex items-center gap-2 p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-emerald-800 text-xs">
          <Check className="w-4 h-4 text-emerald-600 shrink-0" />
          <span>Settings saved successfully.</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* Section 1: Profile */}
        <Card className="p-5 space-y-4">
          <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
            <UserIcon className="w-4 h-4 text-slate-400" />
            <h2 className="text-sm font-bold text-slate-800">Lecturer Profile</h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              label="Full Name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              label="Institutional Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
        </Card>

        {/* Section 2: Analysis Settings */}
        <Card className="p-5 space-y-5">
          <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
            <Sliders className="w-4 h-4 text-slate-400" />
            <h2 className="text-sm font-bold text-slate-800">Analysis Settings</h2>
          </div>

          {/* Citation Styles */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2">
              Default Citation Parsing Style
            </label>
            <div className="grid grid-cols-2 gap-3 max-w-sm">
              <label
                className={`flex items-center gap-2 p-3 rounded-xl border cursor-pointer transition-all ${
                  citationStyle === 'APA'
                    ? 'border-blue-500 bg-blue-50/50 text-blue-900'
                    : 'border-slate-200 hover:bg-slate-50 text-slate-700'
                }`}
              >
                <input
                  type="radio"
                  name="citationStyle"
                  checked={citationStyle === 'APA'}
                  onChange={() => setCitationStyle('APA')}
                  className="text-blue-600 focus:ring-blue-500"
                />
                <span className="text-xs font-medium">APA 7th Edition</span>
              </label>

              <label
                className={`flex items-center gap-2 p-3 rounded-xl border cursor-pointer transition-all ${
                  citationStyle === 'IEEE'
                    ? 'border-blue-500 bg-blue-50/50 text-blue-900'
                    : 'border-slate-200 hover:bg-slate-50 text-slate-700'
                }`}
              >
                <input
                  type="radio"
                  name="citationStyle"
                  checked={citationStyle === 'IEEE'}
                  onChange={() => setCitationStyle('IEEE')}
                  className="text-blue-600 focus:ring-blue-500"
                />
                <span className="text-xs font-medium">IEEE Format</span>
              </label>
            </div>
          </div>

          {/* Semantic Similarity Threshold */}
          <div className="space-y-2 pt-2 border-t border-slate-100">
            <div className="flex items-center justify-between">
              <label htmlFor="threshold-range" className="text-xs font-semibold text-slate-700">
                Semantic Similarity Threshold
              </label>
              <span className="font-mono text-xs font-bold text-blue-600 bg-blue-50 px-2 py-0.5 rounded">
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
              className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
            />

            <div className="flex justify-between text-2xs text-slate-400 font-mono">
              <span>0.20 (Lenient)</span>
              <span>0.50 (Recommended)</span>
              <span>0.80 (Strict)</span>
            </div>

            <div className="flex items-start gap-1.5 p-2.5 rounded-lg bg-slate-50 border border-slate-100 text-2xs text-slate-500 leading-relaxed">
              <Info className="w-3.5 h-3.5 text-blue-500 shrink-0 mt-0.5" />
              <span>
                Used by the decision engine to classify potential context mismatches. Citations with
                verified sources scoring below this threshold will be flagged as <strong>SUSPICIOUS</strong>.
              </span>
            </div>
          </div>
        </Card>

        {/* Section 3: Notifications */}
        <Card className="p-5 space-y-4">
          <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
            <Bell className="w-4 h-4 text-slate-400" />
            <h2 className="text-sm font-bold text-slate-800">Notifications</h2>
          </div>

          <div className="space-y-3">
            <label className="flex items-center justify-between cursor-pointer">
              <div>
                <p className="text-xs font-medium text-slate-800">Analysis completed alert</p>
                <p className="text-2xs text-slate-400">Show notification in dashboard when essay processing finishes</p>
              </div>
              <input
                type="checkbox"
                checked={notifyOnComplete}
                onChange={(e) => setNotifyOnComplete(e.target.checked)}
                className="rounded border-slate-300 text-blue-600 focus:ring-blue-500 h-4 w-4"
              />
            </label>

            <label className="flex items-center justify-between cursor-pointer pt-2 border-t border-slate-100">
              <div>
                <p className="text-xs font-medium text-slate-800">Email notifications</p>
                <p className="text-2xs text-slate-400">Receive summary audit reports at {email}</p>
              </div>
              <input
                type="checkbox"
                checked={emailNotification}
                onChange={(e) => setEmailNotification(e.target.checked)}
                className="rounded border-slate-300 text-blue-600 focus:ring-blue-500 h-4 w-4"
              />
            </label>
          </div>
        </Card>

        {/* Action Button */}
        <div className="flex justify-end">
          <Button
            type="submit"
            isLoading={isSaving}
            leftIcon={<Save className="w-4 h-4" />}
          >
            Save Settings
          </Button>
        </div>
      </form>
    </div>
  );
};
