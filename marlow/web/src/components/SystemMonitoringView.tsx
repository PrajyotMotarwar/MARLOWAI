import React from 'react';
import {
  Activity,
  AlertOctagon,
  CheckCircle2,
  Coins,
  Cpu,
  Database,
  RefreshCw,
  Server,
  Zap,
} from 'lucide-react';
import { MetricsSummary } from '../types';

interface SystemMonitoringViewProps {
  metrics?: MetricsSummary;
  onResetMetrics: () => Promise<void>;
}

export const SystemMonitoringView: React.FC<SystemMonitoringViewProps> = ({
  metrics,
  onResetMetrics,
}) => {
  const modelEntries = metrics ? Object.entries(metrics.models) : [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 bg-slate-900/60 p-5 rounded-2xl border border-slate-800">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Cpu className="w-5 h-5 text-cyan-400" />
            AI Model Telemetry & Infrastructure Health
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Real-time multi-provider model monitoring, token tracking, fallback resilience, and budget control.
          </p>
        </div>

        <button
          onClick={onResetMetrics}
          className="flex items-center space-x-1.5 px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-mono border border-slate-700 transition-all cursor-pointer"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Reset Session Counters</span>
        </button>
      </div>

      {/* Top Totals Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-medium">Total Invocations</span>
            <Activity className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {metrics ? metrics.total_calls : 0}
          </div>
          <div className="text-xs text-slate-500 mt-1">Across all 8 models</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-medium">Total Token Volume</span>
            <Zap className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {metrics ? metrics.total_tokens.toLocaleString() : '0'}
          </div>
          <div className="text-xs text-slate-500 mt-1">Prompt + Completion tokens</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-medium">Cumulative Estimated Spend</span>
            <Coins className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-emerald-400">
            ${metrics ? metrics.total_cost_usd.toFixed(4) : '0.0000'}
          </div>
          <div className="text-xs text-slate-500 mt-1">USD (Calculated by token pricing)</div>
        </div>
      </div>

      {/* AI Model Health Table */}
      <div className="bg-slate-900/60 p-5 rounded-2xl border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Server className="w-4 h-4 text-blue-400" />
            Registered AI Models & Providers
          </h3>
          <span className="text-xs font-mono text-slate-400">8 Models Managed</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] border-b border-slate-800">
              <tr>
                <th className="py-3 px-4">Model ID</th>
                <th className="py-3 px-4">Display Name</th>
                <th className="py-3 px-4">Provider</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Calls</th>
                <th className="py-3 px-4">Tokens</th>
                <th className="py-3 px-4">Cost (USD)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {modelEntries.map(([mid, stats]) => (
                <tr key={mid} className="hover:bg-slate-800/30 transition-colors">
                  <td className="py-3 px-4 font-bold text-cyan-400">{mid}</td>
                  <td className="py-3 px-4 text-white font-sans font-medium">{stats.display_name}</td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 uppercase text-[10px]">
                      {stats.provider}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    {stats.is_available ? (
                      <span className="flex items-center gap-1.5 text-emerald-400 text-[11px]">
                        <CheckCircle2 className="w-3.5 h-3.5" /> AVAILABLE
                      </span>
                    ) : (
                      <span className="flex items-center gap-1.5 text-rose-400 text-[11px]">
                        <AlertOctagon className="w-3.5 h-3.5" /> FALLBACK
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-4 text-slate-300">{stats.calls}</td>
                  <td className="py-3 px-4 text-slate-300">{stats.tokens.toLocaleString()}</td>
                  <td className="py-3 px-4 text-emerald-400 font-bold">${stats.cost_usd.toFixed(4)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
