import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Mail, Lock, ArrowRight, Sparkles } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';

export const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.login(email, password);
      navigate('/dashboard');
    } catch {
      setError('Invalid email or password. Please try again.');
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden"
      style={{ background: 'var(--bg-base)' }}>
      {/* Ambient blobs */}
      <div className="absolute top-0 left-1/4 w-96 h-96 rounded-full opacity-30 blur-3xl pointer-events-none"
        style={{ background: 'radial-gradient(circle, rgba(59,130,246,0.2), transparent)' }} />
      <div className="absolute bottom-0 right-1/4 w-80 h-80 rounded-full opacity-20 blur-3xl pointer-events-none"
        style={{ background: 'radial-gradient(circle, rgba(99,102,241,0.2), transparent)' }} />

      {/* Card */}
      <div className="relative w-full max-w-sm animate-slide-up">
        <div style={{
          background: 'rgba(16,22,38,0.95)',
          border: '1px solid rgba(255,255,255,0.1)',
          borderRadius: '24px',
          boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
          backdropFilter: 'blur(20px)',
        }}>
          {/* Header */}
          <div className="px-8 pt-8 pb-6 text-center" style={{ borderBottom: '1px solid rgba(255,255,255,0.07)' }}>
            <div className="inline-flex p-3 rounded-2xl mb-4 animate-float"
              style={{ background: 'linear-gradient(135deg, #3b82f6, #6366f1)', boxShadow: '0 8px 25px rgba(59,130,246,0.4)' }}>
              <ShieldCheck className="w-7 h-7 text-white" />
            </div>
            <h1 className="font-display text-2xl font-bold text-white">VeriCite</h1>
            <p className="text-xs text-slate-500 mt-1.5">Neuro-Symbolic Citation Checker</p>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="px-8 py-6 space-y-4">
            <div className="space-y-1">
              <h2 className="text-base font-display font-bold text-white">Welcome back</h2>
              <p className="text-xs text-slate-500">Sign in to your research account</p>
            </div>

            {error && (
              <div className="p-3 rounded-xl text-xs text-rose-400"
                style={{ background: 'rgba(244,63,94,0.08)', border: '1px solid rgba(244,63,94,0.2)' }}>
                {error}
              </div>
            )}

            <Input
              type="email"
              placeholder="your@institution.edu"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              leftIcon={<Mail className="w-3.5 h-3.5" />}
              label="Email"
              required
            />
            <Input
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              leftIcon={<Lock className="w-3.5 h-3.5" />}
              label="Password"
              required
            />

            <div className="flex items-center justify-between text-xs">
              <label className="flex items-center gap-2 text-slate-400 cursor-pointer">
                <input type="checkbox" className="rounded accent-blue-500" /> Remember me
              </label>
              <button type="button" className="text-blue-400 hover:text-blue-300 font-medium transition-colors">
                Forgot password?
              </button>
            </div>

            <Button type="submit" loading={loading} className="w-full" size="md"
              rightIcon={<ArrowRight className="w-4 h-4" />}>
              Sign In
            </Button>

            <div className="flex items-center gap-2 pt-1">
              <div className="flex-1 h-px" style={{ background: 'rgba(255,255,255,0.07)' }} />
              <span className="text-2xs text-slate-600 px-2">or</span>
              <div className="flex-1 h-px" style={{ background: 'rgba(255,255,255,0.07)' }} />
            </div>

            <p className="text-center text-xs text-slate-500">
              Don't have an account?{' '}
              <button type="button" onClick={() => navigate('/register')}
                className="text-blue-400 hover:text-blue-300 font-semibold transition-colors">
                Create account
              </button>
            </p>
          </form>

          {/* Footer note */}
          <div className="px-8 pb-6 text-center">
            <div className="flex items-center justify-center gap-1.5 text-2xs text-slate-600">
              <Sparkles className="w-3 h-3" />
              <span>CrossRef · Semantic Scholar · Sentence-BERT</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
