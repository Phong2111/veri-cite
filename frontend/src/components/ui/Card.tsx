import React from 'react';
import { clsx } from 'clsx';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  hoverable?: boolean;
  onClick?: () => void;
  padding?: 'none' | 'sm' | 'md' | 'lg';
  variant?: 'default' | 'flat' | 'inset';
  glow?: 'verified' | 'suspicious' | 'hallucinated' | 'none';
}

const paddingMap = {
  none: '',
  sm: 'p-4',
  md: 'p-5',
  lg: 'p-6',
};

export const Card: React.FC<CardProps> = ({
  children,
  className,
  hoverable = false,
  onClick,
  padding = 'md',
  variant = 'default',
  glow = 'none',
}) => {
  const glowStyle =
    glow === 'verified'
      ? { borderColor: 'rgba(34,197,94,0.20)' }
      : glow === 'suspicious'
      ? { borderColor: 'rgba(245,158,11,0.20)' }
      : glow === 'hallucinated'
      ? { borderColor: 'rgba(239,68,68,0.20)' }
      : {};

  return (
    <div
      className={clsx(
        variant === 'flat' ? 'card-flat' : variant === 'inset' ? 'card-inset' : 'card',
        paddingMap[padding],
        hoverable && 'cursor-pointer',
        className
      )}
      style={glowStyle}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onKeyDown={onClick ? (e) => e.key === 'Enter' && onClick() : undefined}
    >
      {children}
    </div>
  );
};
