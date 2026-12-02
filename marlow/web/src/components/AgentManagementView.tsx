import React, { useState } from 'react';
import {
  AlertCircle,
  Bot,
  CheckCircle,
  Cpu,
  Globe,
  MapPin,
  Pause,
  Play,
  RotateCcw,
  Sparkles,
  Zap,
  Activity,
  ShieldAlert,
  Layers,
  ChevronDown,
} from 'lucide-react';
import { Agent, DepartmentType } from '../types';
import { api } from '../services/api';

interface AgentManagementViewProps {
  agents: Agent[];
  onReassignModel: (agentId: string, model: string) => Promise<void>;
  onPauseAgent: (agentId: string) => Promise<void>;
  onResumeAgent: (agentId: string) => Promise<void>;
}

// Friendly display metadata for all 18 registered LLM models across the 3 tiers
const MODEL_DISPLAY_NAMES: Record<string, { name: string; provider: string; tier: string }> = {
  // Primary Tier: Chinese AI Providers
  'moonshotai/Kimi-K3.1-Pro': { name: 'Kimi K3.1 Pro', provider: 'Moonshot AI', tier: 'Primary' },
  'moonshotai/Kimi-K2.7-Code': { name: 'Kimi K2.7 Code', provider: 'Moonshot AI', tier: 'Primary' },
  'deepseek-ai/DeepSeek-V3.2': { name: 'DeepSeek V3.2', provider: 'DeepSeek', tier: 'Primary' },
  'deepseek-ai/DeepSeek-Coder-V2-Instruct': { name: 'DeepSeek Coder V2 Instruct', provider: 'DeepSeek', tier: 'Primary' },
  'MiniMaxAI/MiniMax-M2.7': { name: 'MiniMax M2.7', provider: 'MiniMax AI', tier: 'Primary' },
  'Qwen/Qwen3.5-397B-A17B': { name: 'Qwen 3.5 397B A17B', provider: 'Alibaba Cloud Qwen', tier: 'Primary' },
  'Qwen/Qwen3-Coder-Next': { name: 'Qwen 3 Coder Next', provider: 'Alibaba Cloud Qwen', tier: 'Primary' },
  'zai-org/GLM-5.3': { name: 'GLM 5.3', provider: 'Zhipu AI', tier: 'Primary' },
  'zai-org/GLM-5.3-Flash': { name: 'GLM 5.3 Flash', provider: 'Zhipu AI', tier: 'Primary' },
  'ByteDance-Seed/Seed-Coder-8B-Instruct': { name: 'Seed Coder 8B Instruct', provider: 'ByteDance', tier: 'Primary' },

  // Backup Tier 1: Global AI Providers
  'google/gemma-3-27b-it': { name: 'Gemma 3 27B Instruct', provider: 'Google', tier: '1st Backup' },
  'google/gemma-3-12b-it': { name: 'Gemma 3 12B Instruct', provider: 'Google', tier: '1st Backup' },
  'meta-llama/Llama-4-Scout-17B-16E-Instruct': { name: 'Llama 4 Scout 17B Instruct', provider: 'Meta', tier: '1st Backup' },
  'mistralai/Devstral-Small-2-24B-Instruct-2512': { name: 'Devstral Small 2 24B', provider: 'Mistral AI', tier: '1st Backup' },
  'ibm-granite/granite-4.2-30b': { name: 'Granite 4.2 30B', provider: 'IBM', tier: '1st Backup' },
  'ibm-granite/granite-4.2-8b': { name: 'Granite 4.2 8B', provider: 'IBM', tier: '1st Backup' },

  // Backup Tier 2: Indian Sovereign AI Provider
  'sarvamai/sarvam-30b': { name: 'Sarvam 30B', provider: 'Sarvam AI India', tier: '2nd Backup' },
  'sarvamai/sarvam-105b': { name: 'Sarvam 105B', provider: 'Sarvam AI India', tier: '2nd Backup' },
};

