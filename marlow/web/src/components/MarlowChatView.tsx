import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  AlertTriangle,
  Bot,
  Check,
  CheckCircle2,
  Code2,
  Copy,
  Download,
  Edit3,
  FileCode,
  FolderPlus,
  Image as ImageIcon,
  MessageSquarePlus,
  Paperclip,
  Pause,
  Play,
  Rocket,
  Send,
  ShieldAlert,
  Sparkles,
  Trash2,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import {
  Agent,
  ChatAttachment,
  Conversation,
  Decision,
  Project,
  ProjectChatMessage,
} from '../types';

interface MarlowChatViewProps {
  project: Project | null;
  projects: Project[];
  conversations: Conversation[];
  activeConversationId: string | null;
  messages: ProjectChatMessage[];
  agents: Agent[];
  decisions: Decision[];
  embeddedBelow3D?: boolean;
  prefillMention?: { agentName: string; ts: number } | null;
  onSelectProject: (projectId: string) => void;
  onCreateProjectPrompt: () => void;
  onSelectConversation: (conversationId: string) => void;
  onConversationsUpdated: (conversations: Conversation[]) => void;
  onMessagesAppended: (newMsgs: ProjectChatMessage[]) => void;
  onRefreshWorkspace: () => Promise<void>;
  onAnswerDecision: (decisionId: string, option: string, text?: string) => Promise<void>;
  onPauseAgent: (agentId: string) => Promise<void>;
  onResumeAgent: (agentId: string) => Promise<void>;
}

const PORTRAIT_AGENT_IDS = new Set(['marlow', 'juniper', 'kit', 'wren', 'rowan', 'tove']);

const ROLE_SUBTITLES: Record<string, string> = {
  marlow: 'Main Agent • Project Manager',
  alder: 'Architect Agent',
  kit: 'Developer Agent',
  wren: 'Designer Agent',
  finch: 'Tester Agent',
  clover: 'Debugger Agent',
};

const CATEGORY_STYLE: Record<string, string> = {
  information: 'bg-slate-800 text-slate-300 border-slate-700',
  question: 'bg-purple-500/15 text-purple-300 border-purple-500/30',
  progress_update: 'bg-blue-500/15 text-blue-300 border-blue-500/30',
  bug_report: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
  approval_request: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
  critical_alert: 'bg-red-500/20 text-red-300 border-red-500/40',
  completed_task: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  user_message: 'bg-indigo-500/20 text-indigo-200 border-indigo-500/40',
};

