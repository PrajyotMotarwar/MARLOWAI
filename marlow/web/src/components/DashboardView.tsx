import React, { useState } from 'react';
import {
  Activity,
  Bot,
  Boxes,
  CheckCircle2,
  Clock,
  FolderKanban,
  FolderPlus,
  Layers,
  MessageSquare,
  Play,
  Sparkles,
  Trash2,
  Users,
} from 'lucide-react';
import { Agent, Decision, GitHubRepoItem, Project, Task } from '../types';
import { GitHubReposPanel } from './GitHubReposPanel';

interface DashboardViewProps {
  agents: Agent[];
  tasks: Task[];
  projects: Project[];
  decisions: Decision[];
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
  onCreateNewProject: () => void;
  onStartConversation: () => void;
  onOpenHeadquarters: () => void;
  onViewAllAgents: () => void;
  onOpenProject: (projectId: string) => void;
  onDeleteProject?: (projectId: string) => Promise<void>;
  onOpenDecisions: () => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({
  agents,
  tasks,
  projects,
  decisions,
  githubUsername,
  githubRepos = [],
  githubReposLoading = false,
  importingRepoUrl = null,
  githubSyncNotice = null,
  onRefreshGithubRepos,
  onImportGithubRepo,
  onCreateNewProject,
  onStartConversation,
  onOpenHeadquarters,
  onViewAllAgents,
  onOpenProject,
  onDeleteProject,
  onOpenDecisions,
}) => {
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const activeProjects = projects.filter((p) => p.status === 'active' || p.status === 'planning');
  const completedProjects = projects.filter((p) => p.status === 'completed');
  const runningTasks = tasks.filter(
    (t) => t.status === 'doing' || t.status === 'review'
  );
  const activeAgents = agents.filter(
    (a) => !a.paused && a.state !== 'idle' && a.state !== 'done' && a.state !== 'completed'
  );
  const openDecisions = decisions.filter((d) => d.status === 'open');

  const statCards = [
    {
      label: 'Total Projects',
      value: projects.length,
      sub: 'User-isolated workspaces',
      icon: FolderKanban,
      color: 'text-indigo-400',
      bg: 'bg-indigo-500/10 border-indigo-500/20',
    },
    {
      label: 'Active Projects',
      value: activeProjects.length,
      sub: 'Planning or actively building',
      icon: Layers,
      color: 'text-cyan-400',
      bg: 'bg-cyan-500/10 border-cyan-500/20',
    },
    {
      label: 'Completed Projects',
      value: completedProjects.length,
      sub: 'Verified & delivered',
      icon: CheckCircle2,
      color: 'text-emerald-400',
      bg: 'bg-emerald-500/10 border-emerald-500/20',
    },
    {
      label: 'Running Tasks',
      value: runningTasks.length,
      sub: `${tasks.length} total tasks tracked`,
      icon: Clock,
      color: 'text-amber-400',
      bg: 'bg-amber-500/10 border-amber-500/20',
    },
    {
      label: 'Total AI Agents',
      value: agents.length || 18,
      sub: 'Across 8 engineering depts',
      icon: Bot,
      color: 'text-blue-400',
      bg: 'bg-blue-500/10 border-blue-500/20',
    },
    {
      label: 'Active Agents',
      value: activeAgents.length,
      sub: openDecisions.length > 0 ? `${openDecisions.length} pending human approvals` : 'Executing cleanly',
      icon: Activity,
      color: 'text-purple-400',
      bg: 'bg-purple-500/10 border-purple-500/20',
      onClick: openDecisions.length > 0 ? onOpenDecisions : undefined,
    },
  ];

  return (
    <div className="space-y-6">
      {/* Welcome Banner + Quick Actions */}
      <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-indigo-950/60 border border-slate-800 rounded-2xl p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-5 shadow-xl">
        <div className="space-y-1.5">
          <div className="inline-flex items-center space-x-2 px-2.5 py-0.5 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-[11px] font-mono text-indigo-300">
            <Sparkles className="w-3 h-3" />
            <span>Build with AI. Watch Agents Work Live. Deliver with Intelligence.</span>
          </div>
          <h1 className="text-2xl font-bold text-white">Welcome to Marlow AI</h1>
          <p className="text-sm text-slate-400">
            Your AI development organization is ready to build something amazing.
          </p>
        </div>

        <div className="flex flex-wrap gap-2.5">
          <button
            onClick={onCreateNewProject}
            className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white text-xs font-semibold flex items-center space-x-2 shadow-lg shadow-indigo-500/20 cursor-pointer"
          >
            <FolderPlus className="w-4 h-4" />
            <span>New Chat / Project</span>
          </button>
          <button
            onClick={onStartConversation}
            className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white text-xs font-semibold flex items-center space-x-2 cursor-pointer"
          >
            <MessageSquare className="w-4 h-4 text-cyan-400" />
            <span>Open Project Chat</span>
          </button>
          <button
            onClick={onOpenHeadquarters}
            className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white text-xs font-semibold flex items-center space-x-2 cursor-pointer"
          >
            <Boxes className="w-4 h-4 text-amber-300" />
            <span>Open AgentCraft 3D</span>
          </button>
          <button
            onClick={onViewAllAgents}
            className="px-4 py-2.5 rounded-xl bg-slate-950 hover:bg-slate-800 border border-slate-800 text-slate-200 text-xs font-semibold flex items-center space-x-2 cursor-pointer"
          >
            <Users className="w-4 h-4 text-emerald-400" />
            <span>View All Agents</span>
          </button>
        </div>
      </div>

      {/* 6 Overview Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              onClick={card.onClick}
              className={`p-4 rounded-xl border ${card.bg} transition-all ${
                card.onClick ? 'cursor-pointer hover:scale-[1.02]' : ''
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-slate-300">{card.label}</span>
                <Icon className={`w-4 h-4 ${card.color}`} />
              </div>
              <div className="text-2xl font-bold text-white font-mono">{card.value}</div>
              <div className="text-[11px] text-slate-400 mt-1 truncate">{card.sub}</div>
            </div>
          );
        })}
      </div>

      {/* Two-Column Recent Projects & Live AI Agent Activity */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        {/* Recent Projects */}
        <div className="xl:col-span-5 bg-slate-900/60 border border-slate-800 rounded-2xl p-5 flex flex-col space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-white">Recent Projects</h2>
              <p className="text-xs text-slate-400">Open a workspace or create a new project</p>
            </div>
            <button
              onClick={onCreateNewProject}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold cursor-pointer"
            >
              + New Project
            </button>
          </div>

          {projects.length === 0 ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center py-10 px-4 border border-dashed border-slate-800 rounded-xl space-y-3">
              <FolderPlus className="w-8 h-8 text-indigo-400" />
              <div className="space-y-1">
                <div className="text-sm font-semibold text-white">No projects created yet</div>
                <div className="text-xs text-slate-400">
                  Launch your first software workspace and coordinate Marlow&apos;s 18-agent studio.
                </div>
              </div>
              <button
                onClick={onCreateNewProject}
                className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold cursor-pointer"
              >
                Create First Project
              </button>
            </div>
          ) : (
            <div className="space-y-3 max-h-[420px] overflow-y-auto pr-1">
              {projects.map((p) => (
                <div
                  key={p.id}
                  className="p-4 rounded-xl bg-slate-950/75 border border-slate-800 hover:border-indigo-500/40 transition-all space-y-3"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <h3 className="text-sm font-bold text-white">{p.name}</h3>
                      <p className="text-xs text-slate-400 line-clamp-2 mt-0.5">{p.description}</p>
                    </div>
                    <span className="text-[10px] px-2 py-0.5 rounded-full font-mono uppercase bg-indigo-500/15 text-indigo-300 border border-indigo-500/30 shrink-0">
                      {p.status}
                    </span>
                  </div>

                  {/* Progress */}
                  <div className="space-y-1">
                    <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
                      <span>{p.language} &bull; {p.operating_mode}</span>
                      <span>{p.progress}%</span>
                    </div>
                    <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-indigo-500 to-cyan-400 rounded-full transition-all"
                        style={{ width: `${Math.min(100, Math.max(5, p.progress))}%` }}
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-1 gap-2">
                    <span className="text-[11px] text-slate-500 font-mono">
                      Updated {new Date(p.updated_at || p.created_at).toLocaleString()}
                    </span>
                    <div className="flex items-center gap-1.5">
                      {onDeleteProject && (
                        confirmDeleteId === p.id ? (
                          <>
                            <button
                              type="button"
                              onClick={() => setConfirmDeleteId(null)}
                              className="px-2 py-1.5 rounded-lg bg-slate-800 text-slate-300 text-[11px] cursor-pointer"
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
                              className="px-2.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-[11px] font-bold cursor-pointer disabled:opacity-50"
                            >
                              {deletingId === p.id ? 'Deleting...' : 'Confirm Delete'}
                            </button>
                          </>
                        ) : (
                          <button
                            type="button"
                            onClick={() => setConfirmDeleteId(p.id)}
                            title={`Delete ${p.name}`}
                            className="p-1.5 rounded-lg bg-slate-900 hover:bg-rose-950/70 border border-slate-800 hover:border-rose-600/60 text-slate-400 hover:text-rose-400 transition-all cursor-pointer"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )
                      )}
                      <button
                        onClick={() => onOpenProject(p.id)}
                        className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-indigo-600 text-white text-xs font-medium flex items-center space-x-1.5 transition-all cursor-pointer"
                      >
                        <Play className="w-3 h-3" />
                        <span>Open Workspace</span>
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Live AI Agent Activity Table */}
        <div className="xl:col-span-7 bg-slate-900/60 border border-slate-800 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-white">Live AI Agent Activity</h2>
              <p className="text-xs text-slate-400">
                Real-time backend execution states across all 18 specialized engineering agents
              </p>
            </div>
            <button
              onClick={onViewAllAgents}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold cursor-pointer"
            >
              Manage Roster &rarr;
            </button>
          </div>

          <div className="overflow-x-auto max-h-[420px]">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 font-mono text-[11px] uppercase">
                  <th className="py-2 pr-3">Agent</th>
                  <th className="py-2 px-3">Department</th>
                  <th className="py-2 px-3">Model</th>
                  <th className="py-2 px-3">Current Activity</th>
                  <th className="py-2 px-3">Status</th>
                  <th className="py-2 pl-3">Task</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {agents.map((agent) => (
                  <tr key={agent.id} className="hover:bg-slate-800/30">
                    <td className="py-2.5 pr-3 font-semibold text-white whitespace-nowrap">
                      {agent.name}
                    </td>
                    <td className="py-2.5 px-3 text-slate-400 whitespace-nowrap">
                      {agent.department}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-indigo-300 whitespace-nowrap">
                      {agent.assigned_model}
                    </td>
                    <td className="py-2.5 px-3 text-slate-300 max-w-[200px] truncate">
                      {agent.activity}
                    </td>
                    <td className="py-2.5 px-3 whitespace-nowrap">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase state-${
                          agent.paused ? 'paused' : agent.state
                        }`}
                      >
                        {agent.paused ? 'paused' : agent.state}
                      </span>
                    </td>
                    <td className="py-2.5 pl-3 font-mono text-slate-400 whitespace-nowrap">
                      {agent.task_id || '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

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
