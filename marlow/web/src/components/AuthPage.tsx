import React, { useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  ArrowLeft,
  Bot,
  CheckCircle2,
  Eye,
  EyeOff,
  KeyRound,
  Link2,
  Lock,
  LogIn,
  Mail,
  ShieldCheck,
  Sparkles,
  User,
  UserPlus,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import { UserAccount } from '../types';

export type AuthMode = 'signin' | 'signup' | 'forgot' | 'reset';

interface AuthPageProps {
  initialMode?: AuthMode;
  onAuthenticated: (user: UserAccount) => void;
}

export const GitHubMark: React.FC<{ className?: string }> = ({ className = 'w-4 h-4' }) => (
  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" className={className}>
    <path
      fillRule="evenodd"
      clipRule="evenodd"
      d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"
    />
  </svg>
);

export const GoogleMark: React.FC<{ className?: string }> = ({ className = 'w-4 h-4' }) => (
  <svg viewBox="0 0 24 24" className={className} aria-hidden="true">
    <path
      fill="#4285F4"
      d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17z"
    />
    <path
      fill="#34A853"
      d="M12 24c3.3 0 6.08-1.09 8.11-2.96l-3.88-3.05c-1.1.74-2.51 1.18-4.23 1.18-3.26 0-6.02-2.2-7-5.16H1.01v3.14C3.03 21.17 7.19 24 12 24z"
    />
    <path
      fill="#FBBC05"
      d="M5 14.01c-.25-.74-.39-1.54-.39-2.36 0-.82.14-1.62.39-2.36V6.15H1.01C.37 7.43 0 8.88 0 10.42s.37 2.99 1.01 4.27l3.99-.68z"
    />
    <path
      fill="#EA4335"
      d="M12 4.75c1.79 0 3.4.62 4.67 1.83l3.5-3.5C18.07 1.19 15.29 0 12 0 7.19 0 3.03 2.83 1.01 6.85l3.99 3.14c.98-2.96 3.74-5.24 7-5.24z"
    />
  </svg>
);

export function previewGithubHandle(raw: string): { username: string; repo?: string } | null {
  const trimmed = raw.trim();
  if (!trimmed) return null;
  if (trimmed.startsWith('@')) {
    const u = trimmed.slice(1).trim();
    return /^[a-zA-Z0-9-]+$/.test(u) ? { username: u } : null;
  }
  if (!trimmed.includes('/') && !trimmed.includes('.')) {
    return /^[a-zA-Z0-9-]+$/.test(trimmed) ? { username: trimmed } : null;
  }
  try {
    const normalized = trimmed.includes('://') ? trimmed : `https://${trimmed}`;
    const url = new URL(normalized);
    if (!url.hostname.toLowerCase().endsWith('github.com')) return null;
    const parts = url.pathname.split('/').filter(Boolean);
    if (!parts[0]) return null;
    return {
      username: parts[0],
      repo: parts[1] ? parts[1].replace(/\.git$/, '') : undefined,
    };
  } catch {
    return null;
  }
}

export const AuthPage: React.FC<AuthPageProps> = ({
  initialMode = 'signin',
  onAuthenticated,
}) => {
  const [mode, setMode] = useState<AuthMode>(initialMode);
  const [githubOauthConfigured, setGithubOauthConfigured] = useState(false);
  const [googleOauthConfigured, setGoogleOauthConfigured] = useState(false);

  // Login fields
  const [identifier, setIdentifier] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);

  // Signup fields
  const [fullName, setFullName] = useState('');
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [signupPassword, setSignupPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [githubLink, setGithubLink] = useState('');
  const [acceptedTerms, setAcceptedTerms] = useState(true);

  // Recovery fields
  const [recoveryEmail, setRecoveryEmail] = useState('');
  const [recoveryToken, setRecoveryToken] = useState('');
  const [newPassword, setNewPassword] = useState('');

  // UI states
  const [showPassword, setShowPassword] = useState(false);
  const [showLegalModal, setShowLegalModal] = useState<'terms' | 'privacy' | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    api.getGithubOAuthStatus().then((r) => setGithubOauthConfigured(r.oauth_configured)).catch(() => {});
    api.getGoogleOAuthStatus().then((r) => setGoogleOauthConfigured(r.oauth_configured)).catch(() => {});
  }, []);

  const parsedGithub = useMemo(() => previewGithubHandle(githubLink), [githubLink]);

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    setLoading(true);
    try {
      const res = await api.loginAccount(identifier, loginPassword, rememberMe);
      onAuthenticated(res.user);
    } catch (err: any) {
      setError(err?.message || 'Unable to sign in. Please verify your email and password.');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);

    if (!acceptedTerms) {
      setError('Please accept the Terms of Service and Privacy Policy to continue.');
      return;
    }
    if (signupPassword !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    if (!githubLink.trim() || !parsedGithub) {
      setError('GitHub connection is compulsory. Please enter a valid GitHub profile URL, repository link, or username.');
      return;
    }

    setLoading(true);
    try {
      const derivedUsername = username.trim() || email.split('@')[0].replace(/[^a-zA-Z0-9_-]/g, '_');
      const res = await api.registerAccount({
        full_name: fullName.trim(),
        username: derivedUsername,
        email: email.trim(),
        password: signupPassword,
        github_link: githubLink.trim(),
      });
      onAuthenticated(res.user);
    } catch (err: any) {
      setError(err?.message || 'Unable to create account.');
    } finally {
      setLoading(false);
    }
  };

  const handleForgotPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    setLoading(true);
    try {
      const res = await api.forgotPassword(recoveryEmail);
      setRecoveryToken(res.recovery_token);
      setMode('reset');
      setNotice(
        `Recovery code issued (expires in ${res.expires_in_minutes} mins): ${res.recovery_token}`
      );
    } catch (err: any) {
      setError(err?.message || 'Could not process recovery request.');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    setLoading(true);
    try {
      await api.resetPassword(recoveryEmail, recoveryToken, newPassword);
      setMode('signin');
      setIdentifier(recoveryEmail);
      setNotice('Password reset successfully. Please sign in with your new password.');
    } catch (err: any) {
      setError(err?.message || 'Failed to reset password.');
    } finally {
      setLoading(false);
    }
  };

  const handleGithubButtonClick = () => {
    setError(null);
    if (githubOauthConfigured) {
      window.location.href = api.getGithubOAuthUrl();
      return;
    }
    setMode('signup');
    setNotice(
      'Enter your GitHub profile or repository URL below to link GitHub directly with your new account.'
    );
  };

  return (
    <div className="mc-gui min-h-screen bg-[#18130F] text-[#F4EFE6] flex items-center justify-center p-4 sm:p-8 relative overflow-hidden">
      <div className="w-full max-w-5xl grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch relative z-10">
        {/* Left Brand & Value Proposition */}
        <div className="lg:col-span-5 bg-slate-900/75 border border-slate-800 rounded-2xl p-8 flex flex-col justify-between shadow-2xl">
          <div className="space-y-6">
            <div className="flex items-center space-x-3">
              <img
                src="/agentcraft/portraits/marlow.png"
                alt="Marlow"
                className="w-12 h-12 border-2 border-[#C9A227] bg-[#14100D]"
                style={{ imageRendering: 'pixelated' }}
              />
              <div>
                <div className="flex items-center space-x-2">
                  <span className="text-xl font-extrabold tracking-wider text-white font-mc">MARLOW AI</span>
                  <span className="text-[10px] px-2 py-0.5 bg-[#332A22] text-amber-300 border border-[#C9A227] font-mono">
                    MINECRAFT HQ
                  </span>
                </div>
                <p className="text-xs text-cyan-400 font-medium">Your AI Software Development Organization.</p>
              </div>
            </div>

            <div className="space-y-2.5">
              <h1 className="text-2xl font-bold text-white leading-snug">
                Build with AI. <span className="text-indigo-400">Watch Agents Work Live.</span> Deliver with Intelligence.
              </h1>
              <p className="text-sm text-slate-400 leading-relaxed">
                Orchestrate 18 autonomous engineering specialists across 8 departments, watch them walk and code inside a Minecraft-style headquarters, and ship verified software.
              </p>
            </div>

            <div className="space-y-3 pt-2">
              <div className="flex items-start space-x-3 p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80">
                <Sparkles className="w-5 h-5 text-indigo-400 shrink-0 mt-0.5" />
                <div>
                  <div className="text-xs font-semibold text-white">Isolated Multi-Project Workspaces</div>
                  <div className="text-xs text-slate-400 mt-0.5">
                    Every project keeps its own codebase, agent memory, chat threads, tests, and analytics.
                  </div>
                </div>
              </div>

              <div className="flex items-start space-x-3 p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80">
                <GitHubMark className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
                <div>
                  <div className="text-xs font-semibold text-white">GitHub Link & Worktree Isolation</div>
                  <div className="text-xs text-slate-400 mt-0.5">
                    Connect your GitHub profile or repo URL while Clover &amp; Rowan isolate every bug repair branch.
                  </div>
                </div>
              </div>

              <div className="flex items-start space-x-3 p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80">
                <ShieldCheck className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <div className="text-xs font-semibold text-white">Human-in-the-Loop Governance</div>
                  <div className="text-xs text-slate-400 mt-0.5">
                    Supervised, Balanced, and Autonomous operating modes with explicit approval gates.
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-6 mt-6 border-t border-slate-800 flex items-center justify-between text-[11px] text-slate-500 font-mono">
            <span>18 Agents &bull; 8 Depts &bull; Minecraft HQ</span>
            <span>GitHub Required</span>
          </div>
        </div>

        {/* Right Authentication Card */}
        <div className="lg:col-span-7 bg-slate-900/90 backdrop-blur-xl border border-slate-800 rounded-2xl p-7 sm:p-8 shadow-2xl flex flex-col justify-between">
          <div>
            {/* Navigation Tabs between Sign In and Create Account */}
            {(mode === 'signin' || mode === 'signup') && (
              <div className="grid grid-cols-2 p-1 rounded-xl bg-slate-950 border border-slate-800 mb-6">
                <button
                  type="button"
                  onClick={() => {
                    setMode('signin');
                    setError(null);
                    setNotice(null);
                  }}
                  className={`flex items-center justify-center space-x-2 py-2.5 rounded-lg text-sm font-semibold transition-all cursor-pointer ${
                    mode === 'signin'
                      ? 'bg-gradient-to-r from-indigo-600 to-cyan-600 text-white shadow-md'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <LogIn className="w-4 h-4" />
                  <span>Login</span>
                </button>

                <button
                  type="button"
                  onClick={() => {
                    setMode('signup');
                    setError(null);
                    setNotice(null);
                  }}
                  className={`flex items-center justify-center space-x-2 py-2.5 rounded-lg text-sm font-semibold transition-all cursor-pointer ${
                    mode === 'signup'
                      ? 'bg-gradient-to-r from-indigo-600 to-cyan-600 text-white shadow-md'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <UserPlus className="w-4 h-4" />
                  <span>Create Account</span>
                </button>
              </div>
            )}

            {/* Contextual Headings */}
            {mode === 'signin' && (
              <div className="mb-5">
                <h2 className="text-xl font-bold text-white">Welcome Back</h2>
                <p className="text-xs text-slate-400 mt-0.5">Sign in to access your Marlow AI workspace and projects.</p>
              </div>
            )}
            {mode === 'signup' && (
              <div className="mb-4">
                <h2 className="text-xl font-bold text-white">Create Your Operator Account</h2>
                <p className="text-xs text-slate-400 mt-0.5">Set up your profile and link your GitHub repository workspace.</p>
              </div>
            )}
            {(mode === 'forgot' || mode === 'reset') && (
              <div className="mb-5 flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold text-white">
                    {mode === 'forgot' ? 'Recover Password' : 'Set New Password'}
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    {mode === 'forgot'
                      ? 'Enter your registered email to issue a recovery token.'
                      : 'Verify your recovery token and set a strong password.'}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setMode('signin');
                    setError(null);
                    setNotice(null);
                  }}
                  className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 cursor-pointer"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Back to Login</span>
                </button>
              </div>
            )}

            {/* Alerts */}
            {error && (
              <div className="mb-4 p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start space-x-2.5 text-xs text-rose-300">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                <span>{error}</span>
              </div>
            )}

            {notice && (
              <div className="mb-4 p-3 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-start space-x-2.5 text-xs text-cyan-200 break-all">
                <Link2 className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5" />
                <span>{notice}</span>
              </div>
            )}

            {/* LOGIN FORM */}
            {mode === 'signin' && (
              <form onSubmit={handleSignIn} className="space-y-4">
                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1.5">
                    Email address or Username
                  </label>
                  <div className="relative">
                    <Mail className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      required
                      value={identifier}
                      onChange={(e) => setIdentifier(e.target.value)}
                      placeholder="architect@marlow.ai"
                      className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>

                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1.5">Password</label>
                  <div className="relative">
                    <Lock className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      value={loginPassword}
                      onChange={(e) => setLoginPassword(e.target.value)}
                      placeholder="Enter your password"
                      className="w-full pl-10 pr-10 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword((v) => !v)}
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200 cursor-pointer"
                    >
                      {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                <div className="flex items-center justify-between text-xs">
                  <label className="flex items-center space-x-2 text-slate-300 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={rememberMe}
                      onChange={(e) => setRememberMe(e.target.checked)}
                      className="rounded border-slate-700 bg-slate-950 text-indigo-500 focus:ring-0"
                    />
                    <span>Remember me (30 days)</span>
                  </label>

                  <button
                    type="button"
                    onClick={() => {
                      setRecoveryEmail(identifier.includes('@') ? identifier : '');
                      setMode('forgot');
                      setError(null);
                      setNotice(null);
                    }}
                    className="text-cyan-400 hover:text-cyan-300 font-medium cursor-pointer"
                  >
                    Forgot Password?
                  </button>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 disabled:opacity-60 text-white font-semibold text-sm shadow-lg shadow-indigo-500/20 transition-all cursor-pointer flex items-center justify-center space-x-2"
                >
                  <LogIn className="w-4 h-4" />
                  <span>{loading ? 'Signing In...' : 'Login'}</span>
                </button>

                <div className="text-center text-xs text-slate-400 pt-1">
                  New to Marlow AI?{' '}
                  <button
                    type="button"
                    onClick={() => setMode('signup')}
                    className="text-cyan-400 hover:text-cyan-300 font-semibold cursor-pointer"
                  >
                    Create an Account
                  </button>
                </div>
              </form>
            )}

            {/* SIGNUP FORM */}
            {mode === 'signup' && (
              <form onSubmit={handleCreateAccount} className="space-y-3">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-medium text-slate-300 block mb-1">Full Name</label>
                    <input
                      type="text"
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Jordan Taylor"
                      className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-medium text-slate-300 block mb-1">Username</label>
                    <div className="relative">
                      <User className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                      <input
                        type="text"
                        required
                        minLength={3}
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        placeholder="jtaylor"
                        className="w-full pl-9 pr-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                      />
                    </div>
                  </div>
                </div>

                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1">Email Address</label>
                  <div className="relative">
                    <Mail className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="email"
                      required
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="jordan@company.dev"
                      className="w-full pl-9 pr-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-medium text-slate-300 block mb-1">Password</label>
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      minLength={6}
                      value={signupPassword}
                      onChange={(e) => setSignupPassword(e.target.value)}
                      placeholder="Min. 6 characters"
                      className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-medium text-slate-300 block mb-1">Confirm Password</label>
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      minLength={6}
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      placeholder="Repeat password"
                      className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>

                {/* Compulsory GitHub Link Connection */}
                <div className="p-3 rounded-xl bg-slate-950/90 border border-cyan-500/35 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <label className="text-xs font-semibold text-slate-200 flex items-center gap-2">
                      <GitHubMark className="w-4 h-4 text-cyan-400" />
                      <span>
                        GitHub Link Connection <span className="text-rose-400">* Compulsory</span>
                      </span>
                    </label>
                    {parsedGithub ? (
                      <span className="text-[11px] font-mono text-emerald-400 flex items-center gap-1">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        @{parsedGithub.username}
                        {parsedGithub.repo ? `/${parsedGithub.repo}` : ''}
                      </span>
                    ) : (
                      <span className="text-[10px] font-mono text-amber-400">Required</span>
                    )}
                  </div>
                  <div className="relative">
                    <Link2 className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      required
                      value={githubLink}
                      onChange={(e) => setGithubLink(e.target.value)}
                      placeholder="https://github.com/username or https://github.com/user/repo"
                      className="w-full pl-9 pr-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs font-mono text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
                    />
                  </div>
                </div>

                {/* Terms & Privacy Checkbox */}
                <label className="flex items-start space-x-2 text-xs text-slate-400 cursor-pointer pt-1">
                  <input
                    type="checkbox"
                    checked={acceptedTerms}
                    onChange={(e) => setAcceptedTerms(e.target.checked)}
                    className="mt-0.5 rounded border-slate-700 bg-slate-950 text-indigo-500"
                  />
                  <span>
                    I agree to the{' '}
                    <button
                      type="button"
                      onClick={() => setShowLegalModal('terms')}
                      className="text-cyan-400 hover:underline cursor-pointer"
                    >
                      Terms of Service
                    </button>{' '}
                    and{' '}
                    <button
                      type="button"
                      onClick={() => setShowLegalModal('privacy')}
                      className="text-cyan-400 hover:underline cursor-pointer"
                    >
                      Privacy Policy
                    </button>
                    .
                  </span>
                </label>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 disabled:opacity-60 text-white font-semibold text-sm shadow-lg shadow-indigo-500/20 transition-all cursor-pointer flex items-center justify-center space-x-2"
                >
                  <UserPlus className="w-4 h-4" />
                  <span>{loading ? 'Creating Account...' : 'Create Account'}</span>
                </button>

                <div className="text-center text-xs text-slate-400">
                  Already have an account?{' '}
                  <button
                    type="button"
                    onClick={() => setMode('signin')}
                    className="text-cyan-400 hover:text-cyan-300 font-semibold cursor-pointer"
                  >
                    Login
                  </button>
                </div>
              </form>
            )}

            {/* FORGOT PASSWORD FORM */}
            {mode === 'forgot' && (
              <form onSubmit={handleForgotPassword} className="space-y-4">
                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1.5">
                    Registered Email Address
                  </label>
                  <input
                    type="email"
                    required
                    value={recoveryEmail}
                    onChange={(e) => setRecoveryEmail(e.target.value)}
                    placeholder="jordan@company.dev"
                    className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-white font-semibold text-sm cursor-pointer flex items-center justify-center space-x-2"
                >
                  <KeyRound className="w-4 h-4" />
                  <span>{loading ? 'Issuing Recovery Token...' : 'Request Recovery Token'}</span>
                </button>
              </form>
            )}

            {/* RESET PASSWORD FORM */}
            {mode === 'reset' && (
              <form onSubmit={handleResetPassword} className="space-y-4">
                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1">Recovery Token</label>
                  <input
                    type="text"
                    required
                    value={recoveryToken}
                    onChange={(e) => setRecoveryToken(e.target.value)}
                    className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm font-mono text-white"
                  />
                </div>
                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1">New Password</label>
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    placeholder="Min. 6 characters"
                    className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
                  />
                </div>
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-white font-semibold text-sm cursor-pointer"
                >
                  {loading ? 'Updating Password...' : 'Reset Password'}
                </button>
              </form>
            )}
          </div>

          {/* OAuth & Provider Connections Footer */}
          {(mode === 'signin' || mode === 'signup') && (
            <div className="mt-5 pt-4 border-t border-slate-800 space-y-2.5">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <button
                  type="button"
                  onClick={handleGithubButtonClick}
                  className="py-2.5 px-3 rounded-xl bg-slate-950 hover:bg-slate-800 border border-slate-700 text-white text-xs font-medium transition-all cursor-pointer flex items-center justify-center space-x-2"
                >
                  <GitHubMark className="w-4 h-4" />
                  <span>{githubOauthConfigured ? 'Continue with GitHub' : 'Connect GitHub Link'}</span>
                </button>

                {googleOauthConfigured ? (
                  <button
                    type="button"
                    onClick={() => setNotice('Google OAuth configured! Complete sign-in on redirect.')}
                    className="py-2.5 px-3 rounded-xl bg-slate-950 hover:bg-slate-800 border border-slate-700 text-white text-xs font-medium transition-all cursor-pointer flex items-center justify-center space-x-2"
                  >
                    <GoogleMark className="w-4 h-4" />
                    <span>Continue with Google</span>
                  </button>
                ) : (
                  <div
                    className="py-2.5 px-3 rounded-xl bg-slate-950/40 border border-slate-800 text-slate-500 text-xs flex items-center justify-center space-x-2"
                    title="Configure GOOGLE_CLIENT_ID in .env to enable Google Sign-In"
                  >
                    <GoogleMark className="w-4 h-4 opacity-50" />
                    <span>Google SSO (Not configured)</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Terms / Privacy Modal */}
      {showLegalModal && (
        <div className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="w-full max-w-lg bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-base font-bold text-white">
                {showLegalModal === 'terms' ? 'Terms of Service' : 'Privacy Policy'}
              </h3>
              <button
                onClick={() => setShowLegalModal(null)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="text-xs text-slate-300 space-y-2 leading-relaxed max-h-64 overflow-y-auto">
              {showLegalModal === 'terms' ? (
                <>
                  <p>Marlow AI executes multi-agent software engineering inside sandboxed workspace directories and isolated Git worktrees.</p>
                  <p>Human operators retain full decision-gate authority over protected branch merges, production deployments, and security exceptions.</p>
                </>
              ) : (
                <>
                  <p>User account credentials are encrypted using salted PBKDF2-HMAC-SHA256 hashing. Plaintext passwords are never stored.</p>
                  <p>Each project workspace, AI conversation, and source directory is strictly isolated to its owning user account.</p>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