function renderFormattedMessage(
  text: string,
  onCopy: (code: string, key: string) => void,
  copiedKey: string | null,
  msgId: string
) {
  const parts = text.split(/(```[\s\S]*?```)/g);
  return (
    <div className="space-y-2.5 text-xs leading-relaxed text-slate-200 whitespace-pre-wrap break-words">
      {parts.map((part, idx) => {
        if (part.startsWith('```') && part.endsWith('```')) {
          const inner = part.slice(3, -3);
          const firstNewline = inner.indexOf('\n');
          const lang = firstNewline >= 0 ? inner.slice(0, firstNewline).trim() || 'code' : 'code';
          const code = firstNewline >= 0 ? inner.slice(firstNewline + 1) : inner;
          const blockKey = `${msgId}-${idx}`;

          const handleDownload = () => {
            const ext = lang === 'python' ? 'py' : lang === 'typescript' ? 'ts' : lang === 'html' ? 'html' : 'txt';
            const blob = new Blob([code], { type: 'text/plain;charset=utf-8' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `marlow_snippet_${idx}.${ext}`;
            a.click();
            URL.revokeObjectURL(url);
          };

          return (
            <div key={blockKey} className="rounded-xl overflow-hidden border border-slate-700 bg-slate-950 my-2">
              <div className="flex items-center justify-between px-3 py-1.5 bg-slate-900 border-b border-slate-800 text-[11px] font-mono text-slate-400">
                <span className="flex items-center gap-1.5 text-cyan-400">
                  <Code2 className="w-3.5 h-3.5" />
                  {lang}
                </span>
                <div className="flex items-center space-x-2">
                  <button
                    type="button"
                    onClick={() => onCopy(code, blockKey)}
                    className="flex items-center gap-1 text-slate-300 hover:text-white cursor-pointer"
                  >
                    {copiedKey === blockKey ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                    <span>{copiedKey === blockKey ? 'Copied' : 'Copy'}</span>
                  </button>
                  <button
                    type="button"
                    onClick={handleDownload}
                    className="flex items-center gap-1 text-slate-300 hover:text-white cursor-pointer"
                  >
                    <Download className="w-3 h-3" />
                    <span>Save</span>
                  </button>
                </div>
              </div>
              <pre className="p-3 overflow-x-auto text-[11px] font-mono text-emerald-300 whitespace-pre">
                <code>{code}</code>
              </pre>
            </div>
          );
        }
        return <span key={`${msgId}-t-${idx}`}>{part}</span>;
      })}
    </div>
  );
}

export const MarlowChatView: React.FC<MarlowChatViewProps> = ({
  project,
  projects,
  conversations,
  activeConversationId,
  messages,
  agents,
  decisions,
  embeddedBelow3D = false,
  prefillMention,
  onSelectProject,
  onCreateProjectPrompt,
  onSelectConversation,
  onConversationsUpdated,
  onMessagesAppended,
  onRefreshWorkspace,
  onAnswerDecision,
  onPauseAgent,
  onResumeAgent,
}) => {
  const [input, setInput] = useState('');
  const [attachments, setAttachments] = useState<ChatAttachment[]>([]);
  const [sending, setSending] = useState(false);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameTitle, setRenameTitle] = useState('');
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const activeMessages = useMemo(
    () =>
      messages.filter((m) =>
        activeConversationId ? m.conversation_id === activeConversationId : true
      ),
    [messages, activeConversationId]
  );

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
  }, [activeMessages.length, sending]);

  useEffect(() => {
    if (prefillMention?.agentName) {
      setInput((prev) => `${prev ? `${prev.trim()} ` : ''}@${prefillMention.agentName} `);
    }
  }, [prefillMention?.ts]);

  const handleCopy = (code: string, key: string) => {
    navigator.clipboard.writeText(code).catch(() => {});
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 1800);
  };

  if (!project) {
    return (
      <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-10 text-center max-w-2xl mx-auto space-y-4">
        <Bot className="w-12 h-12 text-indigo-400 mx-auto" />
        <h2 className="text-xl font-bold text-white">Select or Create a Project to Chat with Marlow</h2>
        <p className="text-xs text-slate-400">
          Conversations are isolated per project so memory, requirements, tasks, and source code never leak between projects.
        </p>
        <div className="flex flex-wrap justify-center gap-3 pt-2">
          {projects.slice(0, 3).map((p) => (
            <button
              key={p.id}
              onClick={() => onSelectProject(p.id)}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white cursor-pointer"
            >
              Open {p.name}
            </button>
          ))}
          <button
            onClick={onCreateProjectPrompt}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 text-xs font-semibold text-white flex items-center gap-1.5 cursor-pointer"
          >
            <FolderPlus className="w-4 h-4" />
            <span>Create New Project</span>
          </button>
        </div>
      </div>
    );
  }

  const handleNewChat = async () => {
    const conv = await api.createConversation(project.id, `Session ${conversations.length + 1}`);
    onConversationsUpdated([conv, ...conversations]);
    onSelectConversation(conv.id);
    await onRefreshWorkspace();
  };

  const handleRenameSubmit = async (cid: string) => {
    if (!renameTitle.trim()) return;
    const updated = await api.renameConversation(project.id, cid, renameTitle.trim());
    onConversationsUpdated(conversations.map((c) => (c.id === cid ? updated : c)));
    setRenamingId(null);
  };

  const handleDeleteConfirm = async (cid: string) => {
    await api.deleteConversation(project.id, cid);
    const remaining = conversations.filter((c) => c.id !== cid);
    onConversationsUpdated(remaining);
    if (activeConversationId === cid && remaining.length > 0) {
      onSelectConversation(remaining[0].id);
    }
    setConfirmDeleteId(null);
    await onRefreshWorkspace();
  };

  const handleFileAttach = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    const isImage = file.type.startsWith('image/');
    reader.onload = () => {
      setAttachments((prev) => [
        ...prev,
        {
          name: file.name,
          type: isImage ? 'image' : file.name.endsWith('.py') || file.name.endsWith('.ts') ? 'code' : 'file',
          content: String(reader.result || '').slice(0, 8000),
        },
      ]);
    };
    if (isImage) {
      reader.readAsDataURL(file);
    } else {
      reader.readAsText(file);
    }
    e.target.value = '';
  };

  const handleSend = async (customPrompt?: string, executeBuild: boolean = false) => {
    const text = (customPrompt ?? input).trim();
    if (!text || !activeConversationId) return;
    setErrorBanner(null);
    setSending(true);
    try {
      const res = await api.sendProjectChat(project.id, activeConversationId, text, attachments, executeBuild);
      onMessagesAppended([res.user_message, ...res.agent_replies]);
      if (!customPrompt) setInput('');
      setAttachments([]);
      await onRefreshWorkspace();
    } catch (err: any) {
      setErrorBanner(err?.message || 'Unable to deliver chat message.');
    } finally {
      setSending(false);
    }
  };

  const quickMentions = ['Marlow', 'Juniper', 'Alder', 'Kit', 'Wren', 'Finch', 'Clover', 'Rowan', 'Sable'];

  return (
    <div
      className={`grid grid-cols-1 lg:grid-cols-12 gap-4 ${
        embeddedBelow3D ? 'h-[430px] min-h-[380px]' : 'h-[calc(100vh-11.5rem)] min-h-[600px]'
      }`}
    >
      {/* LEFT PANEL: Conversations & Project Selector */}
      <div className="lg:col-span-3 bg-slate-900/70 border border-slate-800 rounded-2xl p-3.5 flex flex-col justify-between overflow-hidden">
        <div className="space-y-3 flex-1 flex flex-col overflow-hidden">
          <button
            onClick={handleNewChat}
            className="w-full py-2.5 px-3 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white text-xs font-semibold flex items-center justify-center space-x-2 shadow-md cursor-pointer"
          >
            <MessageSquarePlus className="w-4 h-4" />
            <span>New Chat</span>
          </button>

          <div className="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
            <div className="text-[10px] font-mono uppercase text-slate-500">Current Project Context</div>
            <div className="text-xs font-bold text-white truncate">{project.name}</div>
            <div className="text-[11px] font-mono text-cyan-400">
              {project.language} &bull; {project.operating_mode.toUpperCase()}
            </div>
          </div>

          <div className="text-[10px] font-mono uppercase text-slate-500 px-1">
            Project Conversations ({conversations.length})
          </div>

          <div className="flex-1 overflow-y-auto space-y-1.5 pr-1">
            {conversations.map((conv) => {
              const isActive = conv.id === activeConversationId;
              return (
                <div
                  key={conv.id}
                  className={`group p-2 rounded-xl border text-xs transition-all ${
                    isActive
                      ? 'bg-indigo-500/15 border-indigo-500/40 text-white'
                      : 'bg-slate-950/40 border-slate-800/80 text-slate-400 hover:text-white'
                  }`}
                >
                  {renamingId === conv.id ? (
                    <div className="flex items-center space-x-1">
                      <input
                        type="text"
                        value={renameTitle}
                        onChange={(e) => setRenameTitle(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && handleRenameSubmit(conv.id)}
                        className="flex-1 bg-slate-950 border border-indigo-500 rounded px-2 py-0.5 text-xs text-white focus:outline-none"
                        autoFocus
                      />
                      <button onClick={() => handleRenameSubmit(conv.id)} className="text-emerald-400 cursor-pointer">
                        <Check className="w-3.5 h-3.5" />
                      </button>
                      <button onClick={() => setRenamingId(null)} className="text-slate-400 cursor-pointer">
                        <X className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  ) : (
                    <div className="flex items-center justify-between gap-2">
                      <button
                        onClick={() => onSelectConversation(conv.id)}
                        className="flex-1 text-left truncate font-medium cursor-pointer"
                      >
                        {conv.title}
                      </button>
                      <div className="flex items-center space-x-1 opacity-70 group-hover:opacity-100">
                        <button
                          onClick={() => {
                            setRenamingId(conv.id);
                            setRenameTitle(conv.title);
                          }}
                          title="Rename conversation"
                          className="p-0.5 hover:text-cyan-400 cursor-pointer"
                        >
                          <Edit3 className="w-3 h-3" />
                        </button>
                        {conversations.length > 1 && (
                          <button
                            onClick={() => setConfirmDeleteId(conv.id)}
                            title="Delete conversation"
                            className="p-0.5 hover:text-rose-400 cursor-pointer"
                          >
                            <Trash2 className="w-3 h-3" />
                          </button>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* CENTER: Main Chat Workspace */}
      <div className="lg:col-span-6 bg-slate-900/70 border border-slate-800 rounded-2xl flex flex-col overflow-hidden">
        {/* Chat Header */}
        <div className="px-4 py-3 border-b border-slate-800 bg-slate-950/60 flex items-center justify-between gap-3">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-indigo-600 to-cyan-500 flex items-center justify-center">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <div>
              <div className="text-sm font-bold text-white">Marlow AI &amp; 18-Agent Team</div>
              <div className="text-[11px] text-slate-400">
                Use <code className="text-cyan-400">@AgentName</code> to ask any specialist directly
              </div>
            </div>
          </div>

          <button
            type="button"
            disabled={sending}
            onClick={() => handleSend(`Build ${project.name}`, true)}
            className="px-3 py-1.5 rounded-lg bg-emerald-600/90 hover:bg-emerald-500 disabled:opacity-50 text-white text-xs font-semibold flex items-center space-x-1.5 cursor-pointer"
          >
            <Rocket className="w-3.5 h-3.5" />
            <span>{sending ? 'Building...' : 'Build & Update Project'}</span>
          </button>
        </div>

        {/* Messages Stream */}
        <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-4">
          {activeMessages.length === 0 ? (
            <div className="p-6 rounded-xl bg-slate-950/60 border border-slate-800 text-center space-y-2">
              <Sparkles className="w-7 h-7 text-cyan-400 mx-auto" />
              <h3 className="text-sm font-bold text-white">Marlow AI</h3>
              <p className="text-xs text-slate-400 max-w-md mx-auto">
                &ldquo;Hello! I&apos;m Marlow, your AI project manager. Tell me what you want to build, and I&apos;ll coordinate your development team.&rdquo;
              </p>
            </div>
          ) : (
            activeMessages.map((msg) => {
              const isUser = msg.category === 'user_message';
              const linkedDecision = msg.decision_id
                ? decisions.find((d) => d.id === msg.decision_id)
                : undefined;

              return (
                <div
                  key={msg.id}
                  className={`p-4 rounded-2xl border space-y-2 ${
                    isUser
                      ? 'bg-indigo-950/40 border-indigo-500/35 ml-6'
                      : 'bg-slate-950/80 border-slate-800 mr-4'
                  }`}
                >
                  {/* Sender Header Metadata */}
                  <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
                    <div className="flex flex-wrap items-center gap-2">
                      {!isUser && PORTRAIT_AGENT_IDS.has(msg.sender_id) && (
                        <img
                          src={`/agentcraft/portraits/${msg.sender_id}.png`}
                          alt={msg.sender_name}
                          className="w-5 h-5 rounded border border-slate-700"
                          style={{ imageRendering: 'pixelated' }}
                        />
                      )}
                      <span className="font-bold text-white">{msg.sender_name}</span>
                      {!isUser && ROLE_SUBTITLES[msg.sender_id] && (
                        <span className="px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/25 font-mono text-[10px]">
                          {ROLE_SUBTITLES[msg.sender_id]}
                        </span>
                      )}
                      {msg.department && (
                        <span className="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 font-mono text-[10px]">
                          {msg.department}
                        </span>
                      )}
                      {msg.assigned_model && (
                        <span className="px-1.5 py-0.5 rounded bg-cyan-500/10 text-cyan-300 border border-cyan-500/20 font-mono text-[10px]">
                          {msg.assigned_model}
                        </span>
                      )}
                      <span
                        className={`px-1.5 py-0.5 rounded border font-mono text-[10px] uppercase ${
                          CATEGORY_STYLE[msg.category] || CATEGORY_STYLE.information
                        }`}
                      >
                        {msg.category.replace('_', ' ')}
                      </span>
                    </div>

                    <span className="text-[10px] font-mono text-slate-500">
                      {new Date(msg.created_at).toLocaleTimeString()}
                    </span>
                  </div>

                  {/* Body with Code Highlight / Copy / Download */}
                  {renderFormattedMessage(msg.content, handleCopy, copiedKey, msg.id)}

                  {/* Attachments chips */}
                  {msg.attachments && msg.attachments.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {msg.attachments.map((att, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-[10px] font-mono text-cyan-300 flex items-center gap-1"
                        >
                          {att.type === 'image' ? <ImageIcon className="w-3 h-3" /> : <FileCode className="w-3 h-3" />}
                          {att.name}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Embedded Approval Buttons for Protected Operations */}
                  {linkedDecision && (
                    <div className="mt-2 pt-3 border-t border-slate-800 space-y-2">
                      <div className="flex items-center gap-1.5 text-xs font-semibold text-amber-300">
                        <ShieldAlert className="w-4 h-4" />
                        <span>{linkedDecision.question}</span>
                      </div>
                      {linkedDecision.status === 'open' ? (
                        <div className="flex flex-wrap gap-2">
                          {['Approve', 'Reject', 'Request Changes', 'Ask Agent'].map((opt) => (
                            <button
                              key={opt}
                              onClick={async () => {
                                await onAnswerDecision(linkedDecision.id, opt);
                                if (opt === 'Approve' && linkedDecision.kind === 'permission') {
                                  await handleSend('Approved — proceed with execution!', true);
                                }
                              }}
                              className={`px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer ${
                                opt === 'Approve'
                                  ? 'bg-emerald-600 hover:bg-emerald-500 text-white'
                                  : opt === 'Reject'
                                  ? 'bg-rose-600/80 hover:bg-rose-500 text-white'
                                  : 'bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700'
                              }`}
                            >
                              {opt}
                            </button>
                          ))}
                        </div>
                      ) : (
                        <div className="text-[11px] font-mono text-emerald-400 flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>Decision resolved: {linkedDecision.answer?.option || 'Answered'}</span>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })
          )}

          {sending && (
            <div className="p-3.5 rounded-2xl border border-cyan-500/30 bg-slate-950/90 mr-4 flex items-center space-x-3">
              <div className="w-2.5 h-2.5 rounded-full bg-cyan-400 animate-ping shrink-0" />
              <div className="text-xs text-cyan-300 font-medium">
                Main Agent (Marlow) is coordinating &amp; specialized agents are working in the 3D studio...
              </div>
            </div>
          )}
        </div>

        {/* Mention Quick Chips + Composer */}
        <div className="p-3 border-t border-slate-800 bg-slate-950/80 space-y-2">
          {errorBanner && (
            <div className="p-2 rounded-lg bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{errorBanner}</span>
            </div>
          )}

          {/* @Agent Mention Bar */}
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
            <span className="text-[10px] font-mono text-slate-500 shrink-0">Mention:</span>
            {quickMentions.map((name) => (
              <button
                key={name}
                type="button"
                onClick={() => setInput((prev) => `${prev ? `${prev} ` : ''}@${name} `)}
                className="px-2 py-0.5 rounded-full bg-slate-900 hover:bg-indigo-500/20 border border-slate-800 hover:border-indigo-500/40 text-[10px] font-mono text-cyan-300 shrink-0 cursor-pointer"
              >
                @{name}
              </button>
            ))}
          </div>

          {attachments.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {attachments.map((att, i) => (
                <span
                  key={i}
                  className="px-2 py-0.5 rounded-md bg-slate-800 text-[11px] font-mono text-slate-200 flex items-center gap-1.5"
                >
                  <span>{att.name}</span>
                  <button
                    type="button"
                    onClick={() => setAttachments((prev) => prev.filter((_, idx) => idx !== i))}
                    className="text-slate-400 hover:text-rose-400 cursor-pointer"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
            </div>
          )}

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
            className="flex items-end space-x-2"
          >
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              onChange={handleFileAttach}
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              title="Attach code, text file, or image"
              className="p-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 cursor-pointer"
            >
              <Paperclip className="w-4 h-4" />
            </button>

            <textarea
              rows={2}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="Ask MARLOW AI anything... (e.g. Create a login page for my website, or @Finch run tests)"
              className="flex-1 px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 resize-none"
            />

            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 disabled:opacity-50 text-white text-xs font-semibold flex items-center space-x-1.5 cursor-pointer"
            >
              <Send className="w-4 h-4" />
              <span>{sending ? 'Running...' : 'Send'}</span>
            </button>
          </form>
        </div>
      </div>

      {/* RIGHT PANEL: Real-Time Agent Activity Sidebar */}
      <div className="lg:col-span-3 bg-slate-900/70 border border-slate-800 rounded-2xl p-3.5 flex flex-col overflow-hidden">
        <div className="pb-2.5 mb-2.5 border-b border-slate-800 flex items-center justify-between">
          <div>
            <h3 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
              Live Agent Activity
            </h3>
            <p className="text-[11px] text-slate-400">Synced via FastAPI EventBus</p>
          </div>
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
        </div>

        <div className="flex-1 overflow-y-auto space-y-2 pr-1">
          {agents.map((agent) => (
            <div
              key={agent.id}
              className="p-2.5 rounded-xl bg-slate-950/75 border border-slate-800/80 space-y-1"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white">{agent.name}</span>
                <div className="flex items-center space-x-1.5">
                  <span
                    className={`px-1.5 py-0.5 rounded text-[9px] font-mono uppercase state-${
                      agent.paused ? 'paused' : agent.state
                    }`}
                  >
                    {agent.paused ? 'paused' : agent.state}
                  </span>
                  <button
                    onClick={() => (agent.paused ? onResumeAgent(agent.id) : onPauseAgent(agent.id))}
                    title={agent.paused ? 'Resume agent' : 'Pause agent'}
                    className="p-0.5 text-slate-400 hover:text-white cursor-pointer"
                  >
                    {agent.paused ? <Play className="w-3 h-3 text-emerald-400" /> : <Pause className="w-3 h-3" />}
                  </button>
                </div>
              </div>
              <div className="text-[10px] font-mono text-indigo-300 truncate">{agent.department}</div>
              <div className="text-[11px] text-slate-400 truncate">{agent.activity}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Delete Conversation Confirmation Modal */}
      {confirmDeleteId && (
        <div className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="w-full max-w-sm bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-4">
            <h3 className="text-sm font-bold text-white">Delete Conversation?</h3>
            <p className="text-xs text-slate-400">
              All messages in this thread will be permanently removed from PostgreSQL/SQLite.
            </p>
            <div className="flex justify-end space-x-2">
              <button
                onClick={() => setConfirmDeleteId(null)}
                className="px-3.5 py-1.5 rounded-lg bg-slate-800 text-xs text-slate-300 cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDeleteConfirm(confirmDeleteId)}
                className="px-3.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-xs text-white font-semibold cursor-pointer"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
