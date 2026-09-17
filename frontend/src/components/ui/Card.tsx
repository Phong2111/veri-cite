import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  hoverable?: boolean;
  glow?: 'blue' | 'emerald' | 'rose' | 'amber' | 'none';
}

export const Card: React.FC<CardProps> = ({
  children,
  className = '',
  hoverable = false,
  glow = 'none',
  ...props
}) => {
  const glowClass = {
    blue: 'hover:shadow-glow-blue hover:border-blue-500/25',
    emerald: 'hover:shadow-glow-emerald hover:border-emerald-500/25',
    rose: 'hover:shadow-glow-rose hover:border-rose-500/25',
    amber: 'hover:shadow-glow-amber hover:border-amber-500/25',
    none: '',
  }[glow];

  return (
    <div
      className={`glass p-5 transition-all duration-200 ${
        hoverable ? `cursor-pointer hover:bg-dark-elevated/90 ${glowClass} hover:-translate-y-0.5` : ''
      } ${className}`}
      {...props}
    >
      {children}
    </div>
  );
};
