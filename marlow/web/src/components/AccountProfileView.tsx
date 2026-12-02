import React, { useMemo, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  ExternalLink,
  GitBranch,
  Link2,
  LogOut,
  Mail,
  Shield,
  Unlink,
  UserCheck,
} from 'lucide-react';
import { api } from '../services/api';
import { GitHubRepoItem, UserAccount } from '../types';
import { GitHubMark, previewGithubHandle } from './AuthPage';
import { GitHubReposPanel } from './GitHubReposPanel';

interface AccountProfileViewProps {
  user: UserAccount | null;
  githubRepos?: GitHubRepoItem[];
  githubReposLoading?: boolean;
  importingRepoUrl?: string | null;
  onRefreshGithubRepos?: () => Promise<void> | void;
  onImportGithubRepo?: (payload: {
    repo_url: string;
    name?: string;
    description?: string;
    language?: string;
  }) => Promise<void>;
  onUserUpdated: (user: UserAccount) => void;
  onSignOut: () => void;
  onOpenAuthPage: (mode: 'signin' | 'signup') => void;
}

export const AccountProfileView: React.FC<AccountProfileViewProps> = ({
  user,
  githubRepos = [],
  githubReposLoading = false,
  importingRepoUrl = null,
  onRefreshGithubRepos,
  onImportGithubRepo,
  onUserUpdated,
  onSignOut,
  onOpenAuthPage,
}) => {
  const [githubInput, setGithubInput] = useState(
    user?.github_repo_url || user?.github_profile_url || ''
  );
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const preview = useMemo(() => previewGithubHandle(githubInput), [githubInput]);

  if (!user) {
    return (
      <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-8 max-w-2xl mx-auto text-center space-y-5">
        <div className="w-14 h-14 rounded-2xl bg-slate-800 border border-slate-700 mx-auto flex items-center justify-center">
          <GitHubMark className="w-7 h-7 text-cyan-400" />
        </div>
        <div className="space-y-2">
          <h2 className="text-xl font-bold text-white">You are viewing in Guest Preview Mode</h2>
          <p className="text-sm text-slate-400">
            Sign in or create an account to save your workspace identity and link your GitHub profile or repository URL to Marlow AI.
          </p>
        </div>
        <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
          <button
            onClick={() => onOpenAuthPage('signin')}
            className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-sm font-semibold cursor-pointer shadow-lg shadow-cyan-500/20"
          >
            Sign In
          </button>
          <button
            onClick={() => onOpenAuthPage('signup')}
            className="px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white text-sm font-semibold cursor-pointer"
          >
            Create Account & Link GitHub
          </button>
        </div>
      </div>
    );
  }

  const handleConnectGithub = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    setLoading(true);
    try {
      const res = await api.linkGithubAccount(githubInput);
      onUserUpdated(res.user);
      setStatusMessage(
        res.verified_via_api
          ? `Connected and verified @${res.user.github_username} via GitHub API.`
          : `Linked GitHub profile @${res.user.github_username}.`
      );
    } catch (err: any) {
      setErrorMessage(err?.message || 'Could not link GitHub account.');
    } finally {
      setLoading(false);
    }
  };

  const handleDisconnectGithub = async () => {
    setErrorMessage(null);
    setStatusMessage(null);
    setLoading(true);
    try {
      const res = await api.unlinkGithubAccount();
      onUserUpdated(res.user);
      setGithubInput('');
      setStatusMessage('GitHub link disconnected from your account.');
    } catch (err: any) {
      setErrorMessage(err?.message || 'Failed to disconnect GitHub link.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      {/* Header Card */}
      <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center space-x-4">
          {user.github_connected && user.github_avatar_url ? (
            <img
              src={user.github_avatar_url}
              alt={user.github_username || user.username}
              className="w-14 h-14 rounded-2xl border border-cyan-500/40 object-cover bg-slate-950"
            />
          ) : (
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-cyan-600 to-blue-600 flex items-center justify-center text-white font-bold text-xl">
              {user.full_name.charAt(0).toUpperCase()}
            </div>
          )}

          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-bold text-white">{user.full_name}</h1>
              <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-500/15 text-cyan-400 border border-cyan-500/30 font-mono">
                {user.role}
              </span>
            </div>
            <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400 mt-1">
              <span className="flex items-center gap-1 font-mono">
                <UserCheck className="w-3.5 h-3.5 text-slate-400" />@{user.username}
              </span>
              <span className="flex items-center gap-1">
                <Mail className="w-3.5 h-3.5 text-slate-400" />
                {user.email}
              </span>
            </div>
          </div>
        </div>

        <button
          onClick={onSignOut}
          className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-rose-500/20 hover:text-rose-300 border border-slate-700 hover:border-rose-500/40 text-slate-300 text-xs font-semibold flex items-center space-x-2 transition-all cursor-pointer self-start sm:self-center"
        >
          <LogOut className="w-4 h-4" />
          <span>Sign Out</span>
        </button>
      </div>

      {/* GitHub Link Connection Panel */}
      <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-center">
              <GitHubMark className="w-5 h-5 text-white" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white">GitHub Link Connection (Compulsory)</h2>
              <p className="text-xs text-slate-400">
                Required for account access, workspace entry, and project creation. Link your GitHub profile or repository URL below.
              </p>
            </div>
          </div>

          {user.github_connected ? (
            <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-mono font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 self-start">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>CONNECTED</span>
            </span>
          ) : (
            <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-mono font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30 self-start">
              <Shield className="w-3.5 h-3.5" />
              <span>REQUIRED</span>
            </span>
          )}
        </div>

        {/* Connected GitHub Summary Card */}
        {user.github_connected && user.github_profile_url && (
          <div className="p-4 rounded-xl bg-slate-950/80 border border-emerald-500/25 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-1.5">
              <div className="flex items-center space-x-2">
                <span className="text-sm font-semibold text-white">@{user.github_username}</span>
                {user.github_public_repos ? (
                  <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                    {user.github_public_repos} public repos
                  </span>
                ) : null}
              </div>

              {user.github_bio && (
                <p className="text-xs text-slate-400 max-w-xl">{user.github_bio}</p>
              )}

              <div className="flex flex-wrap items-center gap-4 pt-1 text-xs">
                <a
                  href={user.github_profile_url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-mono"
                >
                  <GitHubMark className="w-3.5 h-3.5" />
                  <span>{user.github_profile_url}</span>
                  <ExternalLink className="w-3 h-3" />
                </a>

                {user.github_repo_url && (
                  <a
                    href={user.github_repo_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-blue-400 hover:text-blue-300 flex items-center gap-1 font-mono"
                  >
                    <GitBranch className="w-3.5 h-3.5" />
                    <span>{user.github_repo_url}</span>
                    <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>
            </div>

            <button
              type="button"
              onClick={handleDisconnectGithub}
              disabled={loading}
              title="Disconnecting GitHub returns you to the mandatory GitHub Connection Gate until another link is provided."
              className="px-3.5 py-2 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/30 text-rose-300 text-xs font-medium flex items-center space-x-1.5 cursor-pointer shrink-0 self-start sm:self-center"
            >
              <Unlink className="w-3.5 h-3.5" />
              <span>Disconnect (Locks Workspace)</span>
            </button>
          </div>
        )}

        {/* Alerts */}
        {statusMessage && (
          <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center space-x-2 text-xs text-emerald-300">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{statusMessage}</span>
          </div>
        )}
        {errorMessage && (
          <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center space-x-2 text-xs text-rose-300">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMessage}</span>
          </div>
        )}

        {/* Link / Update Form */}
        <form onSubmit={handleConnectGithub} className="space-y-3">
          <div className="flex items-center justify-between">
            <label className="text-xs font-medium text-slate-300">
              {user.github_connected
                ? 'Update GitHub Profile or Repository URL'
                : 'Paste your GitHub Profile or Repository Link'}
            </label>
            {preview && (
              <span className="text-[11px] font-mono text-cyan-400">
                Detected: @{preview.username}
                {preview.repo ? ` / ${preview.repo}` : ''}
              </span>
            )}
          </div>

          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Link2 className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                required
                value={githubInput}
                onChange={(e) => setGithubInput(e.target.value)}
                placeholder="https://github.com/username or https://github.com/username/repo"
                className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-sm font-mono text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
              />
            </div>

            <button
              type="submit"
              disabled={loading || !githubInput.trim()}
              className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 disabled:opacity-60 text-white text-sm font-semibold flex items-center justify-center space-x-2 cursor-pointer shadow-md"
            >
              <GitHubMark className="w-4 h-4" />
              <span>{loading ? 'Linking...' : user.github_connected ? 'Update GitHub Link' : 'Connect GitHub'}</span>
            </button>
          </div>
        </form>
      </div>

      {user.github_connected && onImportGithubRepo && (
        <GitHubReposPanel
          username={user.github_username}
          repos={githubRepos}
          loading={githubReposLoading}
          importingRepoUrl={importingRepoUrl}
          onRefresh={onRefreshGithubRepos}
          onImportRepo={onImportGithubRepo}
        />
      )}
    </div>
  );
};
