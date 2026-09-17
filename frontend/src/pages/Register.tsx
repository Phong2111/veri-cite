import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Mail, Lock, User, ArrowRight } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { api } from '../services/api';

export const Register: React.FC = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password.length < 6) { setError('Password must be at least 6 characters.'); return; }
    setError('');
    setLoading(true);
    try {
      await api.register(name, email, password);
      navigate('/dashboard');
    } catch {
      setError('Registration failed. Please try again.');
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden"
      style={{ background: 'var(--bg-base)' }}>
      <div className="absolute top-1/4 right-1/4 w-80 h-80 rounded-full opacity-25 blur-3xl pointer-events-none"
        style={{ background: 'radial-gradient(circle, rgba(99,102,241,0.25), transparent)' }} />

      <div className="relative w-full max-w-sm animate-slide-up">
        <div style={{
          background: 'rgba(16,22,38,0.95)',
          border: '1px solid rgba(255,255,255,0.1)',
          borderRadius: '24px',
          boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
          backdropFilter: 'blur(20px)',
        }}>
          <div className="px-8 pt-8 pb-6 text-center" style={{ borderBottom: '1px solid rgba(255,255,255,0.07)' }}>
            <div className="inline-flex p-3 rounded-2xl mb-4 animate-float"
              style={{ background: 'linear-gradient(135deg, #6366f1, #3b82f6)', boxShadow: '0 8px 25px rgba(99,102,241,0.4)' }}>
              <ShieldCheck className="w-7 h-7 text-white" />
            </div>
            <h1 className="font-display text-2xl font-bold text-white">VeriCite</h1>
            <p className="text-xs text-slate-500 mt-1.5">Create your research account</p>
          </div>

          <form onSubmit={handleSubmit} className="px-8 py-6 space-y-4">
            <div className="space-y-1">
              <h2 className="text-base font-display font-bold text-white">Get started</h2>
              <p className="text-xs text-slate-500">Join VeriCite to start verifying citations</p>
            </div>

            {error && (
              <div className="p-3 rounded-xl text-xs text-rose-400"
                style={{ background: 'rgba(244,63,94,0.08)', border: '1px solid rgba(244,63,94,0.2)' }}>
                {error}
              </div>
            )}

            <Input type="text" placeholder="Dr. Jane Smith" value={name}
              onChange={(e) => setName(e.target.value)}
              leftIcon={<User className="w-3.5 h-3.5" />} label="Full Name" required />
            <Input type="email" placeholder="your@institution.edu" value={email}
              onChange={(e) => setEmail(e.target.value)}
              leftIcon={<Mail className="w-3.5 h-3.5" />} label="Email" required />
            <Input type="password" placeholder="Min. 6 characters" value={password}
              onChange={(e) => setPassword(e.target.value)}
              leftIcon={<Lock className="w-3.5 h-3.5" />} label="Password" required />

            <Button type="submit" loading={loading} className="w-full" size="md"
              rightIcon={<ArrowRight className="w-4 h-4" />}>
              Create Account
            </Button>

            <p className="text-center text-xs text-slate-500">
              Already have an account?{' '}
              <button type="button" onClick={() => navigate('/login')}
                className="text-blue-400 hover:text-blue-300 font-semibold transition-colors">
                Sign in
              </button>
            </p>
          </form>
        </div>
      </div>
    </div>
  );
};
