import React, { useState } from 'react';
import {
  BarChart3,
  Bot,
  Building2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  FolderKanban,
  LayoutDashboard,
  ListChecks,
  LogOut,
  MessageSquare,
  Settings,
  SquarePen,
  Trash2,
  UserCheck,
  HelpCircle,
} from 'lucide-react';
import { Project } from '../types';

export type TabId =
  | 'dashboard'
  | 'new-project'
  | 'projects'
  | 'workspace'
  | 'chat'
  | 'headquarters'
  | 'agents'
  | 'departments'
  | 'tasks'
  | 'analytics'
  | 'models'
  | 'settings'
  | 'profile'
  | 'help';

interface SidebarProps {
  currentTab: TabId;
  onSelectTab: (tab: TabId) => void;
  projects: Project[];
  activeProjectId: string | null;
  onSelectProject: (projectId: string) => void;
  onDeleteProject?: (projectId: string) => Promise<void>;
  collapsed: boolean;
  onToggleCollapse: () => void;
  openDecisionsCount: number;
  onLogout: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentTab,
  onSelectTab,
  projects,
  activeProjectId,
  onSelectProject,
  onDeleteProject,
  collapsed,
  onToggleCollapse,
  openDecisionsCount,
  onLogout,
}) => {
  const [showOrgTools, setShowOrgTools] = useState(true);
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const orgToolItems: {
    id: TabId;
    label: string;
    icon: React.ComponentType<{ className?: string }>;
    badge?: number;
  }[] = [
    { id: 'chat', label: 'Team Chat', icon: MessageSquare },
    { id: 'projects', label: 'All Projects', icon: FolderKanban, badge: projects.length > 0 ? projects.length : undefined },
    { id: 'agents', label: 'AI Agents', icon: Bot },
    { id: 'departments', label: 'Departments', icon: Building2 },
    {
      id: 'tasks',
      label: 'Tasks & Approvals',
      icon: ListChecks,
      badge: openDecisionsCount > 0 ? openDecisionsCount : undefined,
    },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
  ];

  return (
    <aside
      className={`${
        collapsed ? 'w-16' : 'w-64'
      } border-r border-slate-800/90 bg-[#0D1322] flex flex-col justify-between shrink-0 transition-all duration-200 select-none`}
    >
      {/* Top: Brand + Primary ChatGPT-style Navigation */}
      <div className="p-3 flex-1 flex flex-col overflow-hidden">
        {/* MARLOW AI Branding + Collapse Button */}
        <div className="flex items-center justify-between px-1.5 py-2 mb-3 border-b-2 border-[#5A4636]">
          {!collapsed && (
            <div className="flex items-center space-x-2.5 min-w-0">
              <img
                src="/agentcraft/portraits/marlow.png"
                alt="Marlow"
                className="w-8 h-8 border-2 border-[#C9A227] bg-[#14100D] shrink-0"
                style={{ imageRendering: 'pixelated' }}
              />
              <div className="min-w-0">
                <div className="text-xs font-extrabold tracking-wider text-white truncate font-mc">
                  MARLOW AI
                </div>
                <div className="text-[10px] font-mono text-amber-300/90 truncate">
                  AgentCraft HQ
                </div>
              </div>
            </div>
          )}
          <button
            type="button"
            onClick={onToggleCollapse}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 cursor-pointer ml-auto"
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        </div>

        {/* 1. Dashboard */}
        <div className="space-y-1.5">
          <button
            type="button"
            onClick={() => onSelectTab('dashboard')}
            title={collapsed ? 'Dashboard' : undefined}
            className={`w-full flex items-center ${
              collapsed ? 'justify-center px-2' : 'space-x-2.5 px-3'
            } py-2.5 rounded-xl text-xs font-semibold transition-all cursor-pointer ${
              currentTab === 'dashboard'
                ? 'bg-slate-800 text-white border border-slate-700 shadow-sm'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
            }`}
          >
            <LayoutDashboard className={`w-4 h-4 shrink-0 ${currentTab === 'dashboard' ? 'text-cyan-400' : 'text-slate-400'}`} />
            {!collapsed && <span>Dashboard</span>}
          </button>

          {/* 2. New Chat (Directly below Dashboard) */}
          <button
            type="button"
            onClick={() => onSelectTab('new-project')}
            title={collapsed ? 'New Chat' : undefined}
            className={`w-full flex items-center ${
              collapsed ? 'justify-center px-2' : 'justify-between px-3'
            } py-2.5 rounded-xl text-xs font-semibold transition-all cursor-pointer ${
              currentTab === 'new-project'
                ? 'bg-gradient-to-r from-indigo-600 to-cyan-600 text-white shadow-lg shadow-indigo-500/20'
                : 'bg-slate-900/90 hover:bg-indigo-600/20 text-cyan-300 border border-indigo-500/30'
            }`}
          >
            <div className="flex items-center space-x-2.5">
              <SquarePen className="w-4 h-4 shrink-0" />
              {!collapsed && <span>New Chat</span>}
            </div>
            {!collapsed && (
              <span className="text-[10px] font-mono opacity-80">+</span>
            )}
          </button>
        </div>

        {/* 3. Recent Projects (ChatGPT-style project history) */}
        {!collapsed && (
          <div className="mt-5 flex-1 flex flex-col min-h-0 overflow-hidden">
            <div className="flex items-center justify-between px-2 mb-2">
              <span className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider font-mono">
                Recent Projects
              </span>
              <span className="text-[10px] font-mono text-slate-600">{projects.length}</span>
            </div>

            <div className="flex-1 overflow-y-auto space-y-1 pr-0.5">
              {projects.length === 0 ? (
                <div className="px-2.5 py-3 rounded-xl border border-dashed border-slate-800 text-[11px] text-slate-500 text-center">
                  No projects yet. Click <span className="text-cyan-400">New Chat</span> to start.
                </div>
              ) : (
                projects.map((p) => {
                  const isActive = currentTab === 'workspace' && activeProjectId === p.id;
                  const confirming = confirmDeleteId === p.id;
                  return (
                    <div
                      key={p.id}
                      className={`group rounded-xl transition-all border ${
                        isActive
                          ? 'bg-indigo-500/15 border-indigo-500/40 text-white'
                          : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/50 border-transparent'
                      }`}
                    >
                      <div className="flex items-start justify-between gap-1 px-2.5 py-2">
                        <button
                          type="button"
                          onClick={() => onSelectProject(p.id)}
                          className="flex-1 min-w-0 text-left flex items-start space-x-2 cursor-pointer"
                        >
                          <FolderKanban
                            className={`w-3.5 h-3.5 shrink-0 mt-0.5 ${
                              isActive ? 'text-cyan-400' : 'text-slate-500'
                            }`}
                          />
                          <div className="min-w-0 flex-1">
                            <div className="text-xs font-medium truncate">{p.name}</div>
                            <div className="text-[10px] text-slate-500 truncate">{p.description}</div>
                          </div>
                        </button>
                        {onDeleteProject && !confirming && (
                          <button
                            type="button"
                            title={`Delete ${p.name}`}
                            onClick={(e) => {
                              e.stopPropagation();
                              setConfirmDeleteId(p.id);
                            }}
                            className="p-1 text-slate-500 hover:text-rose-400 opacity-70 group-hover:opacity-100 transition cursor-pointer shrink-0"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                      {onDeleteProject && confirming && (
                        <div className="px-2.5 pb-2 flex items-center justify-end gap-1.5 text-[10px]">
                          <button
                            type="button"
                            onClick={() => setConfirmDeleteId(null)}
                            className="px-2 py-0.5 bg-slate-800 text-slate-300 border border-slate-700 cursor-pointer"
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
                            className="px-2 py-0.5 bg-rose-600 hover:bg-rose-500 text-white font-bold cursor-pointer disabled:opacity-50"
                          >
                            {deletingId === p.id ? 'Deleting...' : 'Delete'}
                          </button>
                        </div>
                      )}
                    </div>
                  );
                })
              )}
            </div>
          </div>
        )}

        {/* Expandable Organization Studio Tools (Preserves every existing MARLOW AI feature) */}
        <div className="mt-3 pt-2 border-t border-slate-800/70">
          {!collapsed && (
            <button
              type="button"
              onClick={() => setShowOrgTools((s) => !s)}
              className="w-full flex items-center justify-between px-2 py-1.5 text-[10px] font-mono uppercase tracking-wider text-slate-500 hover:text-slate-300 cursor-pointer"
            >
              <span>Studio Views</span>
              <ChevronDown className={`w-3.5 h-3.5 transition-transform ${showOrgTools ? 'rotate-180' : ''}`} />
            </button>
          )}
          {(showOrgTools || collapsed) && (
            <div className="space-y-0.5 mt-1 max-h-44 overflow-y-auto">
              {orgToolItems.map((item) => {
                const Icon = item.icon;
                const isActive = currentTab === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => onSelectTab(item.id)}
                    title={collapsed ? item.label : undefined}
                    className={`w-full flex items-center ${
                      collapsed ? 'justify-center px-2' : 'justify-between px-2.5'
                    } py-1.5 rounded-lg text-[11px] font-medium transition-all cursor-pointer ${
                      isActive
                        ? 'bg-slate-800 text-cyan-300'
                        : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                    }`}
                  >
                    <div className="flex items-center space-x-2">
                      <Icon className="w-3.5 h-3.5 shrink-0" />
                      {!collapsed && <span>{item.label}</span>}
                    </div>
                    {!collapsed && item.badge !== undefined && (
                      <span className="px-1.5 py-0.2 rounded-full text-[9px] font-mono bg-indigo-500/20 text-indigo-300">
                        {item.badge}
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {/* Bottom: Settings, Profile, Help & Logout */}
      <div className="p-3 border-t border-slate-800/90 space-y-1 bg-slate-950/40">
        <button
          type="button"
          onClick={() => onSelectTab('settings')}
          title={collapsed ? 'Settings' : undefined}
          className={`w-full flex items-center ${
            collapsed ? 'justify-center px-2' : 'space-x-2.5 px-3'
          } py-2 rounded-xl text-xs font-medium transition-all cursor-pointer ${
            currentTab === 'settings'
              ? 'bg-slate-800 text-white'
              : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
          }`}
        >
          <Settings className="w-4 h-4 shrink-0 text-slate-400" />
          {!collapsed && <span>Settings</span>}
        </button>

        {!collapsed && (
          <div className="flex items-center gap-1 pt-0.5">
            <button
              type="button"
              onClick={() => onSelectTab('profile')}
              className="flex-1 flex items-center space-x-2 px-2.5 py-1.5 rounded-lg text-[11px] text-slate-400 hover:text-white hover:bg-slate-800/60 cursor-pointer"
            >
              <UserCheck className="w-3.5 h-3.5" />
              <span>Profile</span>
            </button>
            <button
              type="button"
              onClick={() => onSelectTab('help')}
              className="flex-1 flex items-center space-x-2 px-2.5 py-1.5 rounded-lg text-[11px] text-slate-400 hover:text-white hover:bg-slate-800/60 cursor-pointer"
            >
              <HelpCircle className="w-3.5 h-3.5" />
              <span>Help</span>
            </button>
          </div>
        )}

        <button
          type="button"
          onClick={onLogout}
          title={collapsed ? 'Logout' : undefined}
          className={`w-full flex items-center ${
            collapsed ? 'justify-center px-2' : 'space-x-2.5 px-3'
          } py-2 rounded-xl text-xs font-medium text-rose-400 hover:text-rose-300 hover:bg-rose-500/10 transition-all cursor-pointer`}
        >
          <LogOut className="w-4 h-4 shrink-0" />
          {!collapsed && <span>Logout</span>}
        </button>
      </div>
    </aside>
  );
};
