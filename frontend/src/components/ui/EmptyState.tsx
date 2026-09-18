import React from 'react';
import { Button } from './Button';
import { Plus } from 'lucide-react';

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
  <div className="flex flex-col items-center justify-center py-20 text-center gap-4">
    {icon && (
      <div
        className="p-4 rounded-xl"
        style={{
          background: 'rgba(255,255,255,0.03)',
          border: '1px solid var(--border-subtle)',
          color: 'var(--text-xmuted)',
        }}
      >
        {icon}
      </div>
    )}
    <div className="space-y-1.5">
      <h3 className="text-sm font-semibold" style={{ color: 'var(--text-secondary)' }}>
        {title}
      </h3>
      {description && (
        <p className="text-xs leading-relaxed max-w-xs mx-auto" style={{ color: 'var(--text-muted)' }}>
          {description}
        </p>
      )}
    </div>
    {actionLabel && onAction && (
      <Button variant="secondary" size="sm" onClick={onAction} leftIcon={<Plus className="w-3.5 h-3.5" />}>
        {actionLabel}
      </Button>
    )}
  </div>
);
