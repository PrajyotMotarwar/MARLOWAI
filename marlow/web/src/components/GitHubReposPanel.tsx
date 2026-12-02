import React, { useState } from 'react';
import {
  AlertCircle,
  Download,
  ExternalLink,
  GitBranch,
  Play,
  RefreshCw,
  Star,
} from 'lucide-react';
import { GitHubRepoItem, Project } from '../types';
import { GitHubMark } from './AuthPage';

interface GitHubReposPanelProps {
  username?: string | null;
  repos: GitHubRepoItem[];
  loading?: boolean;
  importingRepoUrl?: string | null;
  projects?: Project[];
  compact?: boolean;
  onRefresh?: () => Promise<void> | void;
  onImportRepo: (payload: {
    repo_url: string;
    name?: string;
    description?: string;
    language?: string;
  }) => Promise<void>;
  onOpenProject?: (projectId: string) => void;
}

export const GitHubReposPanel: React.FC<GitHubReposPanelProps> = ({
  username,
  repos,
  loading = false,
  importingRepoUrl = null,
  projects = [],
  compact = false,
  onRefresh,
  onImportRepo,
  onOpenProject,
}) => {
  const [customUrl, setCustomUrl] = useState('');
  const [error, setError] = useState<string | null>(null);

  const handleImport = async (payload: {
    repo_url: string;
    name?: string;
    description?: string;
    language?: string;
  }) => {
    setError(null);
    try {
      await onImportRepo(payload);
    } catch (err: any) {
      setError(err?.message || 'Failed to pull repository from GitHub.');
    }
  };

  const handlePullCustom = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!customUrl.trim()) return;
    await handleImport({ repo_url: customUrl.trim() });
    setCustomUrl('');
  };

  return (
    <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center space-x-2.5">
          <div className="w-8 h-8 rounded-xl bg-cyan-500/15 border border-cyan-500/30 flex items-center justify-center">
            <GitHubMark className="w-4 h-4 text-cyan-300" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <span>Pulled GitHub Repositories</span>
              {username && (
                <span className="text-[11px] font-mono text-cyan-300 bg-slate-950 border border-slate-800 px-2 py-0.5 rounded">
                  @{username}
                </span>
              )}
            </h3>
            <p className="text-[11px] text-slate-400">
              Pull any repository directly from your linked GitHub account into an isolated workspace.
            </p>
          </div>
        </div>

        {onRefresh && (
          <button
            type="button"
            onClick={() => onRefresh()}
            disabled={loading}
            className="px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs font-medium text-slate-200 flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin text-cyan-400' : ''}`} />
            <span>{loading ? 'Pulling...' : 'Sync Repos'}</span>
          </button>
        )}
      </div>

      {/* Direct Repo URL Pull Bar */}
      <form onSubmit={handlePullCustom} className="flex flex-col sm:flex-row gap-2">
        <div className="relative flex-1">
          <GitBranch className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={customUrl}
            onChange={(e) => setCustomUrl(e.target.value)}
            placeholder="Paste any GitHub repo link to pull (e.g. https://github.com/user/repo)"
            className="w-full pl-9 pr-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs font-mono text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
          />
        </div>
        <button
          type="submit"
          disabled={!customUrl.trim() || importingRepoUrl !== null}
          className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white text-xs font-semibold flex items-center justify-center gap-1.5 cursor-pointer shrink-0"
        >
          <Download className="w-3.5 h-3.5" />
          <span>{importingRepoUrl === customUrl.trim() ? 'Cloning...' : 'Pull Repo URL'}</span>
        </button>
      </form>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center gap-2 text-xs text-rose-300">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading && repos.length === 0 ? (
        <div className="py-6 text-center text-xs font-mono text-slate-400 border border-dashed border-slate-800 rounded-xl">
          Fetching public repositories for @{username || 'github'}...
        </div>
      ) : repos.length === 0 ? (
        <div className="py-6 px-4 text-center text-xs text-slate-400 border border-dashed border-slate-800 rounded-xl">
          No public repositories returned yet for <span className="font-mono text-cyan-300">@{username}</span>. Click{' '}
          <strong className="text-white">Sync Repos</strong> or paste a repository URL above to pull it now.
        </div>
      ) : (
        <div
          className={`grid gap-3 ${
            compact ? 'grid-cols-1 max-h-[300px]' : 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3 max-h-[380px]'
          } overflow-y-auto pr-1`}
        >
          {repos.map((repo) => {
            const existing = projects.find(
              (p) => p.github_repo && p.github_repo.toLowerCase() === repo.html_url.toLowerCase()
            );
            const busy = importingRepoUrl === repo.html_url;
            return (
              <div
                key={repo.id || repo.full_name}
                className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 hover:border-cyan-500/40 flex flex-col justify-between gap-3 transition-all"
              >
                <div className="space-y-1.5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <div className="text-xs font-bold text-white truncate">{repo.name}</div>
                      <div className="text-[10px] font-mono text-slate-500 truncate">{repo.full_name}</div>
                    </div>
                    <a
                      href={repo.html_url}
                      target="_blank"
                      rel="noreferrer"
                      title="Open on GitHub"
                      className="text-slate-400 hover:text-cyan-300 shrink-0"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  </div>

                  {repo.description && (
                    <p className="text-[11px] text-slate-400 line-clamp-2">{repo.description}</p>
                  )}

                  <div className="flex items-center gap-2 text-[10px] font-mono text-slate-400">
                    {repo.language && repo.language !== 'Unknown' && (
                      <span className="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800 text-cyan-300">
                        {repo.language}
                      </span>
                    )}
                    <span className="flex items-center gap-1">
                      <Star className="w-3 h-3 text-amber-400" />
                      {repo.stargazers_count}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-2 pt-1 border-t border-slate-800/80">
                  {existing && onOpenProject ? (
                    <>
                      <button
                        type="button"
                        onClick={() => onOpenProject(existing.id)}
                        className="flex-1 px-2.5 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/35 border border-emerald-500/40 text-emerald-300 text-[11px] font-semibold flex items-center justify-center gap-1 cursor-pointer"
                      >
                        <Play className="w-3 h-3" />
                        <span>Open Pulled</span>
                      </button>
                      <button
                        type="button"
                        disabled={busy || importingRepoUrl !== null}
                        onClick={() =>
                          handleImport({
                            repo_url: repo.html_url,
                            name: repo.name,
                            description: repo.description || undefined,
                            language: repo.language !== 'Unknown' ? repo.language : undefined,
                          })
                        }
                        title="Pull latest commits"
                        className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-[11px] font-mono cursor-pointer disabled:opacity-50"
                      >
                        {busy ? '...' : 'Pull'}
                      </button>
                    </>
                  ) : (
                    <button
                      type="button"
                      disabled={busy || importingRepoUrl !== null}
                      onClick={() =>
                        handleImport({
                          repo_url: repo.html_url,
                          name: repo.name,
                          description: repo.description || undefined,
                          language: repo.language !== 'Unknown' ? repo.language : undefined,
                        })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-[11px] font-semibold flex items-center justify-center gap-1.5 cursor-pointer"
                    >
                      <Download className="w-3 h-3" />
                      <span>{busy ? 'Cloning Repo...' : 'Pull into Workspace'}</span>
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
