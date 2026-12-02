import React, { useState } from 'react';
import { AlertCircle, Rocket, Shield, Sparkles } from 'lucide-react';
import { api } from '../services/api';
import { GitHubRepoItem, OperatingMode, Project, UserAccount } from '../types';
import { GitHubMark } from './AuthPage';
import { GitHubReposPanel } from './GitHubReposPanel';

interface NewProjectViewProps {
  user: UserAccount;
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
  onProjectCreated: (project: Project, defaultConversationId: string) => void;
  onCancel: () => void;
}

export const NewProjectView: React.FC<NewProjectViewProps> = ({
  user,
  githubRepos = [],
  githubReposLoading = false,
  importingRepoUrl = null,
  onRefreshGithubRepos,
  onImportGithubRepo,
  onProjectCreated,
  onCancel,
}) => {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [operatingMode, setOperatingMode] = useState<OperatingMode>('autonomous');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.createProject({
        name: name.trim(),
        description: description.trim(),
        category: 'Web Application',
        language: 'Python',
        tech_stack: 'FastAPI, React, PostgreSQL',
        project_type: 'Full-Stack Application',
        github_repo: user.github_repo_url || user.github_profile_url || undefined,
        preferences: '',
        operating_mode: operatingMode,
      });
      onProjectCreated(res.project, res.default_conversation_id);
    } catch (err: any) {
      setError(err?.message || 'Failed to create project.');
    } finally {
      setLoading(false);
    }
  };

  const modes: { id: OperatingMode; title: string; desc: string }[] = [
    {
      id: 'supervised',
      title: 'Supervised Mode',
      desc: 'Agents plan and ask explicit human approval before code execution.',
    },
    {
      id: 'balanced',
      title: 'Balanced Mode',
      desc: 'Team builds & tests smoothly while gating merges.',
    },
    {
      id: 'autonomous',
      title: 'Autonomous Mode',
      desc: 'Full iterative build, test & repair execution.',
    },
  ];

  const githubDisplay = user.github_username
    ? `@${user.github_username}`
    : (user.github_repo_url || user.github_profile_url || 'GitHub Connected');

  return (
    <div className="min-h-[calc(100vh-8rem)] flex items-center justify-center py-6 px-2">
      <div className="w-full max-w-3xl space-y-6">
        {/* ChatGPT-style Centered Welcome Header */}
        <div className="text-center space-y-3">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-xs font-mono text-indigo-300">
            <Sparkles className="w-3.5 h-3.5 text-amber-300" />
            <span>MARLOW AI &bull; AgentCraft 3D Engineering Team</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-bold text-white tracking-tight">
            What would you like to build today?
          </h1>
          <p className="text-sm text-slate-400 max-w-xl mx-auto">
            Name your project and describe your requirements. Marlow&apos;s autonomous studio team will spin up, architect, code, and test in real time.
          </p>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center space-x-2.5 text-xs text-rose-300">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Streamlined Project Creation Card */}
        <form
          onSubmit={handleSubmit}
          className="bg-slate-900/85 border border-slate-800 rounded-3xl p-6 sm:p-7 space-y-5 shadow-2xl"
        >
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1.5">
              Project Name <span className="text-rose-400">*</span>
            </label>
            <input
              type="text"
              required
              minLength={2}
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. The Cherish & Co, E-commerce Store, Portfolio..."
              className="w-full px-4 py-3 rounded-2xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1.5">
              Project Requirements &amp; Description <span className="text-rose-400">*</span>
            </label>
            <textarea
              required
              minLength={5}
              rows={4}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe what you want to build. Specify pages, features, data, or design preferences (static showcase, dynamic web app, finance dashboard, e-commerce, etc.). Marlow will autonomously architect and generate the complete multi-page suite."
              className="w-full px-4 py-3 rounded-2xl bg-slate-950 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 resize-none"
            />
          </div>

          {/* Connected GitHub Indicator + Operating Mode Selector */}
          <div className="pt-1 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-800 text-[11px] font-mono text-slate-300">
                <GitHubMark className="w-3.5 h-3.5 text-cyan-400" />
                <span className="truncate max-w-[220px]">
                  {githubDisplay}
                </span>
                <span className="text-emerald-400 font-semibold">&bull; Linked</span>
              </div>

              <div className="text-[11px] font-mono text-slate-400 flex items-center gap-1.5">
                <Shield className="w-3.5 h-3.5 text-emerald-400" />
                <span>Operating Mode</span>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
              {modes.map((m) => (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => setOperatingMode(m.id)}
                  className={`p-3 rounded-xl border text-left cursor-pointer transition-all ${
                    operatingMode === m.id
                      ? 'bg-indigo-500/15 border-indigo-500 text-white shadow-sm shadow-indigo-900/50'
                      : 'bg-slate-950/60 border-slate-800 text-slate-400 hover:border-slate-700'
                  }`}
                >
                  <div className="text-xs font-bold text-white">{m.title}</div>
                  <div className="text-[11px] mt-0.5 text-slate-400">{m.desc}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-between pt-2">
            <button
              type="button"
              onClick={onCancel}
              className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
            >
              Back to Dashboard
            </button>

            <button
              type="submit"
              disabled={loading}
              className="px-6 py-3 rounded-2xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 disabled:opacity-60 text-white text-sm font-semibold shadow-lg shadow-indigo-500/25 cursor-pointer flex items-center space-x-2"
            >
              <Rocket className="w-4 h-4" />
              <span>{loading ? 'Starting Project & Team...' : 'Start Project'}</span>
            </button>
          </div>
        </form>

        {onImportGithubRepo && (
          <GitHubReposPanel
            username={user.github_username}
            repos={githubRepos}
            loading={githubReposLoading}
            importingRepoUrl={importingRepoUrl}
            compact
            onRefresh={onRefreshGithubRepos}
            onImportRepo={onImportGithubRepo}
          />
        )}
      </div>
    </div>
  );
};
