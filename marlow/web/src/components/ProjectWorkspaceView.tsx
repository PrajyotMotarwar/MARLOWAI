import React, { useEffect, useState } from 'react';
import {
  Activity,
  BarChart3,
  Bot,
  Boxes,
  Bug,
  CheckCircle2,
  Code2,
  Download,
  ExternalLink,
  Eye,
  FileText,
  FolderCode,
  Globe,
  Layers,
  ListChecks,
  MessageSquare,
  Pause,
  Play,
  RefreshCw,
  Rocket,
  Settings,
  Shield,
  TestTube2,
  Trash2,
} from 'lucide-react';
import { api } from '../services/api';
import {
  Agent,
  ChatMessage,
  Decision,
  OperatingMode,
  Project,
  ProjectChatMessage,
  ProjectWorkspace,
} from '../types';
import { AgentManagementView } from './AgentManagementView';
import { AgentCraftWorld3D, SpeechBubbleEvent } from './AgentCraftWorld3D';
import { MarlowChatView } from './MarlowChatView';
import { TaskBoardView } from './TaskBoardView';

export type ProjectTabId =
  | 'overview'
  | 'chat'
  | 'live'
  | 'headquarters'
  | 'agents'
  | 'tasks'
  | 'architecture'
  | 'source'
  | 'testing'
  | 'security'
  | 'docs'
  | 'analytics'
  | 'settings';

interface ProjectWorkspaceViewProps {
  workspace: ProjectWorkspace;
  projects: Project[];
  agents: Agent[];
  globalChatMessages: ChatMessage[];
  speechBubbles: Record<string, SpeechBubbleEvent>;
  isAutoBuilding?: boolean;
  initialTab?: ProjectTabId;
  activeConversationId: string | null;
  onSelectProject: (projectId: string) => void;
  onDeleteProject?: (projectId: string) => Promise<void>;
  onCreateProjectPrompt: () => void;
  onSelectConversation: (cid: string) => void;
  onRefreshWorkspace: () => Promise<void>;
  onWorkspaceUpdated: (updater: (prev: ProjectWorkspace) => ProjectWorkspace) => void;
  onAnswerDecision: (decisionId: string, option: string, text?: string) => Promise<void>;
  onReassignModel: (agentId: string, model: string) => Promise<void>;
  onPauseAgent: (agentId: string) => Promise<void>;
  onResumeAgent: (agentId: string) => Promise<void>;
}

