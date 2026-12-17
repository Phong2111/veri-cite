import React, { createContext, useContext, useEffect, useRef, useState, useCallback } from 'react';
import { Language, TranslationKey, translate } from '../i18n';
import { api } from '../services/api';
import { AUTH_USER_UPDATED_EVENT, getAccessToken, isAccessTokenLikelyValid } from '../services/authSession';

const STORAGE_KEY = 'vericite-lang';

interface LanguageContextValue {
  lang: Language;
  setLang: (next: Language) => void;
  toggleLang: () => void;
  t: (key: TranslationKey, params?: Record<string, string | number>) => string;
}

const LanguageContext = createContext<LanguageContextValue>({
  lang: 'vi',
  setLang: () => {},
  toggleLang: () => {},
  t: (key, params) => translate('vi', key, params),
});

export const useLanguage = () => useContext(LanguageContext);

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const hadLocalPreferenceRef = useRef<boolean>(
    localStorage.getItem(STORAGE_KEY) === 'vi' || localStorage.getItem(STORAGE_KEY) === 'en',
  );
  const [lang, setLangState] = useState<Language>(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored === 'vi' || stored === 'en') return stored;
    return 'vi';
  });

  useEffect(() => {
    document.documentElement.lang = lang;
    document.title = translate(lang, 'common.pageTitle');
    localStorage.setItem(STORAGE_KEY, lang);
  }, [lang]);

  // If authenticated and no local preference existed on mount, hydrate from SQLite user_settings
  useEffect(() => {
    if (hadLocalPreferenceRef.current) return;
    const hydrateFromServer = () => {
      if (hadLocalPreferenceRef.current || !isAccessTokenLikelyValid(getAccessToken())) return;
      api
        .getSettings()
        .then((s) => {
          if (s.language === 'vi' || s.language === 'en') {
            setLangState(s.language);
          }
        })
        .catch(() => {});
    };
    hydrateFromServer();
    window.addEventListener(AUTH_USER_UPDATED_EVENT, hydrateFromServer);
    return () => window.removeEventListener(AUTH_USER_UPDATED_EVENT, hydrateFromServer);
  }, []);

  const setLang = useCallback((next: Language) => {
    hadLocalPreferenceRef.current = true;
    setLangState(next);
    localStorage.setItem(STORAGE_KEY, next);
    document.documentElement.lang = next;
    // Best-effort persist to backend user_settings when signed in
    if (getAccessToken()) {
      api.updateSettings({ language: next }).catch(() => {});
    }
  }, []);

  const toggleLang = useCallback(() => {
    setLang(lang === 'vi' ? 'en' : 'vi');
  }, [lang, setLang]);

  const t = useCallback(
    (key: TranslationKey, params?: Record<string, string | number>) =>
      translate(lang, key, params),
    [lang],
  );

  return (
    <LanguageContext.Provider value={{ lang, setLang, toggleLang, t }}>
      {children}
    </LanguageContext.Provider>
  );
};
