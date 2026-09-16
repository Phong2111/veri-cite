import React from 'react';
import { Outlet, Link } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';

export const AuthLayout: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <Link to="/login" className="inline-flex items-center gap-2.5">
          <div className="p-2.5 bg-blue-600 text-white rounded-xl shadow-xs">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <span className="font-bold text-2xl tracking-tight text-slate-900">
            VeriCite
          </span>
        </Link>
        <p className="mt-2 text-xs text-slate-500 font-medium">
          Neuro-Symbolic Citation Integrity & Source Hallucination Checker
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md px-4">
        <div className="bg-white py-8 px-6 sm:px-10 rounded-2xl border border-slate-200/80 shadow-subtle">
          <Outlet />
        </div>
        <div className="mt-6 text-center text-xs text-slate-400">
          Faculty of Information Technology • Thesis Project Demo
        </div>
      </div>
    </div>
  );
};
