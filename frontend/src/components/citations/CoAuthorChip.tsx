import React, { useState, useRef, useEffect } from 'react';
import { Users } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';

interface CoAuthorChipProps {
  /** All authors from the citation */
  authors: string[];
  /** The primary/display author already shown separately */
  primaryAuthor?: string | null;
  /** Visual size variant */
  size?: 'xs' | 'sm';
}

/**
 * Compact chip that shows "+N others" when a citation has multiple authors.
 * Clicking the chip opens an inline popover listing all co-authors.
 * Dismisses on outside-click or pressing Escape.
 */
export const CoAuthorChip: React.FC<CoAuthorChipProps> = ({
  authors,
  primaryAuthor,
  size = 'xs',
}) => {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const { t } = useLanguage();

  // Co-authors = all authors minus the primary one
  const coAuthors = authors.filter(
    (a) =>
      a.trim() &&
      (!primaryAuthor || a.trim().toLowerCase() !== primaryAuthor.trim().toLowerCase()),
  );

  useEffect(() => {
    if (!open) return;
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false);
    };
    const handleClick = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('keydown', handleKey);
    document.addEventListener('mousedown', handleClick);
    return () => {
      document.removeEventListener('keydown', handleKey);
      document.removeEventListener('mousedown', handleClick);
    };
  }, [open]);

  if (coAuthors.length === 0) return null;

  const chipFontSize = size === 'xs' ? '10px' : '11px';

  return (
    <div ref={ref} className="relative inline-flex items-center">
      <button
        type="button"
        onClick={(e) => {
          e.stopPropagation();
          setOpen((v) => !v);
        }}
        aria-expanded={open}
        aria-label={t('coauthor.showAria', { n: coAuthors.length })}
        style={{
          fontSize: chipFontSize,
          lineHeight: 1,
          padding: '2px 6px',
          borderRadius: '4px',
          border: '1px solid var(--border-default)',
          background: open ? 'rgba(255,255,255,0.07)' : 'rgba(255,255,255,0.04)',
          color: 'var(--text-muted)',
          cursor: 'pointer',
          display: 'inline-flex',
          alignItems: 'center',
          gap: '3px',
          transition: 'background 0.15s, color 0.15s, border-color 0.15s',
          whiteSpace: 'nowrap',
        }}
        onMouseEnter={(e) => {
          if (!open) {
            e.currentTarget.style.background = 'rgba(255,255,255,0.08)';
            e.currentTarget.style.color = 'var(--text-secondary)';
          }
        }}
        onMouseLeave={(e) => {
          if (!open) {
            e.currentTarget.style.background = 'rgba(255,255,255,0.04)';
            e.currentTarget.style.color = 'var(--text-muted)';
          }
        }}
      >
        <Users style={{ width: chipFontSize, height: chipFontSize, flexShrink: 0 }} />
        {t('coauthor.others', { n: coAuthors.length })}
      </button>

      {open && (
        <div
          role="dialog"
          aria-label={t('coauthor.title')}
          onClick={(e) => e.stopPropagation()}
          style={{
            position: 'absolute',
            top: 'calc(100% + 6px)',
            left: 0,
            zIndex: 60,
            minWidth: '200px',
            maxWidth: '280px',
            borderRadius: '10px',
            border: '1px solid var(--border-default)',
            background: 'var(--bg-card)',
            boxShadow: '0 8px 32px rgba(0,0,0,0.5)',
            padding: '8px 0',
            animation: 'fadeIn 0.12s ease',
          }}
        >
          <p
            style={{
              fontSize: '10px',
              fontWeight: 600,
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              color: 'var(--text-xmuted)',
              padding: '0 10px 6px',
              borderBottom: '1px solid var(--border-subtle)',
              marginBottom: '4px',
            }}
          >
            {t('coauthor.title')}
          </p>
          <ul style={{ listStyle: 'none', margin: 0, padding: '2px 0' }}>
            {coAuthors.map((author, i) => (
              <li
                key={i}
                style={{
                  fontSize: '11px',
                  color: 'var(--text-secondary)',
                  padding: '4px 12px',
                  lineHeight: 1.4,
                  fontFamily: 'DM Sans, sans-serif',
                }}
              >
                {author}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};
