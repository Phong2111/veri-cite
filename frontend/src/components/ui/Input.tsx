import React from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  error?: string;
  label?: string;
}

export const Input: React.FC<InputProps> = ({
  leftIcon,
  rightIcon,
  error,
  label,
  className = '',
  id,
  ...props
}) => {
  const inputId = id || label?.toLowerCase().replace(/\s+/g, '-');

  return (
    <div className="space-y-1.5">
      {label && (
        <label htmlFor={inputId} className="block text-xs font-semibold text-slate-300">
          {label}
        </label>
      )}
      <div className="relative">
        {leftIcon && (
          <span className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none flex items-center">
            {leftIcon}
          </span>
        )}
        <input
          id={inputId}
          className={`w-full rounded-xl text-sm font-medium transition-all duration-150 placeholder-slate-600
            bg-white/5 border border-white/10 text-slate-200
            focus:outline-none focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500/40
            focus:bg-white/6
            ${leftIcon ? 'pl-9' : 'pl-3.5'}
            ${rightIcon ? 'pr-9' : 'pr-3.5'}
            py-2.5 ${error ? 'border-rose-500/50 focus:ring-rose-500/30' : ''}
            ${className}`}
          {...props}
        />
        {rightIcon && (
          <span className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none flex items-center">
            {rightIcon}
          </span>
        )}
      </div>
      {error && <p className="text-2xs text-rose-400 mt-1">{error}</p>}
    </div>
  );
};
