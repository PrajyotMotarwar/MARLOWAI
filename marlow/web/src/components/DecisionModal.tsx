import React, { useState } from 'react';
import { AlertTriangle, CheckCircle, ShieldAlert, ThumbsDown, ThumbsUp, X } from 'lucide-react';
import { Decision } from '../types';

interface DecisionModalProps {
  decisions: Decision[];
  onClose: () => void;
  onAnswer: (decisionId: string, option: string, text?: string) => Promise<void>;
}

export const DecisionModal: React.FC<DecisionModalProps> = ({
  decisions,
  onClose,
  onAnswer,
}) => {
  const [remark, setRemark] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const openDecisions = decisions.filter((d) => d.status === 'open');

  const handleAction = async (decId: string, option: string) => {
    setSubmitting(true);
    try {
      await onAnswer(decId, option, remark);
      setRemark('');
      if (openDecisions.length <= 1) {
        onClose();
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="w-full max-w-lg bg-slate-900 border border-amber-500/40 rounded-2xl p-6 shadow-2xl space-y-5">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center space-x-2">
            <ShieldAlert className="w-5 h-5 text-amber-400" />
            <h3 className="text-base font-bold text-white">Pending Human Decisions ({openDecisions.length})</h3>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white cursor-pointer">
            <X className="w-5 h-5" />
          </button>
        </div>

        {openDecisions.length === 0 ? (
          <div className="py-8 text-center text-xs text-slate-400">
            No pending human decisions. All operations are running autonomously.
          </div>
        ) : (
          <div className="space-y-4 max-h-[440px] overflow-y-auto pr-1">
            {openDecisions.map((dec) => (
              <div key={dec.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3">
                <div className="flex items-center justify-between text-xs font-mono">
                  <span className="text-amber-400 font-bold bg-amber-950 px-2 py-0.5 rounded border border-amber-800">
                    {dec.kind.toUpperCase()}
                  </span>
                  <span className="text-slate-400">
                    Agent: <span className="text-cyan-400 font-bold">{dec.agent_id}</span>
                  </span>
                </div>

                <div className="text-sm font-semibold text-white">{dec.question}</div>
                {dec.context && (
                  <div className="text-xs text-slate-400 bg-slate-900 p-2.5 rounded font-mono">
                    {dec.context}
                  </div>
                )}

                <input
                  type="text"
                  placeholder="Review feedback or conditions..."
                  value={remark}
                  onChange={(e) => setRemark(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                />

                <div className="flex items-center justify-end space-x-2 pt-1">
                  <button
                    onClick={() => handleAction(dec.id, 'Reject')}
                    disabled={submitting}
                    className="flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-rose-950 hover:bg-rose-900 text-rose-300 text-xs font-bold border border-rose-800 cursor-pointer disabled:opacity-50"
                  >
                    <ThumbsDown className="w-3.5 h-3.5" />
                    <span>Reject</span>
                  </button>
                  <button
                    onClick={() => handleAction(dec.id, 'Approve')}
                    disabled={submitting}
                    className="flex items-center space-x-1 px-4 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold shadow-md cursor-pointer disabled:opacity-50"
                  >
                    <ThumbsUp className="w-3.5 h-3.5" />
                    <span>Approve</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