// Rich character cast metadata matching the AgentCraft Cast specification (Image 1)
export interface AgentProfileMeta {
  castTitle: string;
  color: string;
  accent: string;
  ramp: string[];
  description: string;
}

export const AGENT_PROFILES: Record<string, AgentProfileMeta> = {
  marlow: {
    castTitle: 'Foreman & architect',
    color: '#3D4580',
    accent: '#E9E5DE',
    ramp: ['#6B74B3', '#4E5796', '#3D4580', '#2E3466', '#21264D'],
    description: "The calm, seasoned lead. Silver hair combed back from a side part, a trimmed light-silver beard and round walnut architect's spectacles, a yellow pencil tucked into his hair above the right ear. Long indigo chore coat with walnut buttons and a brass lead badge.",
  },
  juniper: {
    castTitle: 'Researcher',
    color: '#8E66BF',
    accent: '#F4EFE6',
    ramp: ['#BBA0DA', '#A383CC', '#8E66BF', '#7250A0', '#573C7E'],
    description: 'The library regular: reads the whole codebase before touching it. Big espresso-black coils falling past the nape, held back by a violet headband, small brass earrings, an open violet cardigan over a cream turtleneck.',
  },
  kit: {
    castTitle: 'Builder & tester',
    color: '#3C74B3',
    accent: '#F4EFE6',
    ramp: ['#7FA6D4', '#5A8DC6', '#3C74B3', '#2E5C93', '#224571'],
    description: 'Lives at the test bench. Graphite rib-knit beanie with a cobalt stripe and cream pompom, cream over-ear headphones with brass sliders, ginger hair and freckles, a cobalt hoodie with cream drawstrings.',
  },
  wren: {
    castTitle: 'Interface designer',
    color: '#E0A2BF',
    accent: '#1F1E1D',
    ramp: ['#F6D6E3', '#EDBDD2', '#E0A2BF', '#C47F9F', '#A0617F'],
    description: 'The polish pass. Ink-black blunt bob with heavy bangs and a rose beret, rosy cheeks, rose dungarees with brass buckles over a cream-and-ink breton tee, cuffed ankles, ink boots. Notices every misaligned pixel.',
  },
  rowan: {
    castTitle: 'Refactorer & reviewer',
    color: '#802F6E',
    accent: '#634733',
    ramp: ['#AE5E97', '#974683', '#802F6E', '#642556', '#491A3F'],
    description: 'The careful craftsman who untangles old code. Umber hair combed back into a round low bun in a mulberry scrunchie, full umber beard, a mulberry henley with sleeves rolled to the elbow, tan leather workshop apron.',
  },
  tove: {
    castTitle: 'Archivist & QA',
    color: '#98B2E2',
    accent: '#F4EFE6',
    ramp: ['#D6E1F6', '#B9CBEE', '#98B2E2', '#7891C6', '#5B72A3'],
    description: 'Keeps the shared memory tidy and checks the work. Golden flax centre-parted hair in twin braids over the shoulders tied with ice-blue bands, deep-blue eyes and rosy cheeks, an ice-blue Nordic sweater.',
  },
  alder: {
    castTitle: 'Principal System Architect',
    color: '#2E553C',
    accent: '#D7E1D2',
    ramp: ['#5D8B6E', '#427052', '#2E553C', '#203E2B', '#14291C'],
    description: 'The visionary structural planner. Chestnut brown hair, forest green architect jacket with bronze ruler pin, sage undershirt, and deep forest trousers. Maps domain schemas and system boundaries.',
  },
  ash: {
    castTitle: 'Performance & Latency Master',
    color: '#737D87',
    accent: '#F5F5FA',
    ramp: ['#A8B0B8', '#8D97A1', '#737D87', '#57606A', '#3D444C'],
    description: 'The high-throughput benchmark master. Ash-platinum hair, steel-grey lab coat with latency stopwatch badge, silver accents. Optimizes compute execution time and memory allocations.',
  },
  birch: {
    castTitle: 'Database & Storage Engineer',
    color: '#B47332',
    accent: '#F5EBD7',
    ramp: ['#DB9C5E', '#C78644', '#B47332', '#8E5823', '#683E15'],
    description: 'The database reliability guardian. Dark earth hair, amber canvas utility shirt with database storage badge. Specializes in relational schema migrations, indexing, and vector memory embeddings.',
  },
  bramble: {
    castTitle: 'AI/ML Systems Engineer',
    color: '#5F3787',
    accent: '#38BDF8',
    ramp: ['#8F62BC', '#764A9F', '#5F3787', '#482667', '#321749'],
    description: 'The model orchestrator. Indigo-black hair, dark amethyst tech coat with cyan optic trim and neural node badge. Fine-tunes embeddings and oversees agent reasoning loops.',
  },
  clover: {
    castTitle: 'Debugging & Repair Specialist',
    color: '#32824B',
    accent: '#E1F0E6',
    ramp: ['#5EB078', '#45965E', '#32824B', '#226237', '#154424'],
    description: 'The runtime triage expert. Jet black bob, emerald tech apron with bug repair badge. Traverses stack traces, isolates regression anomalies, and applies swift hotfixes.',
  },
  fern: {
    castTitle: 'UI/UX & Accessibility Designer',
    color: '#5F916E',
    accent: '#EBF5EB',
    ramp: ['#8DC09D', '#73A783', '#5F916E', '#466E52', '#2F4D38'],
    description: 'The sensory design lead. Caramel wavy hair, sage-green designer tunic with emerald stylus badge. Crafts responsive layouts, high-contrast themes, and intuitive interaction flows.',
  },
  finch: {
    castTitle: 'QA Automation & Test Engineer',
    color: '#C33C3C',
    accent: '#F5F5F5',
    ramp: ['#E56E6E', '#D45252', '#C33C3C', '#9C2C2C', '#741D1D'],
    description: 'The relentless test runner. Short graphite hair, crimson QA vest with test pass badge. Executes end-to-end integration suites, mock boundaries, and stress harnesses.',
  },
  maple: {
    castTitle: 'Data Pipeline & Analytics Lead',
    color: '#B95F37',
    accent: '#F5E6D7',
    ramp: ['#DE8760', '#CC7148', '#B95F37', '#904624', '#683015'],
    description: 'The data streaming artisan. Auburn hair, copper utility jacket with data pipeline badge. Normalizes telemetry events and manages time-series analytical stores.',
  },
  moss: {
    castTitle: 'DevOps & Site Reliability Commander',
    color: '#5A6946',
    accent: '#8C7850',
    ramp: ['#859570', '#6D7E58', '#5A6946', '#434E33', '#2C3421'],
    description: 'The deployment commander. Military crewcut, olive utility jumpsuit with brass cloud gear badge. Manages Docker containers, CI/CD pipelines, and cluster health.',
  },
  piper: {
    castTitle: 'Documentation & Technical Scribe',
    color: '#D7C3A0',
    accent: '#4B413C',
    ramp: ['#EADCC3', '#E0CEB0', '#D7C3A0', '#AB9977', '#7F7050'],
    description: 'The clarity scribe. Soft chestnut hair in a neat bun, parchment cardigan with quill badge. Translates architectural designs into structured guides, API specs, and runbooks.',
  },
  reed: {
    castTitle: 'API Integration & Protocols',
    color: '#287882',
    accent: '#E6F5F5',
    ramp: ['#52A3AD', '#3A8B95', '#287882', '#1C5A62', '#113D43'],
    description: 'The protocol navigator. Parted brown hair, deep teal knit with API webhook badge. Designs resilient REST/gRPC endpoints, webhook callbacks, and payload transformers.',
  },
  sable: {
    castTitle: 'Cybersecurity & Governance Auditor',
    color: '#1E2026',
    accent: '#EF4444',
    ramp: ['#484D58', '#333740', '#1E2026', '#121418', '#08090B'],
    description: 'The security guardian. Jet black slicked hair, matte-black tactical coat with glowing red cyber shield badge. Conducts vulnerability scanning, audit logs, and token auth security.',
  },
};

