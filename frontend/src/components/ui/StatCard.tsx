import React from 'react';
import { Card } from './Card';

interface StatCardProps {
  label: string;
  value: number | string;
  sublabel?: string;
  icon?: React.ReactNode;
  variant?: 'default' | 'verified' | 'suspicious' | 'hallucinated';
  trend?: string;
}

export const StatCard: React.FC<StatCardProps> = ({
  label,
  value,
  sublabel,
  icon,
  variant = 'default',
}) => {
  const variantStyles = {
    default: {
      border: 'border-slate-200/80',
      badge: 'bg-slate-100 text-slate-700',
      valueColor: 'text-slate-900',
      accent: 'bg-blue-500',
    },
    verified: {
      border: 'border-emerald-200/80',
      badge: 'bg-emerald-50 text-emerald-700',
      valueColor: 'text-emerald-700',
      accent: 'bg-emerald-500',
    },
    suspicious: {
      border: 'border-amber-200/80',
      badge: 'bg-amber-50 text-amber-800',
      valueColor: 'text-amber-700',
      accent: 'bg-amber-500',
    },
    hallucinated: {
      border: 'border-rose-200/80',
      badge: 'bg-rose-50 text-rose-700',
      valueColor: 'text-rose-700',
      accent: 'bg-rose-500',
    },
  };

  const currentVariant = variantStyles[variant];

  return (
    <Card className={`p-4 transition-all relative overflow-hidden ${currentVariant.border}`}>
      <div className={`absolute top-0 left-0 right-0 h-0.5 ${currentVariant.accent}`} />
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
          {label}
        </span>
        {icon && (
          <div className={`p-1.5 rounded-lg ${currentVariant.badge}`}>
            {icon}
          </div>
        )}
      </div>
      <div className="mt-2 flex items-baseline gap-2">
        <span className={`text-2xl font-bold tracking-tight ${currentVariant.valueColor}`}>
          {value}
        </span>
        {sublabel && (
          <span className="text-xs text-slate-400 font-normal">
            {sublabel}
          </span>
        )}
      </div>
    </Card>
  );
};
