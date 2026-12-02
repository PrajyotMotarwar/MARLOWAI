import React, { useMemo, useState } from 'react';
import {
  Activity,
  Bell,
  Bot,
  Cpu,
  FolderKanban,
  Moon,
  Search,
  Sparkles,
  Sun,
  User,
  Wifi,
  WifiOff,
} from 'lucide-react';
import { Agent, Decision, MetricsSummary, Project, Task, UserAccount } from '../types';
import { GitHubMark } from './AuthPage';

interface NavbarProps {
  connected: boolean;
  metrics?: MetricsSummary;
  agents: Agent[];
  tasks: Task[];
  decisions: Decision[];
  projects: Project[];
  activeProjectId: string | null;
  onSelectProject: (projectId: string) => void;
  onNewProject: () => void;
  onSelectAgent: (agentId: string) => void;
  onOpenNotifications: () => void;
  onOpenProfile: () => void;
  user: UserAccount;
  theme: 'dark' | 'light';
  onToggleTheme: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  connected,
  metrics,
  agents,
  tasks,
  decisions,
  projects,
  activeProjectId,
  onSelectProject,
  onNewProject,
  onSelectAgent,
  onOpenNotifications,
  onOpenProfile,
  user,
  theme,
  onToggleTheme,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [showNotifPopover, setShowNotifPopover] = useState(false);

  const activeAgentsCount = agents.filter(
    (a) => !a.paused && a.state !== 'idle' && a.state !== 'completed' && a.state !== 'done'
  ).length;
  const openDecisions = decisions.filter((d) => d.status === 'open');