export const ProjectWorkspaceView: React.FC<ProjectWorkspaceViewProps> = ({
  workspace,
  projects,
  agents,
  globalChatMessages,
  speechBubbles,
  isAutoBuilding = false,
  initialTab = 'chat',
  activeConversationId,
  onSelectProject,
  onDeleteProject,
  onCreateProjectPrompt,
  onSelectConversation,
  onRefreshWorkspace,
  onWorkspaceUpdated,
  onAnswerDecision,
  onReassignModel,
  onPauseAgent,
  onResumeAgent,
}) => {
  const { project, conversations, messages, tasks, decisions, files, checkpoints } = workspace;

  const [tab, setTab] = useState<ProjectTabId>(initialTab);
  const [worldExpanded, setWorldExpanded] = useState<boolean>(false);
  const [showInlineLiveProject, setShowInlineLiveProject] = useState<boolean>(true);
  const [previewNonce, setPreviewNonce] = useState<number>(0);
  const [prefillMention, setPrefillMention] = useState<{ agentName: string; ts: number } | null>(null);
  const [selectedFile, setSelectedFile] = useState<string>(files[0] || '');
  const [fileContent, setFileContent] = useState<string>('');
  const [docContent, setDocContent] = useState<string>('');
  const [archContent, setArchContent] = useState<string>('');
  const [repairReport, setRepairReport] = useState<any>(null);
  const [securityOutput, setSecurityOutput] = useState<string>('');
  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [confirmDelete, setConfirmDelete] = useState<boolean>(false);

  // Settings form
  const [editName, setEditName] = useState(project.name);
  const [editDesc, setEditDesc] = useState(project.description);
  const [editGithub, setEditGithub] = useState(project.github_repo || '');
  const [editMode, setEditMode] = useState<OperatingMode>(project.operating_mode);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  useEffect(() => {
    setTab(initialTab);
    setEditName(project.name);
    setEditDesc(project.description);
    setEditGithub(project.github_repo || '');
    setEditMode(project.operating_mode);
    setRepairReport(null);
    setSecurityOutput('');
    setConfirmDelete(false);
    setPreviewNonce((n) => n + 1);
    if (files.length > 0 && !files.includes(selectedFile)) {
      setSelectedFile(files[0]);
    }
  }, [project.id, files.length, initialTab]);

  useEffect(() => {
    if (tab === 'source' && selectedFile) {
      api
        .readProjectFile(project.id, selectedFile)
        .then((r) => setFileContent(r.content))
        .catch(() => setFileContent('// Unable to load file content.'));
    } else if (tab === 'architecture') {
      const archFile = files.find((f) => f.includes('ARCHITECTURE')) || files.find((f) => f.includes('REQUIREMENTS'));
      if (archFile) {
        api.readProjectFile(project.id, archFile).then((r) => setArchContent(r.content)).catch(() => {});
      } else {
        setArchContent('');
      }
    } else if (tab === 'docs') {
      const readme = files.find((f) => f.toUpperCase().includes('README'));
      if (readme) {
        api.readProjectFile(project.id, readme).then((r) => setDocContent(r.content)).catch(() => {});
      } else {
        setDocContent('');
      }
    }
  }, [tab, selectedFile, project.id, files]);

  const htmlPages = React.useMemo(() => {
    return files.filter((f) => f.startsWith('src/static/') && f.endsWith('.html'));
  }, [files]);

  const [selectedPreviewPage, setSelectedPreviewPage] = useState<string>('src/static/index.html');

  useEffect(() => {
    if (htmlPages.length > 0 && !htmlPages.includes(selectedPreviewPage)) {
      const idxPage = htmlPages.find((p) => p.endsWith('index.html')) || htmlPages[0];
      setSelectedPreviewPage(idxPage);
    }
  }, [htmlPages, selectedPreviewPage]);

  const hasLiveHtml = htmlPages.length > 0;
  const activePreviewFile = htmlPages.includes(selectedPreviewPage)
    ? selectedPreviewPage
    : (htmlPages[0] || 'src/static/index.html');

  const livePreviewUrl = hasLiveHtml
    ? `${api.getProjectPreviewUrl(project.id, activePreviewFile)}&v=${previewNonce}`
    : '';

  const getPageIcon = (pageName: string) => {
    if (pageName.includes('index')) return '📊';
    if (pageName.includes('expense')) return '💸';
    if (pageName.includes('sale')) return '📈';
    if (pageName.includes('analytic')) return '📉';
    if (pageName.includes('vendor')) return '🤝';
    if (pageName.includes('report')) return '📑';
    if (pageName.includes('setting')) return '⚙️';
    if (pageName.includes('login') || pageName.includes('auth')) return '🔐';
    if (pageName.includes('item') || pageName.includes('inventory')) return '📦';
    return '📄';
  };

  const navTabs: { id: ProjectTabId; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { id: 'chat', label: 'AgentCraft Workspace', icon: MessageSquare },
    { id: 'live', label: hasLiveHtml ? (htmlPages.length > 1 ? `Multi-Page App (${htmlPages.length})` : 'Exact Project (Live)') : 'Live Project', icon: Eye },
    { id: 'headquarters', label: '3D Office Fullscreen', icon: Boxes },
    { id: 'source', label: `Source Files (${files.length})`, icon: Code2 },
    { id: 'overview', label: 'Overview', icon: Layers },
    { id: 'agents', label: 'Agents', icon: Bot },
    { id: 'tasks', label: 'Tasks', icon: ListChecks },
    { id: 'architecture', label: 'Architecture', icon: FolderCode },
    { id: 'testing', label: 'Testing', icon: TestTube2 },
    { id: 'security', label: 'Security', icon: Shield },
    { id: 'docs', label: 'Documentation', icon: FileText },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  const handleTriggerBuild = async () => {
    if (!conversations[0]) return;
    setBusyAction('build');
    try {
      await api.sendProjectChat(project.id, activeConversationId || conversations[0].id, `Build ${project.name}`, [], true);
      await onRefreshWorkspace();
      setPreviewNonce((n) => n + 1);
      setShowInlineLiveProject(true);
    } finally {
      setBusyAction(null);
    }
  };

  const handleRunRepairLoop = async () => {
    setBusyAction('repair');
    try {
      const rep = await api.runRepairLoop(project.id);
      setRepairReport(rep);
      await onRefreshWorkspace();
    } finally {
      setBusyAction(null);
    }
  };

  const handleRunSecurityAudit = async () => {
    if (!conversations[0]) return;
    setBusyAction('security');
    try {
      const res = await api.sendProjectChat(project.id, activeConversationId || conversations[0].id, '@Sable audit security now');
      setSecurityOutput(res.agent_replies[0]?.content || '');
      await onRefreshWorkspace();
    } finally {
      setBusyAction(null);
    }
  };

  const handleDownloadSourceFile = () => {
    if (!selectedFile) return;
    const blob = new Blob([fileContent], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = selectedFile.split('/').pop() || 'code.txt';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleSaveProjectSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    const updated = await api.updateProject(project.id, {
      name: editName,
      description: editDesc,
      github_repo: editGithub || undefined,
      operating_mode: editMode,
    });
    onWorkspaceUpdated((prev) => ({ ...prev, project: updated }));
    setSavedNotice('Project settings & operating mode updated.');
    setTimeout(() => setSavedNotice(null), 2500);
  };

  return (
    <div className="space-y-4">
      {/* Project Header */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-bold text-white">{project.name}</h1>
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono uppercase bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
              {project.status}
            </span>
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono uppercase bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">
              {project.operating_mode} mode
            </span>
          </div>
          <p className="text-xs text-slate-400 max-w-3xl">{project.description}</p>
          <div className="text-[11px] font-mono text-slate-500">
            Created {new Date(project.created_at).toLocaleDateString()} &bull; Stack: {project.language} / {project.tech_stack}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 shrink-0">
          <div className="w-32 space-y-1 mr-2">
            <div className="flex justify-between text-[10px] font-mono text-slate-400">
              <span>Progress</span>
              <span>{project.progress}%</span>
            </div>
            <div className="w-full h-2.5 bg-[#14100D] border border-[#5A4636] overflow-hidden">
              <div
                className="h-full bg-[#56AB44]"
                style={{
                  width: `${Math.max(5, Math.min(100, project.progress))}%`,
                  boxShadow: 'inset 0 2px 0 rgba(200,255,180,0.45)',
                }}
              />
            </div>
          </div>

          <button
            onClick={async () => {
              const updated =
                project.status === 'paused'
                  ? await api.resumeProject(project.id)
                  : await api.pauseProject(project.id);
              onWorkspaceUpdated((prev) => ({ ...prev, project: updated }));
            }}
            className="px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs font-semibold text-white flex items-center gap-1.5 cursor-pointer"
          >
            {project.status === 'paused' ? <Play className="w-3.5 h-3.5 text-emerald-400" /> : <Pause className="w-3.5 h-3.5 text-amber-400" />}
            <span>{project.status === 'paused' ? 'Resume' : 'Pause'}</span>
          </button>

          <button
            onClick={() => setTab('settings')}
            className="px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 flex items-center gap-1.5 cursor-pointer"
          >
            <Settings className="w-3.5 h-3.5" />
            <span>Settings</span>
          </button>

          {onDeleteProject && (
            confirmDelete ? (
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setConfirmDelete(false)}
                  className="px-2.5 py-2 rounded-xl bg-slate-800 text-slate-300 text-xs cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  disabled={busyAction === 'delete'}
                  onClick={async () => {
                    setBusyAction('delete');
                    try {
                      await onDeleteProject(project.id);
                    } finally {
                      setBusyAction(null);
                      setConfirmDelete(false);
                    }
                  }}
                  className="px-3 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold cursor-pointer disabled:opacity-50"
                >
                  {busyAction === 'delete' ? 'Deleting...' : 'Confirm Delete'}
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setConfirmDelete(true)}
                title={`Delete ${project.name}`}
                className="px-3 py-2 rounded-xl bg-rose-950/60 hover:bg-rose-600 border border-rose-700/50 text-rose-300 hover:text-white text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Delete</span>
              </button>
            )
          )}
        </div>
      </div>

      {/* 12 Project Navigation Tabs */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 border-b border-slate-800">
        {navTabs.map((t) => {
          const Icon = t.icon;
          const isActive = tab === t.id;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`px-3 py-2 rounded-t-xl text-xs font-medium flex items-center space-x-1.5 shrink-0 transition-all cursor-pointer border-b-2 ${
                isActive
                  ? 'bg-slate-900 text-cyan-300 border-cyan-400'
                  : 'text-slate-400 hover:text-slate-200 border-transparent hover:bg-slate-900/40'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{t.label}</span>
            </button>
          );
        })}
      </div>

      {/* TAB CONTENT */}
      {tab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          <div className="lg:col-span-7 bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-4">
            <h2 className="text-base font-bold text-white">Workspace Execution Summary</h2>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="text-[10px] font-mono text-slate-500">GENERATED FILES</div>
                <div className="text-xl font-bold text-white font-mono mt-1">{files.length}</div>
              </div>
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="text-[10px] font-mono text-slate-500">SCOPED TASKS</div>
                <div className="text-xl font-bold text-cyan-400 font-mono mt-1">{tasks.length}</div>
              </div>
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="text-[10px] font-mono text-slate-500">CHECKPOINTS</div>
                <div className="text-xl font-bold text-indigo-400 font-mono mt-1">{checkpoints.length}</div>
              </div>
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="text-[10px] font-mono text-slate-500">OPEN APPROVALS</div>
                <div className="text-xl font-bold text-amber-400 font-mono mt-1">
                  {decisions.filter((d) => d.status === 'open').length}
                </div>
              </div>
            </div>

            <div className="flex flex-wrap gap-3 pt-2">
              <button
                onClick={handleTriggerBuild}
                disabled={busyAction !== null}
                className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-white text-xs font-semibold flex items-center gap-2 cursor-pointer"
              >
                <Rocket className="w-4 h-4" />
                <span>{busyAction === 'build' ? 'Building Project...' : 'Launch Multi-Agent Build'}</span>
              </button>

              <button
                onClick={handleRunRepairLoop}
                disabled={busyAction !== null}
                className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white text-xs font-semibold flex items-center gap-2 cursor-pointer"
              >
                <Bug className="w-4 h-4 text-rose-400" />
                <span>{busyAction === 'repair' ? 'Running QA Repair...' : 'Run Finch -> Clover QA Loop'}</span>
              </button>
            </div>
          </div>

          <div className="lg:col-span-5 bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-3">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Activity className="w-4 h-4 text-emerald-400" />
              <span>Saved Execution Checkpoints</span>
            </h2>
            {checkpoints.length === 0 ? (
              <p className="text-xs text-slate-400">
                No loop checkpoints recorded yet. Execute a build or repair cycle to track iteration snapshots.
              </p>
            ) : (
              <div className="space-y-2 max-h-60 overflow-y-auto">
                {checkpoints.map((c) => (
                  <div key={c.id} className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs flex justify-between">
                    <div>
                      <div className="font-semibold text-white">
                        {c.agent_id} &bull; {c.task_id}
                      </div>
                      <div className="text-slate-400 font-mono text-[11px]">Iteration {c.iteration}</div>
                    </div>
                    <span className="text-cyan-400 font-mono uppercase">{c.status}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {tab === 'chat' && (
        <div className="space-y-4">
          {/* UPPER SECTION: AgentCraft 3D Minecraft Office with Peer Discussions & Speech Bubbles */}
          <AgentCraftWorld3D
            agents={agents}
            tasks={tasks}
            decisions={decisions}
            activeProject={project}
            speechBubbles={speechBubbles}
            messages={messages}
            compactHeight
            expanded={worldExpanded}
            onToggleExpand={() => setWorldExpanded((e) => !e)}
            onMentionAgent={(name) => setPrefillMention({ agentName: name, ts: Date.now() })}
            onAnswerDecision={onAnswerDecision}
            onPauseAgent={onPauseAgent}
            onResumeAgent={onResumeAgent}
          />

          {/* Live Autonomous Build Status Banner */}
          {(isAutoBuilding || busyAction === 'build') && (
            <div className="p-3.5 rounded-2xl bg-indigo-950/60 border border-indigo-500/40 flex items-center justify-between gap-3">
              <div className="flex items-center space-x-3">
                <span className="w-2.5 h-2.5 rounded-full bg-cyan-400 animate-ping shrink-0" />
                <span className="text-xs font-medium text-cyan-200">
                  Your Minecraft office team is autonomously planning, coding, testing &amp; resolving any errors together — no approvals required. Your exact project will appear below upon completion.
                </span>
              </div>
            </div>
          )}

          {/* EXACT COMPLETED PROJECT SHOWCASE (Auto-revealed when built!) */}
          {hasLiveHtml && (
            <div className="rounded-2xl border border-emerald-500/40 bg-slate-900/85 overflow-hidden shadow-xl">
              <div className="px-4 py-2.5 bg-emerald-950/40 border-b border-emerald-500/30 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center space-x-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span className="text-xs font-bold text-white">
                    Completed Project Showcase &mdash; {project.name}
                  </span>
                  <span className="px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-[10px] font-mono">
                    {files.length} FILES BUILT
                  </span>
                </div>
                <div className="flex items-center space-x-2">
                  <button
                    type="button"
                    onClick={() => setPreviewNonce((n) => n + 1)}
                    className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-[11px] text-slate-200 flex items-center gap-1 cursor-pointer"
                  >
                    <RefreshCw className="w-3 h-3" />
                    <span>Refresh</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setTab('source')}
                    className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-[11px] text-cyan-300 flex items-center gap-1 cursor-pointer"
                  >
                    <Code2 className="w-3 h-3" />
                    <span>Inspect Code</span>
                  </button>
                  <a
                    href={livePreviewUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="px-2.5 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-[11px] font-semibold text-white flex items-center gap-1"
                  >
                    <ExternalLink className="w-3 h-3" />
                    <span>Open App</span>
                  </a>
                  <button
                    type="button"
                    onClick={() => setShowInlineLiveProject((s) => !s)}
                    className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-700 text-[11px] text-slate-300 cursor-pointer"
                  >
                    {showInlineLiveProject ? 'Minimize' : 'Expand App'}
                  </button>
                </div>
              </div>

              {showInlineLiveProject && (
                <div>
                  {hasLiveHtml && htmlPages.length > 1 && (
                    <div className="flex items-center gap-1.5 p-2 bg-slate-900 border-b border-slate-800 overflow-x-auto">
                      <span className="text-[11px] font-mono text-cyan-400 font-bold px-2 py-0.5 rounded bg-cyan-950/80 border border-cyan-800/80 flex items-center gap-1 shrink-0">
                        <Globe className="w-3 h-3 text-cyan-400" />
                        Pages ({htmlPages.length}):
                      </span>
                      {htmlPages.map((page) => {
                        const pageName = page.replace('src/static/', '');
                        const isActive = (activePreviewFile === page);
                        return (
                          <button
                            key={page}
                            type="button"
                            onClick={() => setSelectedPreviewPage(page)}
                            className={`px-2.5 py-1 rounded-md text-[11px] font-mono transition-all cursor-pointer flex items-center gap-1.5 shrink-0 ${
                              isActive
                                ? 'bg-cyan-600 text-white font-bold shadow'
                                : 'bg-slate-950 text-slate-300 hover:text-white hover:bg-slate-800 border border-slate-800'
                            }`}
                          >
                            <span>{getPageIcon(pageName)}</span>
                            <span>{pageName}</span>
                          </button>
                        );
                      })}
                    </div>
                  )}
                  <div className="grid grid-cols-1 lg:grid-cols-12">
                    <div className="lg:col-span-9 bg-slate-950 h-[440px]">
                      <iframe
                        title={`Live Preview - ${project.name}`}
                        src={livePreviewUrl}
                        sandbox="allow-scripts allow-forms allow-modals allow-same-origin"
                        className="w-full h-full border-0 bg-slate-950"
                      />
                    </div>
                    <div className="lg:col-span-3 border-t lg:border-t-0 lg:border-l border-slate-800 p-3 bg-slate-900/70 max-h-[440px] overflow-y-auto space-y-1.5">
                      <div className="text-[10px] font-mono uppercase text-slate-400 px-1 pb-1">
                        Exact Built Files
                      </div>
                      {files.map((f) => (
                        <button
                          key={f}
                          type="button"
                          onClick={() => {
                            setSelectedFile(f);
                            setTab('source');
                          }}
                          className="w-full text-left px-2.5 py-1.5 rounded-lg bg-slate-950/80 hover:bg-indigo-500/15 border border-slate-800 text-[11px] font-mono text-cyan-300 truncate cursor-pointer"
                        >
                          {f}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* LOWER SECTION: ChatGPT-style Project Conversation */}
          <MarlowChatView
            project={project}
            projects={projects}
            conversations={conversations}
            activeConversationId={activeConversationId || conversations[0]?.id || null}
            messages={messages}
            agents={agents}
            decisions={decisions}
            embeddedBelow3D
            prefillMention={prefillMention}
            onSelectProject={onSelectProject}
            onCreateProjectPrompt={onCreateProjectPrompt}
            onSelectConversation={onSelectConversation}
            onConversationsUpdated={(next) => onWorkspaceUpdated((prev) => ({ ...prev, conversations: next }))}
            onMessagesAppended={(added: ProjectChatMessage[]) =>
              onWorkspaceUpdated((prev) => {
                const existingIds = new Set(prev.messages.map((m) => m.id));
                const fresh = added.filter((m) => !existingIds.has(m.id));
                return { ...prev, messages: [...prev.messages, ...fresh] };
              })
            }
            onRefreshWorkspace={onRefreshWorkspace}
            onAnswerDecision={onAnswerDecision}
            onPauseAgent={onPauseAgent}
            onResumeAgent={onResumeAgent}
          />
        </div>
      )}

      {tab === 'live' && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/80 overflow-hidden shadow-2xl">
          <div className="px-4 py-3 bg-slate-950 border-b border-slate-800 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-bold text-white flex items-center gap-2">
                <Eye className="w-4 h-4 text-emerald-400" />
                <span>Exact Running Project &mdash; {project.name}</span>
              </h2>
              <p className="text-[11px] text-slate-400">
                Live interactive build delivered by Marlow, Alder, Wren, Kit, Finch &amp; Clover.
              </p>
            </div>
            <div className="flex items-center gap-2">
              {!hasLiveHtml && (
                <button
                  type="button"
                  onClick={handleTriggerBuild}
                  disabled={busyAction !== null || isAutoBuilding}
                  className="px-3.5 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-xs font-semibold text-white flex items-center gap-1.5 cursor-pointer"
                >
                  <Rocket className="w-3.5 h-3.5" />
                  <span>{busyAction === 'build' || isAutoBuilding ? 'Building Project...' : 'Build Project Now'}</span>
                </button>
              )}
              {hasLiveHtml && (
                <a
                  href={livePreviewUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-xs font-semibold text-white flex items-center gap-1.5"
                >
                  <ExternalLink className="w-3.5 h-3.5" />
                  <span>Open Fullscreen Tab</span>
                </a>
              )}
            </div>
          </div>

          {hasLiveHtml && htmlPages.length > 1 && (
            <div className="flex items-center gap-1.5 p-2.5 bg-slate-900 border-b border-slate-800 overflow-x-auto">
              <span className="text-xs font-mono text-cyan-400 font-bold px-2.5 py-1 rounded-lg bg-cyan-950/80 border border-cyan-800/80 flex items-center gap-1.5 shrink-0">
                <Globe className="w-3.5 h-3.5 text-cyan-400" />
                Multi-Page Web Application ({htmlPages.length} Pages):
              </span>
              {htmlPages.map((page) => {
                const pageName = page.replace('src/static/', '');
                const isActive = (activePreviewFile === page);
                return (
                  <button
                    key={page}
                    type="button"
                    onClick={() => setSelectedPreviewPage(page)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-mono transition-all cursor-pointer flex items-center gap-1.5 shrink-0 ${
                      isActive
                        ? 'bg-gradient-to-r from-cyan-600 to-blue-600 text-white font-bold shadow-md shadow-cyan-950'
                        : 'bg-slate-950 text-slate-300 hover:text-white hover:bg-slate-800 border border-slate-800'
                    }`}
                  >
                    <span>{getPageIcon(pageName)}</span>
                    <span>{pageName}</span>
                  </button>
                );
              })}
            </div>
          )}
          {hasLiveHtml ? (
            <iframe
              title={`Exact Project - ${project.name}`}
              src={livePreviewUrl}
              sandbox="allow-scripts allow-forms allow-modals allow-same-origin"
              className="w-full h-[640px] border-0 bg-slate-950"
            />
          ) : (
            <div className="p-12 text-center space-y-3">
              <Rocket className="w-10 h-10 text-cyan-400 mx-auto" />
              <div className="text-sm font-semibold text-white">
                {isAutoBuilding ? 'Office team is building your live project right now...' : 'Project files have not finished compiling yet.'}
              </div>
              <div className="text-xs text-slate-400">
                Once complete, your interactive web application renders live right here.
              </div>
            </div>
          )}
        </div>
      )}

      {tab === 'headquarters' && (
        <AgentCraftWorld3D
          agents={agents}
          tasks={tasks}
          decisions={decisions}
          activeProject={project}
          speechBubbles={speechBubbles}
          messages={messages}
          onMentionAgent={(name) => {
            setPrefillMention({ agentName: name, ts: Date.now() });
            setTab('chat');
          }}
          onAnswerDecision={onAnswerDecision}
          onPauseAgent={onPauseAgent}
          onResumeAgent={onResumeAgent}
        />
      )}

      {tab === 'agents' && (
        <AgentManagementView
          agents={agents}
          onReassignModel={onReassignModel}
          onPauseAgent={onPauseAgent}
          onResumeAgent={onResumeAgent}
        />
      )}

      {tab === 'tasks' && (
        <TaskBoardView
          tasks={tasks}
          agents={agents}
          onCreateTask={async (t) => {
            const created = await api.createTask({ ...t, repo_id: project.id });
            onWorkspaceUpdated((prev) => ({ ...prev, tasks: [...prev.tasks, created] }));
          }}
        />
      )}

      {tab === 'architecture' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-3">
          <h2 className="text-base font-bold text-white">Alder &amp; Juniper Architecture Specification</h2>
          <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-slate-200 whitespace-pre-wrap max-h-[500px] overflow-y-auto">
            {archContent || 'Architecture RFC has not been generated yet. Click "Launch Multi-Agent Build" in Overview or chat with @Alder.'}
          </pre>
        </div>
      )}

      {tab === 'source' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          <div className="lg:col-span-4 bg-slate-900/75 border border-slate-800 rounded-2xl p-4 space-y-2 max-h-[540px] overflow-y-auto">
            <h3 className="text-xs font-bold text-slate-400 uppercase font-mono mb-2">
              Workspace Files ({files.length})
            </h3>
            {files.length === 0 ? (
              <div className="text-xs text-slate-500">No files generated yet.</div>
            ) : (
              files.map((f) => (
                <button
                  key={f}
                  onClick={() => setSelectedFile(f)}
                  className={`w-full text-left px-3 py-2 rounded-lg text-xs font-mono truncate cursor-pointer ${
                    selectedFile === f
                      ? 'bg-indigo-500/20 text-cyan-300 border border-indigo-500/40'
                      : 'text-slate-300 hover:bg-slate-800'
                  }`}
                >
                  {f}
                </button>
              ))
            )}
          </div>

          <div className="lg:col-span-8 bg-slate-900/75 border border-slate-800 rounded-2xl overflow-hidden flex flex-col max-h-[540px]">
            <div className="px-4 py-2.5 bg-slate-950 border-b border-slate-800 flex items-center justify-between">
              <span className="text-xs font-mono text-cyan-300">{selectedFile || 'Select a file'}</span>
              {selectedFile && (
                <button
                  onClick={handleDownloadSourceFile}
                  className="px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-white flex items-center gap-1.5 cursor-pointer"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>Download</span>
                </button>
              )}
            </div>
            <pre className="p-4 flex-1 overflow-auto text-xs font-mono text-emerald-300 bg-slate-950/60">
              <code>{fileContent || '// Select a file on the left to inspect source code.'}</code>
            </pre>
          </div>
        </div>
      )}

      {tab === 'testing' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-bold text-white">Finch QA &amp; Clover Bug-Repair Loop</h2>
              <p className="text-xs text-slate-400">
                Runs real pytest verification -&gt; Clover isolated repair -&gt; Rowan review -&gt; Sable audit -&gt; Ash latency profiling.
              </p>
            </div>
            <button
              onClick={handleRunRepairLoop}
              disabled={busyAction !== null}
              className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 cursor-pointer"
            >
              <TestTube2 className="w-4 h-4" />
              <span>{busyAction === 'repair' ? 'Executing Loop...' : 'Run QA & Repair Loop'}</span>
            </button>
          </div>

          {repairReport && (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-3 text-xs font-mono">
                <span className={`px-3 py-1 rounded-lg ${repairReport.passed ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'}`}>
                  Passed: {String(repairReport.passed)}
                </span>
                <span className="px-3 py-1 rounded-lg bg-slate-800 text-slate-200">
                  Repair Cycles: {repairReport.cycles_executed}
                </span>
                <span className="px-3 py-1 rounded-lg bg-slate-800 text-cyan-300">
                  Latency: {repairReport.ash_latency_ms}ms
                </span>
              </div>
              <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-slate-300 whitespace-pre-wrap max-h-80 overflow-y-auto">
                {repairReport.test_output}
              </pre>
            </div>
          )}
        </div>
      )}

      {tab === 'security' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-bold text-white">Sable AppSec &amp; Secret Leak Audit</h2>
              <p className="text-xs text-slate-400">
                Scans workspace files for leaked credentials, private keys, and hazardous calls.
              </p>
            </div>
            <button
              onClick={handleRunSecurityAudit}
              disabled={busyAction !== null}
              className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold flex items-center gap-2 cursor-pointer"
            >
              <Shield className="w-4 h-4" />
              <span>{busyAction === 'security' ? 'Scanning...' : 'Run Sable Security Scan'}</span>
            </button>
          </div>
          {securityOutput && (
            <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-emerald-300 whitespace-pre-wrap">
              {securityOutput}
            </pre>
          )}
        </div>
      )}

      {tab === 'docs' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-3">
          <h2 className="text-base font-bold text-white">Piper Technical Documentation</h2>
          <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-slate-200 whitespace-pre-wrap max-h-[500px] overflow-y-auto">
            {docContent || 'README documentation has not been generated yet.'}
          </pre>
        </div>
      )}

      {tab === 'analytics' && (
        <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4">
          <h2 className="text-base font-bold text-white">Project Analytics</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-slate-400 font-mono">TASKS COMPLETED</div>
              <div className="text-2xl font-bold text-emerald-400 font-mono mt-1">
                {tasks.filter((t) => t.status === 'done').length} / {tasks.length}
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-slate-400 font-mono">CHAT MESSAGES</div>
              <div className="text-2xl font-bold text-cyan-400 font-mono mt-1">{messages.length}</div>
            </div>
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-slate-400 font-mono">WORKSPACE FILES</div>
              <div className="text-2xl font-bold text-indigo-400 font-mono mt-1">{files.length}</div>
            </div>
          </div>
        </div>
      )}

      {tab === 'settings' && (
        <form onSubmit={handleSaveProjectSettings} className="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4 max-w-2xl">
          <h2 className="text-base font-bold text-white">Project Configuration &amp; Operating Mode</h2>
          {savedNotice && (
            <div className="p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-xs text-emerald-300 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" />
              <span>{savedNotice}</span>
            </div>
          )}

          <div>
            <label className="text-xs text-slate-300 block mb-1">Project Name</label>
            <input
              type="text"
              value={editName}
              onChange={(e) => setEditName(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
            />
          </div>

          <div>
            <label className="text-xs text-slate-300 block mb-1">Description</label>
            <textarea
              rows={3}
              value={editDesc}
              onChange={(e) => setEditDesc(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-slate-300 block mb-1">Operating Mode</label>
              <select
                value={editMode}
                onChange={(e) => setEditMode(e.target.value as OperatingMode)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-sm text-white"
              >
                <option value="supervised">Supervised Mode</option>
                <option value="balanced">Balanced Mode</option>
                <option value="autonomous">Autonomous Mode</option>
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-300 block mb-1">GitHub Repo URL</label>
              <input
                type="text"
                value={editGithub}
                onChange={(e) => setEditGithub(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs font-mono text-white"
              />
            </div>
          </div>

          <button
            type="submit"
            className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-white text-xs font-semibold cursor-pointer"
          >
            Save Project Settings
          </button>

          {onDeleteProject && (
            <div className="pt-4 mt-4 border-t border-rose-900/50 flex items-center justify-between gap-4">
              <div>
                <div className="text-xs font-bold text-rose-300">Delete Project</div>
                <div className="text-[11px] text-slate-400">
                  Permanently remove this project, its conversations, tasks, and generated files.
                </div>
              </div>
              {confirmDelete ? (
                <div className="flex items-center gap-2 shrink-0">
                  <button
                    type="button"
                    onClick={() => setConfirmDelete(false)}
                    className="px-3 py-2 rounded-xl bg-slate-800 text-slate-300 text-xs cursor-pointer"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    disabled={busyAction === 'delete'}
                    onClick={async () => {
                      setBusyAction('delete');
                      try {
                        await onDeleteProject(project.id);
                      } finally {
                        setBusyAction(null);
                        setConfirmDelete(false);
                      }
                    }}
                    className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold cursor-pointer disabled:opacity-50"
                  >
                    {busyAction === 'delete' ? 'Deleting...' : 'Confirm Delete'}
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  onClick={() => setConfirmDelete(true)}
                  className="px-4 py-2 rounded-xl bg-rose-950/70 hover:bg-rose-600 border border-rose-700/60 text-rose-200 hover:text-white text-xs font-semibold flex items-center gap-1.5 cursor-pointer shrink-0"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                  <span>Delete Project</span>
                </button>
              )}
            </div>
          )}
        </form>
      )}
    </div>
  );
};
