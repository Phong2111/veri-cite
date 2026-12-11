import React from 'react';
import { Globe } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';
import { Language } from '../../i18n';

interface LanguageToggleProps {
  variant?: 'compact' | 'sidebar';
  id?: string;
}

export const LanguageToggle: React.FC<LanguageToggleProps> = ({
  variant = 'compact',
  id,
}) => {
  const { lang, setLang, t } = useLanguage();

  if (variant === 'sidebar') {
    return (
      <div
        id={id}
        className="w-full flex items-center gap-2.5 px-2 py-1.5 rounded-lg"
        style={{ border: '1px solid var(--border-subtle)', color: 'var(--text-muted)' }}
      >
        <span className="flex items-center justify-center w-5 h-5 flex-shrink-0">
          <Globe className="w-3.5 h-3.5" />
        </span>
        <span className="text-xs font-medium flex-1 text-left">{t('common.language')}</span>
        <div
          className="inline-flex items-center p-0.5 rounded-md text-2xs font-mono font-semibold"
          style={{ background: 'rgba(128,128,128,0.1)', border: '1px solid var(--border-subtle)' }}
          role="group"
          aria-label={t('common.language')}
        >
          {(['vi', 'en'] as Language[]).map((code) => {
            const active = lang === code;
            return (
              <button
                key={code}
                type="button"
                onClick={() => setLang(code)}
                className="px-1.5 py-0.5 rounded transition-all uppercase"
                style={
                  active
                    ? { background: 'var(--text-primary)', color: 'var(--bg-base)' }
                    : { color: 'var(--text-muted)' }
                }
              >
                {code}
              </button>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div
      id={id}
      className="inline-flex items-center p-0.5 rounded-lg text-2xs font-mono font-semibold"
      style={{
        background: 'rgba(128,128,128,0.08)',
        border: '1px solid var(--border-subtle)',
      }}
      role="group"
      aria-label={t('common.language')}
    >
      {(['vi', 'en'] as Language[]).map((code) => {
        const active = lang === code;
        return (
          <button
            key={code}
            type="button"
            onClick={() => setLang(code)}
            className="px-2 py-1 rounded-md transition-all uppercase"
            style={
              active
                ? { background: 'var(--text-primary)', color: 'var(--bg-base)' }
                : { color: 'var(--text-muted)' }
            }
          >
            {code}
          </button>
        );
      })}
    </div>
  );
};