  const searchResults = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return null;
    return {
      projects: projects.filter(
        (p) => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q)
      ).slice(0, 3),
      agents: agents.filter(
        (a) => a.name.toLowerCase().includes(q) || a.department.toLowerCase().includes(q) || a.title.toLowerCase().includes(q)
      ).slice(0, 4),
      tasks: tasks.filter((t) => t.title.toLowerCase().includes(q)).slice(0, 3),
    };
  }, [searchQuery, projects, agents, tasks]);

  return (
    <header className="h-16 border-b-2 border-[#5A4636] bg-[#211A15] px-4 lg:px-6 flex items-center justify-between gap-3 sticky top-0 z-40">
      {/* Brand + Current Project Selector */}
      <div className="flex items-center space-x-3 shrink-0">
        <img
          src="/agentcraft/portraits/marlow.png"
          alt="Marlow"
          className="w-9 h-9 border-2 border-[#C9A227] bg-[#14100D]"
          style={{ imageRendering: 'pixelated' }}
        />
        <div className="hidden xl:block">
          <div className="flex items-center space-x-1.5">
            <span className="font-bold text-sm tracking-wider text-white font-mc">MARLOW AI</span>
            <span className="text-[10px] px-1.5 py-0.5 bg-[#332A22] text-amber-300 border border-[#C9A227] font-mono">
              MC
            </span>
          </div>
        </div>

        {/* Project Selector Dropdown */}
        <div className="flex items-center space-x-1.5 bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1">
          <FolderKanban className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
          <select
            aria-label="Current Project"
            value={activeProjectId || ''}
            onChange={(e) => {
              if (e.target.value === '__new__') {
                onNewProject();
              } else if (e.target.value) {
                onSelectProject(e.target.value);
              }
            }}
            className="bg-transparent text-xs font-medium text-slate-200 focus:outline-none cursor-pointer max-w-[160px]"
          >
            {projects.length === 0 && <option value="" className="bg-slate-900">No Projects Yet</option>}
            {projects.map((p) => (
              <option key={p.id} value={p.id} className="bg-slate-900 text-white">
                {p.name}
              </option>
            ))}
            <option value="__new__" className="bg-slate-900 text-cyan-400">
              + Create New Project
            </option>
          </select>
        </div>
      </div>

      {/* Global Search */}
      <div className="relative flex-1 max-w-md hidden md:block">
        <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search projects, 18 agents, tasks..."
          className="w-full pl-9 pr-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
        />

        {searchResults && (
          <div className="absolute left-0 right-0 top-10 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl p-3 space-y-2.5 z-50 text-xs">
            {searchResults.projects.length === 0 &&
              searchResults.agents.length === 0 &&
              searchResults.tasks.length === 0 && (
                <div className="text-slate-400 text-center py-2">No matches for "{searchQuery}"</div>
              )}

            {searchResults.projects.length > 0 && (
              <div>
                <div className="text-[10px] font-mono uppercase text-slate-500 mb-1">Projects</div>
                {searchResults.projects.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => {
                      onSelectProject(p.id);
                      setSearchQuery('');
                    }}
                    className="w-full text-left px-2.5 py-1.5 rounded-lg hover:bg-slate-800 text-white flex justify-between cursor-pointer"
                  >
                    <span className="font-medium">{p.name}</span>
                    <span className="text-cyan-400 font-mono">{p.status}</span>
                  </button>
                ))}
              </div>
            )}

            {searchResults.agents.length > 0 && (
              <div>
                <div className="text-[10px] font-mono uppercase text-slate-500 mb-1">AI Agents</div>
                {searchResults.agents.map((a) => (
                  <button
                    key={a.id}
                    onClick={() => {
                      onSelectAgent(a.id);
                      setSearchQuery('');
                    }}
                    className="w-full text-left px-2.5 py-1.5 rounded-lg hover:bg-slate-800 text-slate-200 flex justify-between cursor-pointer"
                  >
                    <span>
                      <strong>{a.name}</strong> &bull; {a.department}
                    </span>
                    <span className="text-indigo-400 font-mono">{a.state}</span>
                  </button>
                ))}
              </div>
            )}

            {searchResults.tasks.length > 0 && (
              <div>
                <div className="text-[10px] font-mono uppercase text-slate-500 mb-1">Tasks</div>
                {searchResults.tasks.map((t) => (
                  <div key={t.id} className="px-2.5 py-1 rounded text-slate-300 flex justify-between">
                    <span className="truncate">{t.title}</span>
                    <span className="font-mono text-slate-400">{t.status}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Right Status Indicators, Notifications, Theme & Avatar */}
      <div className="flex items-center space-x-2.5 shrink-0">
        {/* Agent Activity Indicator */}
        <div
          className="hidden lg:flex items-center space-x-1.5 px-2.5 py-1 rounded-lg bg-slate-950/80 border border-slate-800 text-xs"
          title="Agents actively executing vs total registered"
        >
          <Sparkles className={`w-3.5 h-3.5 ${activeAgentsCount > 0 ? 'text-cyan-400 animate-pulse' : 'text-slate-400'}`} />
          <span className="font-mono text-slate-300">
            {activeAgentsCount}/{agents.length || 18} Active
          </span>
        </div>

        {/* API Usage Indicator */}
        <div
          className="hidden xl:flex items-center space-x-2 px-2.5 py-1 rounded-lg bg-slate-950/80 border border-slate-800 text-xs"
          title="Live model tokens and estimated USD cost"
        >
          <Cpu className="w-3.5 h-3.5 text-indigo-400" />
          <span className="font-mono text-slate-200">
            {metrics ? metrics.total_tokens.toLocaleString() : 0} tok
          </span>
          <span className="text-emerald-400 font-mono flex items-center gap-0.5">
            <Activity className="w-3 h-3" />${metrics ? metrics.total_cost_usd.toFixed(4) : '0.0000'}
          </span>
        </div>

        {/* Notifications Bell */}
        <div className="relative">
          <button
            onClick={() => setShowNotifPopover((v) => !v)}
            className="relative p-2 rounded-lg border border-slate-800 bg-slate-950/80 hover:border-indigo-500/40 text-slate-300 hover:text-white cursor-pointer"
            title="Notifications & Pending Approvals"
          >
            <Bell className="w-4 h-4" />
            {openDecisions.length > 0 && (
              <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-amber-500 text-slate-950 text-[10px] font-bold flex items-center justify-center">
                {openDecisions.length}
              </span>
            )}
          </button>

          {showNotifPopover && (
            <div className="absolute right-0 top-11 w-80 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl p-3.5 z-50 space-y-2.5">
              <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                <span className="text-xs font-bold text-white">Notifications & Approvals</span>
                <button
                  onClick={() => {
                    setShowNotifPopover(false);
                    onOpenNotifications();
                  }}
                  className="text-[11px] text-cyan-400 hover:underline cursor-pointer"
                >
                  Review All
                </button>
              </div>
              {openDecisions.length === 0 ? (
                <div className="text-xs text-slate-400 py-3 text-center">No pending human decisions.</div>
              ) : (
                <div className="space-y-2 max-h-56 overflow-y-auto">
                  {openDecisions.map((d) => (
                    <button
                      key={d.id}
                      onClick={() => {
                        setShowNotifPopover(false);
                        onOpenNotifications();
                      }}
                      className="w-full text-left p-2.5 rounded-lg bg-amber-500/10 border border-amber-500/30 hover:border-amber-400 text-xs space-y-1 cursor-pointer"
                    >
                      <div className="font-semibold text-amber-300 uppercase font-mono text-[10px]">
                        {d.agent_id} &bull; {d.kind}
                      </div>
                      <div className="text-slate-200 line-clamp-2">{d.question}</div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* WebSocket Status Pill */}
        <div
          className="hidden sm:flex items-center space-x-1.5 px-2.5 py-1 rounded-full border border-slate-800 bg-slate-950/70"
          title={connected ? 'WebSocket synced with Marlow backend' : 'Connecting...'}
        >
          {connected ? (
            <>
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <Wifi className="w-3 h-3 text-emerald-400" />
            </>
          ) : (
            <>
              <span className="w-2 h-2 rounded-full bg-rose-500" />
              <WifiOff className="w-3 h-3 text-rose-400" />
            </>
          )}
        </div>

        {/* Light / Dark Theme Toggle */}
        <button
          onClick={onToggleTheme}
          title={theme === 'dark' ? 'Switch to Light Theme' : 'Switch to Dark Theme'}
          className="p-2 rounded-lg border border-slate-800 bg-slate-950/80 hover:border-indigo-500/40 text-slate-300 hover:text-white cursor-pointer"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-400" />}
        </button>

        {/* User Profile & Avatar */}
        <button
          onClick={onOpenProfile}
          className="flex items-center space-x-2 px-2.5 py-1 rounded-lg border border-slate-700 bg-slate-950/85 hover:border-cyan-500/50 text-xs text-slate-200 transition-all cursor-pointer"
          title="User Profile & Account Settings"
        >
          {user.github_connected && user.github_avatar_url ? (
            <img
              src={user.github_avatar_url}
              alt={user.username}
              className="w-5 h-5 rounded-full object-cover border border-emerald-400/50"
            />
          ) : (
            <div className="w-5 h-5 rounded-full bg-indigo-600 text-white text-[10px] font-bold flex items-center justify-center">
              {user.full_name.charAt(0).toUpperCase() || <User className="w-3 h-3" />}
            </div>
          )}
          <span className="font-medium hidden sm:inline max-w-[90px] truncate">{user.full_name}</span>
          {user.github_connected && <GitHubMark className="w-3.5 h-3.5 text-emerald-400" />}
        </button>
      </div>
    </header>
  );
};
