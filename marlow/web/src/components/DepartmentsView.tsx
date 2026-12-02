import React from 'react';
import { Building2, CheckCircle2, Layers, Users } from 'lucide-react';
import { Agent, Department } from '../types';

interface DepartmentsViewProps {
  departments: Department[];
  agents: Agent[];
}

export const DepartmentsView: React.FC<DepartmentsViewProps> = ({ departments, agents }) => {
  return (
    <div className="space-y-6">
      <div className="bg-slate-900/75 border border-slate-800 rounded-2xl p-5 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Building2 className="w-5 h-5 text-cyan-400" />
            <span>8 Engineering Departments</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Hierarchical organization managers, workflow stages, virtual rooms, and member assignments.
          </p>
        </div>
        <span className="px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-xs font-mono text-indigo-300">
          {departments.length} Departments &bull; {agents.length || 18} Agents
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {departments.map((dept) => {
          const deptAgents = agents.filter((a) => dept.members.includes(a.id));
          return (
            <div
              key={dept.type}
              className="bg-slate-900/75 border border-slate-800 rounded-2xl p-5 space-y-4 shadow-lg"
            >
              <div className="flex items-start justify-between">
                <div>
                  <h2 className="text-base font-bold text-white">{dept.type}</h2>
                  <p className="text-xs text-cyan-400 font-mono mt-0.5">
                    Lead Manager: @{dept.manager} &bull; Rooms {dept.rooms.join(', ')}
                  </p>
                </div>
                <span className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-[11px] font-mono text-slate-300">
                  {dept.members.length} members
                </span>
              </div>

              <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1.5">
                <div className="text-xs font-semibold text-white flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5 text-indigo-400" />
                  <span>{dept.workflow.name}</span>
                </div>
                <p className="text-[11px] text-slate-400">{dept.workflow.description}</p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {dept.workflow.steps.map((step, i) => (
                    <span
                      key={i}
                      className="px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-[10px] font-mono text-slate-300 flex items-center gap-1"
                    >
                      <CheckCircle2 className="w-2.5 h-2.5 text-emerald-400" />
                      {step}
                    </span>
                  ))}
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="text-[11px] font-mono uppercase text-slate-500 flex items-center gap-1">
                  <Users className="w-3 h-3" /> Assigned Specialists
                </div>
                <div className="flex flex-wrap gap-2">
                  {deptAgents.map((a) => (
                    <div
                      key={a.id}
                      className="px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-800 text-xs flex items-center space-x-2"
                    >
                      <span className="font-semibold text-white">{a.name}</span>
                      <span className={`px-1.5 py-0.5 rounded text-[9px] font-mono uppercase state-${a.paused ? 'paused' : a.state}`}>
                        {a.paused ? 'paused' : a.state}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
