import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  Cpu,
  FileCode2,
  ListChecks,
  MessageSquare,
  Monitor,
  Pause,
  Play,
  Target,
  X,
} from 'lucide-react';
import {
  Agent,
  Decision,
  Project,
  ProjectChatMessage,
  ProjectMemoryLibrary,
  Task,
} from '../types';
import { api } from '../services/api';
import { OfficeRoleConfig } from './officeLayout';

export type StudioInspectorMode =
  | null
  | { kind: 'agent'; agentId: string }
  | { kind: 'task_wall' }
  | { kind: 'prompt_board' }
  | { kind: 'completion_board' }
  | { kind: 'goal_atrium' }
  | { kind: 'decision_podium' }
  | { kind: 'memory_library' };

interface OfficeOverlayProps {
  mode: StudioInspectorMode;
  onClose: () => void;
  agents: Agent[];
  tasks: Task[];
  decisions: Decision[];
  activeProject: Project | null;
  messages: ProjectChatMessage[];
  getRoleCfg: (agent: Agent, idx: number) => OfficeRoleConfig;
  onMentionAgent?: (agentName: string) => void;
  onPauseAgent?: (agentId: string) => Promise<void>;
  onResumeAgent?: (agentId: string) => Promise<void>;
  onAnswerDecision?: (decisionId: string, option: string, text?: string) => Promise<void>;
}

