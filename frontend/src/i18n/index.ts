import { vi, type TranslationKey } from './vi';
import { en } from './en';

export type Language = 'vi' | 'en';
export type { TranslationKey };

const DICTIONARIES: Record<Language, Record<TranslationKey, string>> = { vi, en };

export function translate(
  lang: Language,
  key: TranslationKey,
  params?: Record<string, string | number>,
): string {
  const dict = DICTIONARIES[lang] || DICTIONARIES.vi;
  let text: string = dict[key] ?? DICTIONARIES.en[key] ?? key;
  if (params) {
    for (const [k, v] of Object.entries(params)) {
      text = text.replace(new RegExp(`\\{${k}\\}`, 'g'), String(v));
    }
  }
  return text;
}

export function roleLabel(lang: Language, role: string): string {
  const norm = (role || '').toLowerCase();
  if (norm === 'admin') return translate(lang, 'role.admin');
  if (norm === 'lecturer') return translate(lang, 'role.lecturer');
  if (norm === 'student') return translate(lang, 'role.student');
  return role;
}

export function citationStatusLabel(lang: Language, status: string): string {
  const key = `status.${(status || '').toUpperCase()}` as TranslationKey;
  return DICTIONARIES[lang][key] ?? status;
}

export function docStatusLabel(lang: Language, status: string): string {
  const key = `docStatus.${(status || '').toUpperCase()}` as TranslationKey;
  return DICTIONARIES[lang][key] ?? status;
}
