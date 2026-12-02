import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  KeyRound,
  Moon,
  Shield,
  Sliders,
  Sun,
  UserCheck,
  XCircle,
} from 'lucide-react';
import { api } from '../services/api';
import { GitHubRepoItem, SystemSettingsStatus, UserAccount } from '../types';
import { AccountProfileView } from './AccountProfileView';

export type SettingsSubTab = 'profile' | 'account' | 'api-keys' | 'preferences' | 'security';

interface SettingsViewProps {
  user: UserAccount;
  initialSubTab?: SettingsSubTab;
  theme: 'dark' | 'light';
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
  onToggleTheme: () => void;
  onUserUpdated: (user: UserAccount) => void;
  onSignOut: () => void;
}

export const SettingsView: React.FC<SettingsViewProps> = ({
  user,
  initialSubTab = 'profile',
  theme,
  githubRepos = [],
  githubReposLoading = false,
  importingRepoUrl = null,
  onRefreshGithubRepos,
  onImportGithubRepo,
  onToggleTheme,
  onUserUpdated,
  onSignOut,
}) => {
  const [subTab, setSubTab] = useState<SettingsSubTab>(initialSubTab);
  const [fullName, setFullName] = useState(user.full_name);
  const [role, setRole] = useState(user.role);
  const [profileNotice, setProfileNotice] = useState<string | null>(null);
  const [sysStatus, setSysStatus] = useState<SystemSettingsStatus | null>(null);

  useEffect(() => {
    setSubTab(initialSubTab);
  }, [initialSubTab]);

  useEffect(() => {
    api.getSettingsStatus().then(setSysStatus).catch(() => {});
  }, []);

  const tabs: { id: SettingsSubTab; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { id: 'profile', label: 'Profile', icon: UserCheck },
    { id: 'account', label: 'Account & GitHub', icon: Shield },
    { id: 'api-keys', label: 'API Keys', icon: KeyRound },
    { id: 'preferences', label: 'Preferences', icon: Sliders },
    { id: 'security', label: 'Security', icon: Shield },
  ];

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    const updated = await api.updateProfile(fullName, role);
    onUserUpdated(updated);
    setProfileNotice('Profile saved.');
    setTimeout(() => setProfileNotice(null), 2000);
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-white">Platform &amp; Account Settings</h1>
          <p className="text-xs text-slate-400 mt-1">
            Configure your user profile, GitHub integration, provider keys, theme, and security posture.
          </p>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {tabs.map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                onClick={() => setSubTab(t.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 cursor-pointer ${
                  subTab === t.id
                    ? 'bg-indigo-600 text-white'
                    : 'bg-slate-950 text-slate-400 hover:text-white border border-slate-800'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{t.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {subTab === 'profile' && (
        <form onSubmit={handleSaveProfile} className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4 max-w-xl">
          <h2 className="text-base font-bold text-white">User Profile</h2>
          {profileNotice && (
            <div className="p-2.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-xs text-emerald-300 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" />
              <span>{profileNotice}</span>
            </div>
          )}

          <div>
            <label className="text-xs text-slate-300 block mb-1">Full Name</label>
            <input
              type="text"
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
            />
          </div>

          <div>
            <label className="text-xs text-slate-300 block mb-1">Organization Role</label>
            <input
              type="text"
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
            />
          </div>

          <div className="text-xs text-slate-400 font-mono">
            Account Handle: @{user.username} &bull; Email: {user.email}
          </div>

          <button
            type="submit"
            className="px-5 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-white text-xs font-semibold cursor-pointer"
          >
            Update Profile
          </button>
        </form>
      )}

      {subTab === 'account' && (
        <AccountProfileView
          user={user}
          githubRepos={githubRepos}
          githubReposLoading={githubReposLoading}
          importingRepoUrl={importingRepoUrl}
          onRefreshGithubRepos={onRefreshGithubRepos}
          onImportGithubRepo={onImportGithubRepo}
          onUserUpdated={onUserUpdated}
          onSignOut={onSignOut}
          onOpenAuthPage={() => onSignOut()}
        />
      )}

      {subTab === 'api-keys' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4">
          <div>
            <h2 className="text-base font-bold text-white">AI Provider &amp; OAuth Keys Status</h2>
            <p className="text-xs text-slate-400 mt-1">
              Environment keys are loaded safely from <code className="text-cyan-400">.env</code> on the backend. Secret values are never exposed in client responses.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            {[
              { label: 'Google Gemini API (GEMINI_API_KEY)', ok: sysStatus?.gemini_configured },
              { label: 'Hugging Face Inference (HF_TOKEN)', ok: sysStatus?.hf_configured },
              { label: 'GitHub OAuth App (GITHUB_CLIENT_ID)', ok: sysStatus?.github_oauth_configured },
              { label: 'Google SSO (GOOGLE_CLIENT_ID)', ok: sysStatus?.google_oauth_configured },
            ].map((item) => (
              <div
                key={item.label}
                className="p-4 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between"
              >
                <span className="font-mono text-slate-200">{item.label}</span>
                {item.ok ? (
                  <span className="text-emerald-400 flex items-center gap-1 font-mono font-bold">
                    <CheckCircle2 className="w-4 h-4" /> CONFIGURED
                  </span>
                ) : (
                  <span className="text-slate-500 flex items-center gap-1 font-mono">
                    <XCircle className="w-4 h-4" /> NOT SET
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {subTab === 'preferences' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4 max-w-xl">
          <h2 className="text-base font-bold text-white">Interface Theme &amp; Preferences</h2>
          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between">
            <div>
              <div className="text-sm font-semibold text-white">Color Theme</div>
              <div className="text-xs text-slate-400">Switch between Dark SaaS Obsidian and Light mode</div>
            </div>
            <button
              onClick={onToggleTheme}
              className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 cursor-pointer"
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-300" /> : <Moon className="w-4 h-4" />}
              <span>{theme === 'dark' ? 'Switch to Light' : 'Switch to Dark'}</span>
            </button>
          </div>
        </div>
      )}

      {subTab === 'security' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-3 text-xs">
          <h2 className="text-base font-bold text-white">Execution Sandboxing &amp; Git Safety Policies</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-slate-400 font-mono">WORKTREE ISOLATION</div>
              <div className="text-sm font-bold text-emerald-400 mt-1">
                {sysStatus?.git_isolate_worktrees ? 'ENABLED (.git/marlow_worktrees)' : 'DISABLED'}
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-slate-400 font-mono">HUMAN MERGE GATE</div>
              <div className="text-sm font-bold text-emerald-400 mt-1">
                {sysStatus?.require_human_merge_approval ? 'ENFORCED' : 'RELAXED'}
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-slate-400 font-mono">UNRESTRICTED BASH</div>
              <div className="text-sm font-bold text-cyan-400 mt-1">
                {sysStatus?.allow_unrestricted_bash ? 'ALLOWED' : 'BLOCKED (SANDBOXED)'}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
