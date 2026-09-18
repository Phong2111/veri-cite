import React from 'react';
import { clsx } from 'clsx';

interface BadgeProps {
  children: React.ReactNode;
  variant?: 'neutral' | 'verified' | 'suspicious' | 'hallucinated' | 'mismatch' | 'unverifiable';
  size?: 'sm' | 'md';
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = 'neutral',
  size = 'md',
  className = '',
}) => (
  <span
    className={clsx(
      'badge',
      `badge-${variant}`,
      size === 'sm' && 'text-[10px] px-1.5 py-px',
      className
    )}
  >
    {children}
  </span>
);