export const AgentManagementView: React.FC<AgentManagementViewProps> = ({
  agents,
  onReassignModel,
  onPauseAgent,
  onResumeAgent,
}) => {
  const [selectedDept, setSelectedDept] = useState<string>('all');
  const [updatingAgent, setUpdatingAgent] = useState<string | null>(null);
  const [recoveringAll, setRecoveringAll] = useState(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const departments: DepartmentType[] = [
    'Executive Management',
    'Research and Architecture',
    'Software Development',
    'Quality Assurance',
    'Security',
    'Infrastructure and Operations',
    'AI and Machine Learning',
    'Documentation',
  ];

  const filteredAgents =
    selectedDept === 'all'
      ? agents
      : agents.filter((a) => a.department === selectedDept);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 4000);
  };

  const handleModelChange = async (agentId: string, newModel: string) => {
    setUpdatingAgent(agentId);
    try {
      await onReassignModel(agentId, newModel);
      const meta = MODEL_DISPLAY_NAMES[newModel];
      const modelLabel = meta ? `${meta.name} (${meta.provider})` : (newModel.split('/')[1] || newModel);
      showToast(`Updated model for ${agentId} to ${modelLabel}`);
    } finally {
      setUpdatingAgent(null);
    }
  };

  const handleRecoverAgent = async (agentId: string) => {
    setUpdatingAgent(agentId);
    try {
      await api.recoverAgentRoute(agentId);
      showToast(`Restored ${agentId} to Primary Chinese AI model!`);
    } catch (err: any) {
      showToast(`Failed to recover ${agentId}: ${err.message}`);
    } finally {
      setUpdatingAgent(null);
    }
  };

  const handleRecoverAll = async () => {
    setRecoveringAll(true);
    try {
      await api.recoverAllRoutes();
      showToast('All 18 agents successfully restored to Primary models!');
    } catch (err: any) {
      showToast(`Failed to recover all agents: ${err.message}`);
    } finally {
      setRecoveringAll(false);
    }
  };

  const handleTogglePause = async (agent: Agent) => {
    setUpdatingAgent(agent.id);
    try {
      if (agent.paused) {
        await onResumeAgent(agent.id);
      } else {
        await onPauseAgent(agent.id);
      }
    } finally {
      setUpdatingAgent(null);
    }
  };

  // Helper to render the visual status badge
  const renderStatusBadge = (agent: Agent) => {
    const status = agent.model_status || (agent.fallback_level === 0 ? 'primary_active' : 'idle');
    const level = agent.fallback_level ?? 0;

    if (status === 'primary_active' || level === 0) {
      return (
        <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-emerald-950/80 text-emerald-400 border border-emerald-700/80 shadow-sm shadow-emerald-950">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
          PRIMARY ACTIVE
        </span>
      );
    }
    if (status === 'backup_1_active' || level === 1) {
      return (
        <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-blue-950/80 text-blue-400 border border-blue-700/80 shadow-sm shadow-blue-950">
          <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse" />
          BACKUP 1 ACTIVE
        </span>
      );
    }
    if (status === 'backup_2_active' || level === 2) {
      return (
        <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-amber-950/80 text-amber-400 border border-amber-700/80 shadow-sm shadow-amber-950">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" />
          BACKUP 2 ACTIVE
        </span>
      );
    }
    if (status === 'all_unavailable' || level === -1) {
      return (
        <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-rose-950/80 text-rose-400 border border-rose-700/80 shadow-sm shadow-rose-950">
          <ShieldAlert className="w-3 h-3 text-rose-400" />
          ALL UNAVAILABLE
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-slate-900 text-slate-400 border border-slate-700">
        <span className="w-1.5 h-1.5 rounded-full bg-slate-400" />
        IDLE
      </span>
    );
  };

  const renderProviderOriginBadge = (provider?: string) => {
    const origin = provider || 'Hugging Face';
    let colorClass = 'text-slate-400 bg-slate-900 border-slate-700';

    if (origin.includes('Chinese')) {
      colorClass = 'text-cyan-300 bg-cyan-950/60 border-cyan-800/80';
    } else if (origin.includes('Global')) {
      colorClass = 'text-indigo-300 bg-indigo-950/60 border-indigo-800/80';
    } else if (origin.includes('Indian') || origin.includes('Sarvam')) {
      colorClass = 'text-amber-300 bg-amber-950/60 border-amber-800/80';
    }

    return (
      <span className={`inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded font-mono border ${colorClass}`}>
        <Globe className="w-2.5 h-2.5" />
        {origin}
      </span>
    );
  };

  // Build the list of ONLY the models assigned to THIS agent (Primary, 1st Backup, 2nd Backup)
  const getAgentDropdownOptions = (agent: Agent) => {
    const options: { id: string; label: string; tier: string }[] = [];

    // 1. Primary Model
    if (agent.primary_model) {
      const meta = MODEL_DISPLAY_NAMES[agent.primary_model];
      const name = meta ? `${meta.name} (${meta.provider})` : (agent.primary_model.split('/')[1] || agent.primary_model);
      options.push({
        id: agent.primary_model,
        label: `⭐ Primary: ${name}`,
        tier: 'Primary',
      });
    }

    // 2. 1st Backup Model
    if (agent.backup_1_model) {
      const meta = MODEL_DISPLAY_NAMES[agent.backup_1_model];
      const name = meta ? `${meta.name} (${meta.provider})` : (agent.backup_1_model.split('/')[1] || agent.backup_1_model);
      options.push({
        id: agent.backup_1_model,
        label: `🛡️ 1st Backup: ${name}`,
        tier: '1st Backup',
      });
    }

    // 3. 2nd Backup Model
    if (agent.backup_2_model) {
      const meta = MODEL_DISPLAY_NAMES[agent.backup_2_model];
      const name = meta ? `${meta.name} (${meta.provider})` : (agent.backup_2_model.split('/')[1] || agent.backup_2_model);
      options.push({
        id: agent.backup_2_model,
        label: `🇮🇳 2nd Backup: ${name}`,
        tier: '2nd Backup',
      });
    }

    // Safeguard: If the agent currently has a manual custom model that is not among the three, preserve it
    const activeModelName = agent.active_model || agent.assigned_model || agent.model;
    if (activeModelName && !options.some((o) => o.id === activeModelName)) {
      const meta = MODEL_DISPLAY_NAMES[activeModelName];
      const name = meta ? `${meta.name} (${meta.provider})` : activeModelName;
      options.push({
        id: activeModelName,
        label: `⚡ Current Active: ${name}`,
        tier: 'Active',
      });
    }

    return options;
  };

  return (
    <div className="space-y-6">
      {/* Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-6 right-6 z-50 bg-slate-900 border border-cyan-500/50 text-cyan-200 px-4 py-3 rounded-xl shadow-2xl flex items-center gap-2 animate-bounce">
          <Sparkles className="w-4 h-4 text-cyan-400" />
          <span className="text-xs font-mono">{toastMessage}</span>
        </div>
      )}

      {/* Top Header & Multi-Provider Control Bar */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 bg-slate-900/60 p-5 rounded-2xl border border-slate-800">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Bot className="w-5 h-5 text-cyan-400" />
            MARLOW AI — Multi-Provider LLM Routing & Agent Control
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Three-tier automatic fallback routing: <strong className="text-emerald-400 font-mono">Primary (Chinese AI)</strong> → <strong className="text-blue-400 font-mono">Backup 1 (Global AI)</strong> → <strong className="text-amber-400 font-mono">Backup 2 (Sarvam AI India)</strong>
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleRecoverAll}
            disabled={recoveringAll}
            className="flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-mono font-bold bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white shadow-lg shadow-emerald-950/50 transition-all cursor-pointer disabled:opacity-50"
            title="Reset circuit breakers and restore all 18 agents to Primary models"
          >
            <RotateCcw className={`w-3.5 h-3.5 ${recoveringAll ? 'animate-spin' : ''}`} />
            {recoveringAll ? 'Recovering All...' : 'Recover All to Primary'}
          </button>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-1.5 overflow-x-auto max-w-full pb-1">
        <button
          onClick={() => setSelectedDept('all')}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium cursor-pointer transition-all ${
            selectedDept === 'all'
              ? 'bg-cyan-600 text-white shadow'
              : 'bg-slate-950 text-slate-400 hover:text-white border border-slate-800'
          }`}
        >
          All (18 Agents)
        </button>
        {departments.map((dept) => (
          <button
            key={dept}
            onClick={() => setSelectedDept(dept)}
            className={`px-2.5 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap cursor-pointer transition-all ${
              selectedDept === dept
                ? 'bg-cyan-600 text-white shadow'
                : 'bg-slate-950 text-slate-400 hover:text-white border border-slate-800'
            }`}
          >
            {dept.split(' ')[0]}
          </button>
        ))}
      </div>

      {/* 18 Agent Cards Grid with AgentCraft Cast Visuals */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {filteredAgents.map((agent) => {
          const activeModelName = agent.active_model || agent.assigned_model || agent.model;
          const isFallback = (agent.fallback_level ?? 0) > 0 || agent.model_status === 'all_unavailable';
          const profile = AGENT_PROFILES[agent.id.toLowerCase()];
          const dropdownOptions = getAgentDropdownOptions(agent);

          return (
            <div
              key={agent.id}
              className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-slate-700 transition-all flex flex-col justify-between space-y-4 shadow-lg shadow-black/40 relative overflow-hidden"
              style={{
                borderTopColor: profile?.color || '#3D4580',
                borderTopWidth: '3px',
              }}
            >
              {/* Header: Framed Avatar, Pixel Name, Department, Status Badge */}
              <div>
                <div className="flex items-start justify-between gap-2 mb-2">
                  <div className="flex items-center space-x-3">
                    {/* AgentCraft Framed Pixel Avatar (Image 1 Style) */}
                    <div
                      className="relative w-12 h-12 rounded-lg bg-slate-950 border overflow-hidden shrink-0 flex items-center justify-center shadow-md transition-transform hover:scale-105"
                      style={{
                        borderColor: profile?.color || '#3D4580',
                        boxShadow: `0 0 10px ${profile?.color || '#3D4580'}40`,
                      }}
                    >
                      <img
                        src={`/agentcraft/portraits/${agent.id}_framed.png`}
                        alt={agent.name}
                        className="w-full h-full object-contain [image-rendering:pixelated]"
                        onError={(e) => {
                          (e.currentTarget as HTMLElement).style.display = 'none';
                        }}
                      />
                      <div className="absolute font-bold text-cyan-400 font-mono text-sm pointer-events-none -z-10">
                        {agent.name.slice(0, 2).toUpperCase()}
                      </div>
                    </div>

                    <div>
                      <div className="flex items-center space-x-2">
                        <h3 className="font-mc text-base text-white tracking-wide uppercase font-bold">
                          {agent.name}
                        </h3>
                        <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 font-mono">
                          {agent.id}
                        </span>
                      </div>
                      <div className="text-[11px] text-cyan-300 font-mono font-medium">
                        {profile?.castTitle || agent.title}
                      </div>
                      <div className="text-[11px] text-slate-400">
                        {agent.department}
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-col items-end gap-1.5 shrink-0">
                    {renderStatusBadge(agent)}
                    {agent.paused && (
                      <span className="text-[9px] px-1.5 py-0.2 rounded bg-rose-950 text-rose-400 border border-rose-800 font-mono font-bold">
                        PAUSED
                      </span>
                    )}
                  </div>
                </div>

                {/* AgentCraft Cast Spotlight: 3D Character Standee & Color Ramp (Image 1 Cast Visual) */}
                <div className="mt-3 rounded-lg bg-slate-950/70 border border-slate-800/80 p-2.5 flex items-center gap-3 overflow-hidden">
                  {/* Left: Standing 3D Voxel Figure */}
                  <div className="relative shrink-0 flex items-center justify-center w-14 h-26 bg-slate-900/60 rounded border border-slate-800/60 p-1">
                    <img
                      src={`/agentcraft/characters/${agent.id}.png`}
                      alt={`${agent.name} Standing Voxel`}
                      className="max-h-full max-w-full object-contain [image-rendering:pixelated] drop-shadow-[0_4px_6px_rgba(0,0,0,0.8)] transition-transform hover:scale-110 cursor-pointer"
                      title={`${agent.name} — ${profile?.castTitle || agent.title}`}
                      onError={(e) => {
                        (e.currentTarget as HTMLElement).style.display = 'none';
                      }}
                    />
                  </div>

                  {/* Right: Cast Lore Description & 5-Color Ramp */}
                  <div className="flex-1 min-w-0 flex flex-col justify-between h-26 py-0.5">
                    <p className="text-[10px] text-slate-300 line-clamp-3 leading-relaxed italic">
                      "{profile?.description || agent.title}"
                    </p>

                    {/* 5-Color Swatch Ramp from Image 1 */}
                    <div>
                      <div className="text-[9px] font-mono text-slate-500 mb-1 flex items-center justify-between">
                        <span>Identity Palette:</span>
                        <span className="font-bold font-mono" style={{ color: profile?.color || '#3D4580' }}>
                          {profile?.color || '#3D4580'}
                        </span>
                      </div>
                      <div className="flex items-center gap-1">
                        {(profile?.ramp || ['#6B74B3', '#4E5796', '#3D4580', '#2E3466', '#21264D']).map((hex, i) => (
                          <div
                            key={i}
                            className="flex-1 h-1.5 rounded-xs border border-black/40 shadow-xs"
                            style={{ backgroundColor: hex }}
                            title={hex}
                          />
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Current Activity Box */}
                <div className="mt-2 text-xs text-cyan-300 bg-slate-950/80 p-2.5 rounded-lg border border-slate-800/80 font-mono line-clamp-2">
                  ⚡ {agent.activity || 'Ready for instructions'}
                </div>
              </div>

              {/* Multi-Provider LLM Routing Details */}
              <div className="space-y-3 pt-3 border-t border-slate-800/80">
                {/* Active Model & Origin */}
                <div className="bg-slate-950/90 p-3 rounded-lg border border-slate-800/90 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-mono text-slate-400 flex items-center gap-1">
                      <Cpu className="w-3.5 h-3.5 text-cyan-400" />
                      Active Route:
                    </span>
                    {renderProviderOriginBadge(agent.active_provider)}
                  </div>

                  <div className="font-mono text-xs font-semibold text-emerald-300 break-all bg-slate-900/90 px-2 py-1.5 rounded border border-slate-800 flex items-center justify-between">
                    <span>{activeModelName}</span>
                    {MODEL_DISPLAY_NAMES[activeModelName] && (
                      <span className="text-[9px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 shrink-0 ml-1">
                        {MODEL_DISPLAY_NAMES[activeModelName].name}
                      </span>
                    )}
                  </div>

                  {/* Latency and Token Telemetry */}
                  <div className="flex items-center justify-between text-[11px] font-mono text-slate-400 pt-1 border-t border-slate-800/60">
                    <span className="flex items-center gap-1">
                      <Activity className="w-3 h-3 text-cyan-400" />
                      Latency: <strong className="text-slate-200">{agent.latency_ms ?? 0} ms</strong>
                    </span>
                    <span className="flex items-center gap-1">
                      <Layers className="w-3 h-3 text-amber-400" />
                      Tokens: <strong className="text-slate-200">{(agent.tokens_spent ?? 0).toLocaleString()}</strong>
                    </span>
                  </div>

                  {/* Fallback Chain Breadcrumb */}
                  <div className="text-[10px] font-mono text-slate-500 pt-1 flex items-center justify-between">
                    <span title={agent.primary_model || 'Primary'}>
                      P: <span className={agent.fallback_level === 0 ? 'text-emerald-400 font-bold' : ''}>{(agent.primary_model || 'Primary').split('/')[1] || 'Primary'}</span>
                    </span>
                    <span>→</span>
                    <span title={agent.backup_1_model || 'Backup 1'}>
                      B1: <span className={agent.fallback_level === 1 ? 'text-blue-400 font-bold' : ''}>{(agent.backup_1_model || 'Backup 1').split('/')[1] || 'Backup 1'}</span>
                    </span>
                    <span>→</span>
                    <span title={agent.backup_2_model || 'Backup 2'}>
                      B2: <span className={agent.fallback_level === 2 ? 'text-amber-400 font-bold' : ''}>{(agent.backup_2_model || 'Backup 2').split('/')[1] || 'Backup 2'}</span>
                    </span>
                  </div>
                </div>

                {/* Model Override Selector (Strictly filtered to this agent's Primary, 1st Backup, and 2nd Backup!) */}
                <div className="space-y-1">
                  <div className="flex items-center justify-between">
                    <label className="text-[11px] text-slate-400 flex items-center gap-1 font-mono">
                      Manual Model Override:
                    </label>
                    {isFallback && (
                      <button
                        onClick={() => handleRecoverAgent(agent.id)}
                        disabled={updatingAgent === agent.id}
                        className="text-[10px] font-mono text-emerald-400 hover:text-emerald-300 underline cursor-pointer flex items-center gap-1"
                        title="Restore agent back to assigned Primary Chinese AI model"
                      >
                        <RotateCcw className="w-2.5 h-2.5" />
                        Recover to Primary
                      </button>
                    )}
                  </div>

                  {/* Restricted Dropdown: Only shows models assigned to THIS agent */}
                  <select
                    value={activeModelName}
                    disabled={updatingAgent === agent.id}
                    onChange={(e) => handleModelChange(agent.id, e.target.value)}
                    className="w-full px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs font-mono text-cyan-300 focus:outline-none focus:border-cyan-500 cursor-pointer disabled:opacity-50"
                  >
                    {dropdownOptions.map((opt) => (
                      <option key={opt.id} value={opt.id} className="bg-slate-900 text-slate-200">
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Workstation & Pause/Resume Actions */}
                <div className="flex items-center justify-between text-xs pt-1">
                  <span className="text-[11px] text-slate-500 font-mono flex items-center gap-1">
                    <MapPin className="w-3 h-3 text-slate-400" />
                    Desk: [{agent.workstation_pos.join(', ')}]
                  </span>

                  <button
                    onClick={() => handleTogglePause(agent)}
                    disabled={updatingAgent === agent.id}
                    className={`flex items-center space-x-1 px-2.5 py-1 rounded text-xs font-mono transition-all cursor-pointer ${
                      agent.paused
                        ? 'bg-emerald-950 text-emerald-400 border border-emerald-800 hover:bg-emerald-900'
                        : 'bg-slate-800 text-slate-300 border border-slate-700 hover:bg-slate-700'
                    }`}
                  >
                    {agent.paused ? (
                      <>
                        <Play className="w-3 h-3" />
                        <span>Resume</span>
                      </>
                    ) : (
                      <>
                        <Pause className="w-3 h-3" />
                        <span>Pause</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
