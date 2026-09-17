import React from 'react';

interface BadgeProps {
  children: React.ReactNode;
  variant?: 'default' | 'blue' | 'emerald' | 'amber' | 'rose' | 'slate';
  className?: string;
}

const variants = {
  default: 'text-slate-300 bg-white/6 border-white/10',
  blue:    'text-blue-400 bg-blue-500/10 border-blue-500/20',
  emerald: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
  amber:   'text-amber-400 bg-amber-500/10 border-amber-500/20',
  rose:    'text-rose-400 bg-rose-500/10 border-rose-500/20',
  slate:   'text-slate-400 bg-slate-500/10 border-slate-500/20',
};

export const Badge: React.FC<BadgeProps> = ({ children, variant = 'default', className = '' }) => (
  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${variants[variant]} ${className}`}>
    {children}
  </span>
);
