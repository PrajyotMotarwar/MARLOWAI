import React, { useState } from 'react';
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Clock,
  GitBranch,
  Layers,
  Plus,
  ShieldCheck,
  User,
} from 'lucide-react';
import { Agent, Task, TaskStatus } from '../types';

interface TaskBoardViewProps {
  tasks: Task[];
  agents: Agent[];
  onCreateTask: (task: Partial<Task>) => Promise<void>;
}

export const TaskBoardView: React.FC<TaskBoardViewProps> = ({
  tasks,
  agents,
  onCreateTask,
}) => {
  const [viewMode, setViewMode] = useState<'kanban' | 'dag'>('kanban');
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [assignee, setAssignee] = useState('kit');

  const columns: { status: TaskStatus; label: string; color: string; border: string }[] = [
    { status: 'todo', label: 'To Do', color: 'text-slate-400', border: 'border-slate-800' },
    { status: 'doing', label: 'In Progress', color: 'text-blue-400', border: 'border-blue-900/60' },
    { status: 'review', label: 'In Review', color: 'text-purple-400', border: 'border-purple-900/60' },
    { status: 'done', label: 'Completed', color: 'text-emerald-400', border: 'border-emerald-900/60' },
    { status: 'blocked', label: 'Blocked / Paused', color: 'text-rose-400', border: 'border-rose-900/60' },
  ];

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await onCreateTask({
      title,
      description,
      assignee,
      status: 'todo',
      priority: 1,
    });
    setTitle('');
    setDescription('');
    setShowCreateModal(false);
  };

  return (
    <div className="space-y-6">
      {/* View Header & Toggle */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 bg-slate-900/60 p-5 rounded-2xl border border-slate-800">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Layers className="w-5 h-5 text-cyan-400" />
            Task Management & Pipeline DAG
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Track real-time engineering worktrees, dependency handoffs, and CI/CD validation.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <div className="flex items-center bg-slate-950 p-1 rounded-lg border border-slate-800">
            <button
              onClick={() => setViewMode('kanban')}
              className={`px-3 py-1.5 rounded-md text-xs font-medium cursor-pointer transition-all ${
                viewMode === 'kanban' ? 'bg-cyan-600 text-white shadow' : 'text-slate-400 hover:text-white'
              }`}
            >
              Kanban Board
            </button>
            <button
              onClick={() => setViewMode('dag')}
              className={`px-3 py-1.5 rounded-md text-xs font-medium cursor-pointer transition-all ${
                viewMode === 'dag' ? 'bg-cyan-600 text-white shadow' : 'text-slate-400 hover:text-white'
              }`}
            >
              Pipeline DAG
            </button>
          </div>

          <button
            onClick={() => setShowCreateModal(true)}
            className="flex items-center space-x-1.5 px-3.5 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs shadow-md transition-all cursor-pointer"
          >
            <Plus className="w-4 h-4" />
            <span>New Task</span>
          </button>
        </div>
      </div>

      {/* Main Content: Kanban or DAG */}
      {viewMode === 'kanban' ? (
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
          {columns.map((col) => {
            const colTasks = tasks.filter((t) => t.status === col.status);
            return (
              <div
                key={col.status}
                className={`flex flex-col bg-slate-900/40 rounded-xl border ${col.border} p-3.5 min-h-[500px]`}
              >
                {/* Column Header */}
                <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-800">
                  <div className="flex items-center space-x-2">
                    <span className={`font-bold text-xs uppercase tracking-wider ${col.color}`}>
                      {col.label}
                    </span>
                  </div>
                  <span className="text-xs font-mono px-2 py-0.5 rounded-full bg-slate-950 text-slate-400 border border-slate-800">
                    {colTasks.length}
                  </span>
                </div>

                {/* Column Cards */}
                <div className="space-y-3 flex-1 overflow-y-auto">
                  {colTasks.length === 0 ? (
                    <div className="text-[11px] text-slate-600 text-center py-8 font-mono">
                      Empty
                    </div>
                  ) : (
                    colTasks.map((task) => (
                      <div
                        key={task.id}
                        className="p-3.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 transition-all space-y-2.5 shadow-sm"
                      >
                        <div className="flex items-center justify-between">
                          <span className="text-[10px] font-mono font-bold text-cyan-400">
                            {task.id.toUpperCase()}
                          </span>
                          {task.ci && task.ci !== 'unknown' && (
                            <span
                              className={`text-[9px] px-1.5 py-0.2 rounded font-mono font-bold uppercase ${
                                task.ci === 'pass'
                                  ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                                  : 'bg-rose-950 text-rose-400 border border-rose-800'
                              }`}
                            >
                              CI: {task.ci}
                            </span>
                          )}
                        </div>

                        <h4 className="text-xs font-semibold text-white line-clamp-2">
                          {task.title}
                        </h4>

                        {task.summary && (
                          <p className="text-[11px] text-slate-400 line-clamp-2 font-mono bg-slate-900/60 p-1.5 rounded">
                            {task.summary}
                          </p>
                        )}

                        <div className="flex items-center justify-between pt-1 border-t border-slate-900 text-[10px] text-slate-500 font-mono">
                          <div className="flex items-center space-x-1 text-slate-400">
                            <User className="w-3 h-3 text-cyan-400" />
                            <span>{task.assignee || 'Unassigned'}</span>
                          </div>
                          {task.deps && task.deps.length > 0 && (
                            <span className="text-slate-500">
                              deps: {task.deps.length}
                            </span>
                          )}
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        /* DAG Pipeline Graph View */
        <div className="bg-slate-900/50 p-6 rounded-2xl border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <GitBranch className="w-4 h-4 text-cyan-400" />
              Dependency DAG Flow (Automated Cross-Department Pipeline)
            </h3>
            <span className="text-xs text-slate-400 font-mono">{tasks.length} Nodes</span>
          </div>

          <div className="space-y-4 overflow-x-auto py-2">
            {tasks.map((task) => (
              <div
                key={task.id}
                className="flex items-center space-x-3 p-3 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 transition-all"
              >
                <div className="w-16 font-mono text-xs font-bold text-cyan-400 shrink-0">
                  {task.id.toUpperCase()}
                </div>

                <div className="w-24 shrink-0">
                  <span
                    className={`text-[10px] px-2 py-0.5 rounded font-mono font-bold uppercase state-${task.status}`}
                  >
                    {task.status}
                  </span>
                </div>

                <div className="flex-1 min-w-[200px]">
                  <div className="text-xs font-bold text-white">{task.title}</div>
                  <div className="text-[11px] text-slate-400 font-mono">
                    Assignee: <span className="text-cyan-300">{task.assignee}</span>
                  </div>
                </div>

                <div className="text-xs font-mono text-slate-400 shrink-0 flex items-center space-x-1">
                  <span>Dependencies:</span>
                  {task.deps && task.deps.length > 0 ? (
                    <span className="text-amber-400 font-bold">{task.deps.join(', ')}</span>
                  ) : (
                    <span className="text-emerald-400">Roots (0 deps)</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Create Task Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-white">Create New Engineering Task</h3>
              <button
                onClick={() => setShowCreateModal(false)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="text-xs text-slate-300 font-medium block mb-1">Title</label>
                <input
                  type="text"
                  required
                  placeholder="Task title..."
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-cyan-500"
                />
              </div>

              <div>
                <label className="text-xs text-slate-300 font-medium block mb-1">Description</label>
                <textarea
                  rows={3}
                  placeholder="Requirements, specs, or acceptance criteria..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-cyan-500"
                />
              </div>

              <div>
                <label className="text-xs text-slate-300 font-medium block mb-1">Assignee</label>
                <select
                  value={assignee}
                  onChange={(e) => setAssignee(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-cyan-300 focus:outline-none focus:border-cyan-500"
                >
                  {agents.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.name} ({a.department})
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 text-xs font-medium cursor-pointer hover:bg-slate-700"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-medium shadow-md cursor-pointer"
                >
                  Create Task
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
