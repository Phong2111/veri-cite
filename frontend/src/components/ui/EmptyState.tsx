import React from 'react';
import { Button } from './Button';

interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description?: string;
  actionLabel?: string;
  onAction?: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon,
  title,
  description,
  actionLabel,
  onAction,
}) => (
  <div className="flex flex-col items-center justify-center py-20 text-center space-y-4">
    {icon && (
      <div className="p-5 rounded-3xl text-slate-600 animate-float"
        style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}>
        {icon}
      </div>
    )}
    <div className="space-y-2">
      <h3 className="text-base font-display font-semibold text-slate-300">{title}</h3>
      {description && (
        <p className="text-sm text-slate-500 max-w-sm mx-auto leading-relaxed">{description}</p>
      )}
    </div>
    {actionLabel && onAction && (
      <Button variant="outline" size="sm" onClick={onAction} className="mt-2">
        {actionLabel}
      </Button>
    )}
  </div>
);
