import React, { useState } from 'react';
import {
  Bell,
  CheckCircle,
  Filter,
  MessageSquare,
  Radio,
  Send,
  Sparkles,
  Users,
} from 'lucide-react';
import { Agent, ChatMessage } from '../types';

interface CommunicationViewProps {
  agents: Agent[];
  messages: ChatMessage[];
  onBroadcastAnnouncement: (content: string) => Promise<void>;
}

export const CommunicationView: React.FC<CommunicationViewProps> = ({
  agents,
  messages,
  onBroadcastAnnouncement,
}) => {
  const [filterAgent, setFilterAgent] = useState<string>('all');
  const [broadcastText, setBroadcastText] = useState('');
  const [sending, setSending] = useState(false);

  // Sample seed messages if empty
  const defaultMessages: ChatMessage[] = [
    {
      id: 'm1',
      sender_id: 'marlow',
      recipient_id: 'all',
      content: 'Goal initiated: Decomposing E-Commerce Platform into 16 cross-department tasks.',
      message_type: 'directive',
      timestamp: Date.now() - 360000,
    },
    {
      id: 'm2',
      sender_id: 'juniper',
      recipient_id: 'alder',
      content: 'Research complete on high-performance FastAPI async routing and PostgreSQL pool sizing.',
      message_type: 'handover',
      task_id: 't1',
      timestamp: Date.now() - 280000,
    },
    {
      id: 'm3',
      sender_id: 'alder',
      recipient_id: 'kit',
      content: 'System architecture finalized. Worktree branched for backend development: task-kit-backend.',
      message_type: 'handover',
      task_id: 't2',
      timestamp: Date.now() - 190000,
    },
    {
      id: 'm4',
      sender_id: 'kit',
      recipient_id: 'finch',
      content: 'Completed auth endpoints and product catalog routes. Handing off for automated pytest suite.',
      message_type: 'handover',
      task_id: 't3',
      timestamp: Date.now() - 90000,
    },
    {
      id: 'm5',
      sender_id: 'finch',
      recipient_id: 'rowan',
      content: 'All 41 test assertions passed (100% pass rate). Requesting Rowan code review and merge gate.',
      message_type: 'review_request',
      task_id: 't4',
      timestamp: Date.now() - 25000,
    },
  ];

  const allMessages = messages.length > 0 ? messages : defaultMessages;

  const filteredMessages =
    filterAgent === 'all'
      ? allMessages
      : allMessages.filter(
          (m) => m.sender_id === filterAgent || m.recipient_id === filterAgent
        );

  const handleBroadcast = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!broadcastText.trim()) return;
    setSending(true);
    try {
      await onBroadcastAnnouncement(broadcastText);
      setBroadcastText('');
    } finally {
      setSending(false);
    }
  };

  const getBadgeColor = (type: string) => {
    switch (type) {
      case 'directive':
        return 'bg-purple-950 text-purple-400 border-purple-800';
      case 'handover':
        return 'bg-cyan-950 text-cyan-400 border-cyan-800';
      case 'review_request':
        return 'bg-amber-950 text-amber-400 border-amber-800';
      default:
        return 'bg-slate-800 text-slate-300 border-slate-700';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 bg-slate-900/60 p-5 rounded-2xl border border-slate-800">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-cyan-400" />
            Communication Hub & Inter-Agent Stream
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Real-time multi-agent message feed, structured handoffs, and organizational broadcasts.
          </p>
        </div>

        {/* Filter by agent */}
        <div className="flex items-center space-x-2">
          <Filter className="w-4 h-4 text-slate-400" />
          <select
            value={filterAgent}
            onChange={(e) => setFilterAgent(e.target.value)}
            className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-cyan-300 focus:outline-none focus:border-cyan-500 cursor-pointer"
          >
            <option value="all">All Agents</option>
            {agents.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Broadcast Announcement Bar */}
      <form
        onSubmit={handleBroadcast}
        className="flex items-center gap-2 bg-slate-900/60 p-4 rounded-xl border border-slate-800"
      >
        <Radio className="w-5 h-5 text-purple-400 shrink-0 ml-1" />
        <input
          type="text"
          placeholder="Broadcast high-priority directive to all 18 AI agents..."
          value={broadcastText}
          onChange={(e) => setBroadcastText(e.target.value)}
          className="flex-1 px-3.5 py-2 rounded-lg bg-slate-950 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500"
        />
        <button
          type="submit"
          disabled={sending || !broadcastText.trim()}
          className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-purple-600 hover:bg-purple-500 disabled:opacity-50 text-white font-medium text-xs shadow-md transition-all cursor-pointer shrink-0"
        >
          <Send className="w-3.5 h-3.5" />
          <span>{sending ? 'Broadcasting...' : 'Broadcast'}</span>
        </button>
      </form>

      {/* Message Stream */}
      <div className="bg-slate-900/50 p-5 rounded-2xl border border-slate-800 space-y-3 max-h-[600px] overflow-y-auto">
        {filteredMessages.map((msg) => (
          <div
            key={msg.id}
            className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 hover:border-slate-700 transition-all space-y-2"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <span className="font-bold text-xs font-mono text-cyan-400">
                  {msg.sender_id.toUpperCase()}
                </span>
                <span className="text-slate-500 text-xs font-mono">→</span>
                <span className="font-bold text-xs font-mono text-blue-400">
                  {msg.recipient_id.toUpperCase()}
                </span>
                <span
                  className={`text-[9px] px-2 py-0.5 rounded font-mono font-bold uppercase border ${getBadgeColor(
                    msg.message_type
                  )}`}
                >
                  {msg.message_type}
                </span>
              </div>
              <span className="text-[11px] text-slate-500 font-mono">
                {new Date(msg.timestamp).toLocaleTimeString()}
              </span>
            </div>

            <p className="text-xs text-slate-200 leading-relaxed font-sans">{msg.content}</p>

            {msg.task_id && (
              <div className="text-[10px] text-slate-400 font-mono flex items-center space-x-1 pt-1 border-t border-slate-900">
                <span>Associated Task:</span>
                <span className="text-cyan-300 font-bold">{msg.task_id.toUpperCase()}</span>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