export const AgentCraftOfficeOverlays: React.FC<OfficeOverlayProps> = ({
  mode,
  onClose,
  agents,
  tasks,
  decisions,
  activeProject,
  messages,
  getRoleCfg,
  onMentionAgent,
  onPauseAgent,
  onResumeAgent,
  onAnswerDecision,
}) => {
  const [memoryData, setMemoryData] = useState<ProjectMemoryLibrary | null>(null);
  const [memoryLoading, setMemoryLoading] = useState(false);
  const [decisionText, setDecisionText] = useState('');
  const [answeringId, setAnsweringId] = useState<string | null>(null);

  useEffect(() => {
    if (mode?.kind === 'memory_library' && activeProject?.id) {
      setMemoryLoading(true);
      api
        .getProjectMemory(activeProject.id)
        .then(setMemoryData)
        .catch(() => setMemoryData(null))
        .finally(() => setMemoryLoading(false));
    }
  }, [mode, activeProject?.id]);

  if (!mode) return null;

  // 1. AGENT DETAILS & WORKSTATION MONITOR INSPECTOR (All 9 Requested Fields)
  if (mode.kind === 'agent') {
    const idx = agents.findIndex((a) => a.id === mode.agentId);
    const agent = agents[idx >= 0 ? idx : 0];
    if (!agent) return null;
    const cfg = getRoleCfg(agent, idx >= 0 ? idx : 0);
    const agentTasks = tasks.filter((t) => (t.assignee || '').toLowerCase() === agent.id.toLowerCase());
    const completedTasks = agentTasks.filter((t) => t.status === 'done');
    const activeTask =
      agentTasks.find((t) => t.id === agent.task_id) ||
      agentTasks.find((t) => t.status === 'doing' || t.status === 'review') ||
      null;
    const agentMsgs = messages
      .filter(
        (m) =>
          (m.sender_id || '').toLowerCase() === agent.id.toLowerCase() ||
          m.content.toLowerCase().includes(`@${agent.name.toLowerCase()}`)
      )
      .slice(-8);

    return (
      <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="w-full max-w-2xl max-h-[88vh] overflow-y-auto rounded-2xl border-2 border-[#C9A227]/70 bg-[#1B1815] text-slate-100 shadow-2xl">
          {/* Header */}
          <div className="px-5 py-3.5 bg-[#2A221B] border-b border-[#463628] flex items-center justify-between gap-3 sticky top-0 z-10">
            <div className="flex items-center gap-3 min-w-0">
              <img
                src={cfg.portraitUrl}
                alt={agent.name}
                className="w-10 h-10 rounded-lg border border-[#C9A227]/60 bg-[#110F0D]"
                style={{ imageRendering: 'pixelated' }}
              />
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <h3 className="text-sm font-bold text-amber-200 truncate">{agent.name}</h3>
                  <span className="px-2 py-0.5 rounded bg-cyan-500/15 border border-cyan-500/40 text-[10px] font-mono text-cyan-300 uppercase">
                    {agent.state}
                  </span>
                </div>
                <div className="text-[11px] text-amber-100/70 truncate">
                  {agent.department} &bull; {agent.title}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-1.5">
              {onMentionAgent && (
                <button
                  type="button"
                  onClick={() => {
                    onMentionAgent(agent.name);
                    onClose();
                  }}
                  className="px-2.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white flex items-center gap-1 cursor-pointer"
                >
                  <MessageSquare className="w-3.5 h-3.5" />
                  <span>Ask @{agent.name}</span>
                </button>
              )}
              {agent.paused
                ? onResumeAgent && (
                    <button
                      type="button"
                      onClick={() => onResumeAgent(agent.id)}
                      className="p-1.5 rounded-lg bg-emerald-600/20 border border-emerald-500/40 text-emerald-300 cursor-pointer"
                      title="Resume agent"
                    >
                      <Play className="w-4 h-4" />
                    </button>
                  )
                : onPauseAgent && (
                    <button
                      type="button"
                      onClick={() => onPauseAgent(agent.id)}
                      className="p-1.5 rounded-lg bg-slate-800 border border-slate-700 text-slate-300 hover:text-white cursor-pointer"
                      title="Pause agent"
                    >
                      <Pause className="w-4 h-4" />
                    </button>
                  )}
              <button
                type="button"
                onClick={onClose}
                className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div className="p-5 space-y-4">
            {/* Workstation Monitor Mirror */}
            <div className="rounded-xl border border-cyan-500/40 bg-[#0B1220] p-4 font-mono text-xs space-y-2">
              <div className="flex items-center justify-between text-cyan-300 border-b border-slate-800 pb-2">
                <span className="flex items-center gap-1.5 font-bold">
                  <Monitor className="w-4 h-4" />
                  {agent.name.toUpperCase()} WORKSTATION MONITOR
                </span>
                <span className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-amber-300">
                  AREA: {cfg.areaTitle}
                </span>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px]">
                <div>
                  <span className="text-slate-400">Current Task: </span>
                  <span className="text-white">{activeTask?.title || agent.task_id || 'Standing by'}</span>
                </div>
                <div>
                  <span className="text-slate-400">Current File: </span>
                  <span className="text-cyan-300 flex-inline items-center gap-1">
                    <FileCode2 className="w-3 h-3 inline mr-1" />
                    {agent.current_file || 'workspace/ready'}
                  </span>
                </div>
                <div className="sm:col-span-2">
                  <span className="text-slate-400">Current Model: </span>
                  <span className="text-purple-300 inline-flex items-center gap-1">
                    <Cpu className="w-3 h-3" /> {agent.assigned_model}
                  </span>
                </div>
                <div className="sm:col-span-2">
                  <span className="text-slate-400">Live Activity: </span>
                  <span className="text-emerald-300">{agent.activity}</span>
                </div>
              </div>
            </div>

            {/* Recent Activity Log */}
            <div className="rounded-xl border border-[#463628] bg-[#231D18] p-3.5">
              <div className="text-[11px] font-mono uppercase text-amber-300 mb-2">
                Recent Activity ({agent.recent_activities?.length || 0})
              </div>
              {agent.recent_activities && agent.recent_activities.length > 0 ? (
                <div className="space-y-1.5 max-h-36 overflow-y-auto text-xs">
                  {[...agent.recent_activities].reverse().map((act, i) => (
                    <div key={i} className="flex items-start justify-between gap-2 border-b border-white/5 pb-1">
                      <span className="text-slate-200">{act.activity}</span>
                      <span className="text-[10px] font-mono text-cyan-400 shrink-0">
                        {act.file || act.state}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-xs text-slate-400">Current: {agent.activity}</div>
              )}
            </div>

            {/* Completed Tasks & Conversation History */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div className="rounded-xl border border-[#463628] bg-[#231D18] p-3.5">
                <div className="text-[11px] font-mono uppercase text-emerald-300 mb-2">
                  Completed Tasks ({completedTasks.length || agent.tasks_completed || 0})
                </div>
                {completedTasks.length > 0 ? (
                  <ul className="space-y-1.5 text-xs max-h-36 overflow-y-auto">
                    {completedTasks.map((t) => (
                      <li key={t.id} className="flex items-center gap-1.5 text-slate-200">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                        <span className="truncate">{t.title}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <div className="text-xs text-slate-400">
                    {agent.tasks_completed ? `${agent.tasks_completed} workflow steps executed.` : 'No completed DAG tasks yet.'}
                  </div>
                )}
              </div>

              <div className="rounded-xl border border-[#463628] bg-[#231D18] p-3.5">
                <div className="text-[11px] font-mono uppercase text-cyan-300 mb-2">
                  Conversation History ({agentMsgs.length})
                </div>
                {agentMsgs.length > 0 ? (
                  <div className="space-y-1.5 text-xs max-h-36 overflow-y-auto">
                    {agentMsgs.map((m) => (
                      <div key={m.id} className="p-1.5 rounded bg-black/25 border border-white/5">
                        <span className="font-bold text-amber-300">{m.sender_name}: </span>
                        <span className="text-slate-300">{m.content.slice(0, 120)}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-xs text-slate-400">Mention @{agent.name} in chat to start a conversation.</div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 2. INTERACTIVE 4-COLUMN MINECRAFT TASK WALL
  if (mode.kind === 'task_wall') {
    const columns: { key: Task['status']; label: string; badge: string }[] = [
      { key: 'todo', label: 'TODO', badge: 'border-slate-500 text-slate-300' },
      { key: 'doing', label: 'DOING', badge: 'border-cyan-500 text-cyan-300' },
      { key: 'review', label: 'REVIEW', badge: 'border-purple-500 text-purple-300' },
      { key: 'done', label: 'DONE', badge: 'border-emerald-500 text-emerald-300' },
    ];

    return (
      <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="w-full max-w-5xl max-h-[86vh] overflow-y-auto rounded-2xl border-2 border-[#C9A227]/70 bg-[#1B1815] text-slate-100 shadow-2xl">
          <div className="px-5 py-3.5 bg-[#2A221B] border-b border-[#463628] flex items-center justify-between sticky top-0 z-10">
            <div className="flex items-center gap-2">
              <ListChecks className="w-5 h-5 text-amber-300" />
              <h3 className="text-sm font-bold text-amber-200 font-mono">
                MINECRAFT TASK WALL ({tasks.length} TASKS)
              </h3>
            </div>
            <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 cursor-pointer">
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
            {columns.map((col) => {
              const items = tasks.filter((t) => t.status === col.key);
              const pct = col.key === 'done' ? 100 : col.key === 'review' ? 80 : col.key === 'doing' ? 45 : 0;
              return (
                <div key={col.key} className="rounded-xl border border-[#463628] bg-[#241E19] p-3 space-y-2.5">
                  <div className={`px-2 py-1 rounded border text-xs font-mono font-bold flex items-center justify-between ${col.badge}`}>
                    <span>{col.label}</span>
                    <span>{items.length}</span>
                  </div>
                  {items.length === 0 ? (
                    <div className="text-[11px] text-slate-500 py-4 text-center">No tasks</div>
                  ) : (
                    items.map((t) => (
                      <div key={t.id} className="rounded-lg border border-white/10 bg-[#161310] p-2.5 space-y-1 text-xs">
                        <div className="flex items-center justify-between font-mono text-[10px] text-slate-400">
                          <span>#{t.id}</span>
                          <span>{pct}%</span>
                        </div>
                        <div className="font-semibold text-white leading-snug">{t.title}</div>
                        <div className="text-[11px] text-cyan-300 font-mono">
                          @{t.assignee || 'unassigned'}
                        </div>
                        {t.deps && t.deps.length > 0 && (
                          <div className="text-[10px] text-amber-300/80 font-mono">
                            Deps: {t.deps.join(', ')}
                          </div>
                        )}
                      </div>
                    ))
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    );
  }

  // 3. GOAL ATRIUM FLOATING PANEL
  if (mode.kind === 'goal_atrium') {
    const done = tasks.filter((t) => t.status === 'done').length;
    const running = tasks.filter((t) => t.status === 'doing' || t.status === 'review').length;
    const failed = tasks.filter((t) => t.status === 'blocked' || t.ci === 'fail').length;
    const waitingApprovals = decisions.filter((d) => d.status === 'open').length;
    const activeAgents = agents.filter(
      (a) => !a.paused && a.state !== 'idle' && a.state !== 'completed' && a.state !== 'done'
    ).length;
    const progress = activeProject?.progress ?? (tasks.length ? Math.round((done / tasks.length) * 100) : 0);

    return (
      <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="w-full max-w-xl rounded-2xl border-2 border-cyan-500/60 bg-[#0F172A] text-slate-100 shadow-2xl overflow-hidden">
          <div className="px-5 py-3.5 bg-slate-950 border-b border-slate-800 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Target className="w-5 h-5 text-cyan-400" />
              <h3 className="text-sm font-bold text-white">Goal Atrium &mdash; Project Overview</h3>
            </div>
            <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 cursor-pointer">
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="p-5 space-y-4">
            <div>
              <div className="text-base font-bold text-cyan-300">
                {activeProject?.name || 'Marlow AI Organization Workspace'}
              </div>
              <p className="text-xs text-slate-400 mt-1">
                {activeProject?.description || 'Create or select a project to monitor real-time engineering progress.'}
              </p>
            </div>
            <div>
              <div className="flex justify-between text-xs font-mono mb-1">
                <span className="text-slate-400">Overall Progress</span>
                <span className="text-emerald-300 font-bold">{progress}%</span>
              </div>
              <div className="h-2.5 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-indigo-500 to-emerald-400 transition-all"
                  style={{ width: `${Math.min(100, progress)}%` }}
                />
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2.5 text-center font-mono">
              <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
                <div className="text-lg font-bold text-white">{tasks.length}</div>
                <div className="text-[10px] text-slate-400">Total Tasks</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
                <div className="text-lg font-bold text-emerald-400">{done}</div>
                <div className="text-[10px] text-slate-400">Completed</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
                <div className="text-lg font-bold text-cyan-400">{running}</div>
                <div className="text-[10px] text-slate-400">Running</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
                <div className="text-lg font-bold text-rose-400">{failed}</div>
                <div className="text-[10px] text-slate-400">Failed / Blocked</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
                <div className="text-lg font-bold text-amber-400">{waitingApprovals}</div>
                <div className="text-[10px] text-slate-400">Approvals</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
                <div className="text-lg font-bold text-purple-400">{activeAgents}/18</div>
                <div className="text-[10px] text-slate-400">Active Agents</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 4. DECISION PODIUM PANEL
  if (mode.kind === 'decision_podium') {
    const openDecs = decisions.filter((d) => d.status === 'open');
    return (
      <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="w-full max-w-lg rounded-2xl border-2 border-amber-500/70 bg-[#1B1815] text-slate-100 shadow-2xl overflow-hidden">
          <div className="px-5 py-3.5 bg-[#2A221B] border-b border-[#463628] flex items-center justify-between">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-400" />
              <h3 className="text-sm font-bold text-amber-200">Decision Podium ({openDecs.length} Open)</h3>
            </div>
            <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 cursor-pointer">
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="p-5 space-y-4 max-h-[75vh] overflow-y-auto">
            {openDecs.length === 0 ? (
              <div className="text-xs text-slate-400 text-center py-6">
                No decisions currently waiting at the Decision Podium. Your office runs autonomously!
              </div>
            ) : (
              openDecs.map((dec) => (
                <div key={dec.id} className="rounded-xl border border-amber-500/40 bg-[#120F0D] p-4 space-y-3">
                  <div className="flex items-center justify-between text-[11px] font-mono text-amber-300">
                    <span>@{dec.agent_id} &bull; {dec.kind.toUpperCase()}</span>
                    <span>#{dec.id}</span>
                  </div>
                  <div className="text-sm font-semibold text-white">{dec.question}</div>
                  {dec.context && <p className="text-xs text-slate-400">{dec.context}</p>}
                  <div className="flex flex-wrap gap-2">
                    {(dec.options.length > 0 ? dec.options : ['Approve', 'Reject']).map((opt) => (
                      <button
                        key={opt}
                        type="button"
                        disabled={answeringId === dec.id || !onAnswerDecision}
                        onClick={async () => {
                          if (!onAnswerDecision) return;
                          setAnsweringId(dec.id);
                          try {
                            await onAnswerDecision(dec.id, opt, decisionText || undefined);
                            setDecisionText('');
                          } finally {
                            setAnsweringId(null);
                          }
                        }}
                        className="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-xs font-bold text-white cursor-pointer disabled:opacity-50"
                      >
                        {opt}
                      </button>
                    ))}
                  </div>
                  <input
                    type="text"
                    value={decisionText}
                    onChange={(e) => setDecisionText(e.target.value)}
                    placeholder="Optional guidance or text response..."
                    className="w-full px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white"
                  />
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    );
  }

  // 5. PROMPT BOARD PANEL (What You Prompted)
  if (mode.kind === 'prompt_board') {
    const userPrompts = messages.filter(
      (m) => m.category === 'user_message' || m.sender_id === 'user'
    );
    return (
      <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="w-full max-w-2xl max-h-[85vh] overflow-y-auto rounded-2xl border-2 border-[#C9A227] bg-[#1B1815] text-slate-100 shadow-2xl">
          <div className="px-5 py-3.5 bg-[#2A221B] border-b border-[#463628] flex items-center justify-between sticky top-0 z-10">
            <div className="flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-amber-300" />
              <h3 className="text-sm font-bold text-amber-200">
                Prompt Board &mdash; What You Prompted ({userPrompts.length})
              </h3>
            </div>
            <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 cursor-pointer">
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="p-5 space-y-4">
            <div className="rounded-xl border border-[#C9A227]/50 bg-[#241D17] p-4 space-y-1.5">
              <div className="text-[11px] font-mono uppercase text-amber-300">Active Project Prompt</div>
              <div className="text-sm font-bold text-white">{activeProject?.name || 'MARLOW AI Workspace'}</div>
              <div className="text-xs text-slate-200 whitespace-pre-wrap">
                {activeProject?.description || 'No project description provided yet.'}
              </div>
              {activeProject && (
                <div className="text-[10px] font-mono text-slate-400 pt-1">
                  Stack: {activeProject.tech_stack || activeProject.language} &bull; Mode: {activeProject.operating_mode}
                </div>
              )}
            </div>

            <div className="space-y-2">
              <div className="text-[11px] font-mono uppercase text-cyan-300">
                Your Chat Prompts ({userPrompts.length})
              </div>
              {userPrompts.length === 0 ? (
                <div className="text-xs text-slate-400 rounded-xl border border-slate-800 bg-[#14100D] p-4">
                  Send a prompt in the chat below to update the 3D Prompt Board live!
                </div>
              ) : (
                userPrompts.map((m, idx) => (
                  <div key={m.id} className="rounded-xl border border-[#5A4636] bg-[#14100D] p-3">
                    <div className="flex items-center justify-between text-[10px] font-mono text-amber-300 mb-1">
                      <span>PROMPT #{idx + 1}</span>
                      <span>{new Date(m.created_at * 1000).toLocaleTimeString()}</span>
                    </div>
                    <div className="text-xs text-slate-100 whitespace-pre-wrap">{m.content}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 6. COMPLETION BOARD PANEL
  if (mode.kind === 'completion_board') {
    const doneTasks = tasks.filter((t) => t.status === 'done');
    const inProgressTasks = tasks.filter((t) => t.status === 'doing' || t.status === 'review');
    const pct = activeProject?.progress ?? (tasks.length ? Math.round((doneTasks.length / tasks.length) * 100) : 0);
    return (
      <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="w-full max-w-2xl max-h-[85vh] overflow-y-auto rounded-2xl border-2 border-emerald-500/70 bg-[#1B1815] text-slate-100 shadow-2xl">
          <div className="px-5 py-3.5 bg-[#192820] border-b border-emerald-800/50 flex items-center justify-between sticky top-0 z-10">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-400" />
              <h3 className="text-sm font-bold text-emerald-200">
                Completion Board &mdash; {pct}% Complete
              </h3>
            </div>
            <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 cursor-pointer">
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="p-5 space-y-4">
            <div className="rounded-xl border border-emerald-500/35 bg-[#121D17] p-4 space-y-2">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-emerald-300 font-bold">
                  {activeProject?.name || 'Project'} ({activeProject?.status || 'active'})
                </span>
                <span className="text-white font-bold">{doneTasks.length} / {tasks.length} Tasks Done</span>
              </div>
              <div className="w-full h-3 rounded-full bg-slate-900 overflow-hidden">
                <div className="h-full bg-emerald-500 transition-all" style={{ width: `${Math.min(100, pct)}%` }} />
              </div>
              <div className="text-[11px] font-mono text-slate-400">
                In Progress / Review: {inProgressTasks.length} &bull; Pending: {tasks.filter((t) => t.status === 'todo').length}
              </div>
            </div>

            <div className="space-y-2">
              <div className="text-[11px] font-mono uppercase text-emerald-300">
                Completed Deliverables ({doneTasks.length})
              </div>
              {doneTasks.length === 0 ? (
                <div className="text-xs text-slate-400 rounded-xl border border-slate-800 bg-[#14100D] p-4">
                  No tasks finished yet. Agents will post completed deliverables here as milestones finish!
                </div>
              ) : (
                doneTasks.map((t) => (
                  <div key={t.id} className="rounded-xl border border-emerald-500/30 bg-[#121915] p-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-emerald-100">{t.title}</span>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-700/50">
                        @{t.assignee || 'team'}
                      </span>
                    </div>
                    {t.summary && <p className="text-[11px] text-slate-300 mt-1">{t.summary}</p>}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 7. MEMORY LIBRARY PANEL
  return (
    <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="w-full max-w-2xl max-h-[85vh] overflow-y-auto rounded-2xl border-2 border-purple-500/60 bg-[#1B1815] text-slate-100 shadow-2xl">
        <div className="px-5 py-3.5 bg-[#2A221B] border-b border-[#463628] flex items-center justify-between sticky top-0 z-10">
          <div className="flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-purple-300" />
            <h3 className="text-sm font-bold text-purple-200">
              Memory Library &mdash; Knowledge Archive
            </h3>
          </div>
          <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-400 cursor-pointer">
            <X className="w-4 h-4" />
          </button>
        </div>
        <div className="p-5 space-y-4">
          {!activeProject ? (
            <div className="text-xs text-slate-400">Open or create a project to browse its shared memory archive.</div>
          ) : memoryLoading ? (
            <div className="text-xs text-slate-400">Reading project memory archive...</div>
          ) : memoryData ? (
            <>
              <div className="rounded-xl border border-[#463628] bg-[#241E19] p-3.5 space-y-1">
                <div className="text-[11px] font-mono uppercase text-amber-300">Project Instructions</div>
                <div className="text-xs text-slate-200 whitespace-pre-wrap">
                  {memoryData.instructions || activeProject.description}
                </div>
                <div className="text-[10px] font-mono text-slate-400 pt-1">
                  Conversations archived: {memoryData.conversations_count}
                </div>
              </div>

              {Object.keys(memoryData.documents).length > 0 && (
                <div className="space-y-2">
                  <div className="text-[11px] font-mono uppercase text-cyan-300">
                    Research & Architecture Specs
                  </div>
                  {Object.entries(memoryData.documents).map(([fname, body]) => (
                    <div key={fname} className="rounded-xl border border-slate-800 bg-[#12100E] p-3">
                      <div className="text-xs font-mono font-bold text-cyan-300 mb-1">{fname}</div>
                      <pre className="text-[11px] text-slate-300 whitespace-pre-wrap max-h-36 overflow-y-auto font-sans">
                        {body}
                      </pre>
                    </div>
                  ))}
                </div>
              )}

              <div className="space-y-2">
                <div className="text-[11px] font-mono uppercase text-purple-300">
                  Shared Vector Memory ({memoryData.memories.length})
                </div>
                {memoryData.memories.length === 0 ? (
                  <div className="text-xs text-slate-400">No semantic vector notes stored yet.</div>
                ) : (
                  memoryData.memories.map((m) => (
                    <div key={m.id} className="rounded-lg border border-purple-500/25 bg-[#151218] p-2.5 text-xs">
                      <div className="font-semibold text-purple-200">{m.topic}</div>
                      <div className="text-slate-300 mt-0.5">{m.content}</div>
                      <div className="text-[10px] font-mono text-slate-500 mt-1">
                        {m.category} &bull; by @{m.author}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </>
          ) : (
            <div className="text-xs text-slate-400">Memory archive unavailable.</div>
          )}
        </div>
      </div>
    </div>
  );
};
