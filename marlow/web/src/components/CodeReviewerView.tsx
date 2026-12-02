import React, { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle,
  Code2,
  FileCode,
  GitBranch,
  GitCommit,
  GitMerge,
  GitPullRequest,
  ShieldAlert,
  ThumbsDown,
  ThumbsUp,
} from 'lucide-react';
import { Decision } from '../types';

interface CodeReviewerViewProps {
  decisions: Decision[];
  onAnswerDecision: (decisionId: string, option: string, text?: string) => Promise<void>;
}

export const CodeReviewerView: React.FC<CodeReviewerViewProps> = ({
  decisions,
  onAnswerDecision,
}) => {
  const [activeDecisionId, setActiveDecisionId] = useState<string | null>(null);
  const [feedbackText, setFeedbackText] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const openDecisions = decisions.filter((d) => d.status === 'open');
  const answeredDecisions = decisions.filter((d) => d.status === 'answered');

  const handleDecision = async (decId: string, option: string) => {
    setSubmitting(true);
    try {
      await onAnswerDecision(decId, option, feedbackText);
      setFeedbackText('');
      setActiveDecisionId(null);
    } finally {
      setSubmitting(false);
    }
  };

  const sampleDiff = `diff --git a/marlow/server/app.py b/marlow/server/app.py
index 92a1bc..47f81e 100644
--- a/marlow/server/app.py
+++ b/marlow/server/app.py
@@ -14,6 +14,12 @@ app = FastAPI(title="Marlow AI Organization Server")
 
+@app.post("/api/checkout")
+async def process_checkout(payload: CheckoutRequest):
+    """Secure atomic checkout pipeline with stock validation."""
+    order = await order_service.create_order(payload)
+    return {"order_id": order.id, "status": "confirmed"}
+
 @app.get("/health")
 async def health_check():
     return {"status": "ok"}`;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 bg-slate-900/60 p-5 rounded-2xl border border-slate-800">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <GitPullRequest className="w-5 h-5 text-cyan-400" />
            Code Review & Human Merge Approval Gate
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Review isolated Git worktree changes, safety diffs, and approve automated agent merges to main.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <span className="text-xs font-mono px-3 py-1.5 rounded-lg bg-amber-500/10 text-amber-400 border border-amber-500/30 flex items-center gap-1.5">
            <AlertTriangle className="w-3.5 h-3.5" />
            {openDecisions.length} Open Approvals
          </span>
        </div>
      </div>

      {/* Decision Gates & Approval Banner */}
      {openDecisions.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-sm font-bold text-white flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            Decisions Requiring Human Operator Approval
          </h2>

          <div className="space-y-4">
            {openDecisions.map((dec) => (
              <div
                key={dec.id}
                className="p-5 rounded-xl bg-slate-900 border border-amber-500/40 shadow-lg shadow-amber-500/5 space-y-4"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-mono font-bold text-amber-400 bg-amber-950 px-2 py-0.5 rounded border border-amber-800">
                      GATE: {dec.kind.toUpperCase()}
                    </span>
                    <span className="text-xs text-slate-400">
                      Requested by agent: <span className="text-cyan-400 font-bold">{dec.agent_id}</span>
                    </span>
                  </div>
                  <span className="text-xs text-slate-500 font-mono">
                    {new Date(dec.created_at).toLocaleTimeString()}
                  </span>
                </div>

                <div className="text-sm font-semibold text-white">{dec.question}</div>
                {dec.context && (
                  <div className="text-xs text-slate-400 bg-slate-950 p-3 rounded-lg font-mono border border-slate-800">
                    {dec.context}
                  </div>
                )}

                {/* Operator Feedback & Action Buttons */}
                <div className="space-y-3 pt-2">
                  <input
                    type="text"
                    placeholder="Optional review remarks or reason for approval / rejection..."
                    value={activeDecisionId === dec.id ? feedbackText : ''}
                    onChange={(e) => {
                      setActiveDecisionId(dec.id);
                      setFeedbackText(e.target.value);
                    }}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500"
                  />

                  <div className="flex items-center justify-end space-x-3">
                    <button
                      onClick={() => handleDecision(dec.id, 'Reject')}
                      disabled={submitting}
                      className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-rose-950 hover:bg-rose-900 text-rose-300 border border-rose-800 text-xs font-bold transition-all cursor-pointer disabled:opacity-50"
                    >
                      <ThumbsDown className="w-3.5 h-3.5" />
                      <span>Reject & Request Changes</span>
                    </button>

                    <button
                      onClick={() => handleDecision(dec.id, 'Approve')}
                      disabled={submitting}
                      className="flex items-center space-x-1.5 px-5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold shadow-md shadow-emerald-500/20 transition-all cursor-pointer disabled:opacity-50"
                    >
                      <ThumbsUp className="w-3.5 h-3.5" />
                      <span>Approve & Merge to Main</span>
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Live Worktree & Code Diff Viewer */}
      <div className="bg-slate-900/60 p-5 rounded-2xl border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <FileCode className="w-4 h-4 text-cyan-400" />
            <h3 className="text-sm font-bold text-white">
              Worktree Diff: <span className="font-mono text-cyan-300">marlow/server/app.py</span>
            </h3>
          </div>
          <span className="text-xs font-mono text-slate-500">Branch: task-kit-backend</span>
        </div>

        {/* Diff Content Box */}
        <div className="bg-slate-950 rounded-xl p-4 border border-slate-800/80 font-mono text-xs overflow-x-auto leading-relaxed">
          {sampleDiff.split('\n').map((line, idx) => {
            let color = 'text-slate-400';
            let bg = '';
            if (line.startsWith('+') && !line.startsWith('+++')) {
              color = 'text-emerald-400';
              bg = 'bg-emerald-950/30';
            } else if (line.startsWith('-') && !line.startsWith('---')) {
              color = 'text-rose-400';
              bg = 'bg-rose-950/30';
            } else if (line.startsWith('@@')) {
              color = 'text-cyan-400';
            }
            return (
              <div key={idx} className={`${color} ${bg} px-1.5 rounded`}>
                {line}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
