import React, { useState } from 'react';
import { FolderKanban, FolderPlus, Play, Search, Trash2 } from 'lucide-react';
import { GitHubRepoItem, Project } from '../types';
import { GitHubMark } from './AuthPage';
import { GitHubReposPanel } from './GitHubReposPanel';

interface MyProjectsViewProps {
  projects: Project[];
  githubUsername?: string | null;
  githubRepos?: GitHubRepoItem[];
  githubReposLoading?: boolean;
  importingRepoUrl?: string | null;
  githubSyncNotice?: string | null;
  onRefreshGithubRepos?: () => Promise<void> | void;
  onImportGithubRepo?: (payload: {
    repo_url: string;
    name?: string;
    description?: string;
    language?: string;
  }) => Promise<void>;
  onOpenProject: (projectId: string) => void;
  onDeleteProject?: (projectId: string) => Promise<void>;
  onNewProject: () => void;
}

export const MyProjectsView: React.FC<MyProjectsViewProps> = ({
  projects,
  githubUsername,
  githubRepos = [],
  githubReposLoading = false,
  importingRepoUrl = null,
  githubSyncNotice = null,
  onRefreshGithubRepos,
  onImportGithubRepo,
  onOpenProject,
  onDeleteProject,
  onNewProject,
}) => {
  const [filter, setFilter] = useState('');
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const visible = projects.filter(
    (p) =>
      p.name.toLowerCase().includes(filter.toLowerCase()) ||
      p.description.toLowerCase().includes(filter.toLowerCase()) ||
      p.language.toLowerCase().includes(filter.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <FolderKanban className="w-5 h-5 text-cyan-400" />
            My Isolated Projects
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Each workspace isolates its own codebase, agent memory, conversations, tests, and approvals.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              placeholder="Filter projects..."
              className="pl-8 pr-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white focus:outline-none focus:border-indigo-500"
            />
          </div>

          <button
            onClick={onNewProject}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-white text-xs font-semibold flex items-center space-x-1.5 cursor-pointer"
          >
            <FolderPlus className="w-4 h-4" />
            <span>New Project</span>
          </button>
        </div>
      </div>

      {visible.length === 0 ? (
        <div className="bg-slate-900/50 border border-dashed border-slate-800 rounded-2xl p-12 text-center space-y-3">
          <FolderKanban className="w-10 h-10 text-slate-500 mx-auto" />
          <div className="text-base font-semibold text-white">No matching projects</div>
          <p className="text-xs text-slate-400 max-w-md mx-auto">
            Create a dedicated software engineering project to spin up isolated agent workflows and chat with Marlow.
          </p>
          <button
            onClick={onNewProject}
            className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold cursor-pointer"
          >
            Create New Project
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {visible.map((p) => (
            <div
              key={p.id}
              className="bg-slate-900/75 border border-slate-800 hover:border-indigo-500/40 rounded-2xl p-5 flex flex-col justify-between space-y-4 transition-all shadow-lg"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <h2 className="text-base font-bold text-white">{p.name}</h2>
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-mono uppercase bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                    {p.status}
                  </span>
                </div>

                <p className="text-xs text-slate-400 line-clamp-3 leading-relaxed">{p.description}</p>

                <div className="flex flex-wrap gap-1.5 text-[11px] font-mono">
                  <span className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-cyan-300">
                    {p.language}
                  </span>
                  <span className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-slate-300">
                    {p.operating_mode}
                  </span>
                  {p.github_repo && (
                    <span className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-emerald-300 flex items-center gap-1">
                      <GitHubMark className="w-3 h-3" /> GitHub
                    </span>
                  )}
                </div>
              </div>

              <div className="space-y-3 pt-2 border-t border-slate-800/80">
                <div className="space-y-1">
                  <div className="flex justify-between text-[11px] font-mono text-slate-400">
                    <span>{p.tech_stack}</span>
                    <span>{p.progress}%</span>
                  </div>
                  <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-indigo-500 to-cyan-400"
                      style={{ width: `${Math.max(5, Math.min(100, p.progress))}%` }}
                    />
                  </div>
                </div>

                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] text-slate-500 font-mono">
                    {new Date(p.created_at).toLocaleDateString()}
                  </span>
                  <div className="flex items-center gap-1.5">
                    {onDeleteProject && (
                      confirmDeleteId === p.id ? (
                        <>
                          <button
                            type="button"
                            onClick={() => setConfirmDeleteId(null)}
                            className="px-2.5 py-2 rounded-xl bg-slate-800 text-slate-300 text-xs cursor-pointer"
                          >
                            Cancel
                          </button>
                          <button
                            type="button"
                            disabled={deletingId === p.id}
                            onClick={async () => {
                              setDeletingId(p.id);
                              try {
                                await onDeleteProject(p.id);
                              } finally {
                                setDeletingId(null);
                                setConfirmDeleteId(null);
                              }
                            }}
                            className="px-3 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold cursor-pointer disabled:opacity-50"
                          >
                            {deletingId === p.id ? 'Deleting...' : 'Confirm'}
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          onClick={() => setConfirmDeleteId(p.id)}
                          title={`Delete ${p.name}`}
                          className="p-2 rounded-xl bg-slate-950 hover:bg-rose-950/70 border border-slate-800 hover:border-rose-600/60 text-slate-400 hover:text-rose-400 cursor-pointer"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      )
                    )}
                    <button
                      onClick={() => onOpenProject(p.id)}
                      className="px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white text-xs font-semibold flex items-center space-x-1.5 cursor-pointer"
                    >
                      <Play className="w-3.5 h-3.5" />
                      <span>Open Workspace</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {githubSyncNotice && (
        <div className="p-3 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-xs text-cyan-200 font-mono">
          {githubSyncNotice}
        </div>
      )}

      {onImportGithubRepo && (
        <GitHubReposPanel
          username={githubUsername}
          repos={githubRepos}
          loading={githubReposLoading}
          importingRepoUrl={importingRepoUrl}
          projects={projects}
          onRefresh={onRefreshGithubRepos}
          onImportRepo={onImportGithubRepo}
          onOpenProject={onOpenProject}
        />
      )}
    </div>
  );
};
