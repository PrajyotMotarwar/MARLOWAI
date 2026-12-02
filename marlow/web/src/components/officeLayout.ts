import { Agent, Decision, Project, ProjectChatMessage, Task } from '../types';

export interface OfficeRoleConfig {
  roleLabel: string;
  departmentShort: string;
  areaId: string;
  areaTitle: string;
  skinUrl: string;
  portraitUrl: string;
  slim: boolean;
  color: string;
  deskPos: [number, number];
  seatFacing: number;
  workZone: [number, number];
  roamSpots: [number, number][];
}

export const AGENT_OFFICE_MAP: Record<string, OfficeRoleConfig> = {
  // AREA 1 - EXECUTIVE OFFICE
  marlow: {
    roleLabel: 'Main Orchestrator & Principal Architect',
    departmentShort: 'Executive',
    areaId: 'executive_office',
    areaTitle: 'Executive Office',
    skinUrl: '/agentcraft/skins/marlow.png',
    portraitUrl: '/agentcraft/portraits/marlow.png',
    slim: false,
    color: '#3D4580',
    deskPos: [-2.5, -8.5],
    seatFacing: Math.PI,
    workZone: [0.0, 8.8],
    roamSpots: [[-2.5, -8.5], [0.0, -5.8], [0.0, 2.0], [0.0, 8.8]],
  },
  tove: {
    roleLabel: 'Executive Supervisor & Coordinator',
    departmentShort: 'Executive',
    areaId: 'executive_office',
    areaTitle: 'Executive Office',
    skinUrl: '/agentcraft/skins/tove.png',
    portraitUrl: '/agentcraft/portraits/tove.png',
    slim: true,
    color: '#98B2E2',
    deskPos: [2.5, -8.5],
    seatFacing: Math.PI,
    workZone: [2.5, -8.5],
    roamSpots: [[2.5, -8.5], [0.0, -5.8], [1.4, 2.2], [-4.2, 10.5]],
  },

  // AREA 2 - RESEARCH AND ARCHITECTURE
  juniper: {
    roleLabel: 'Lead Researcher & Requirements Analyst',
    departmentShort: 'Research & Arch',
    areaId: 'research_architecture',
    areaTitle: 'Research & Architecture',
    skinUrl: '/agentcraft/skins/juniper.png',
    portraitUrl: '/agentcraft/portraits/juniper.png',
    slim: true,
    color: '#8E66BF',
    deskPos: [-16.5, -8.5],
    seatFacing: Math.PI,
    workZone: [-16.5, -8.5],
    roamSpots: [[-16.5, -8.5], [-17.6, -2.5], [-13.5, -6.5]],
  },
  alder: {
    roleLabel: 'Principal System Architect',
    departmentShort: 'Research & Arch',
    areaId: 'research_architecture',
    areaTitle: 'Research & Architecture',
    skinUrl: '/agentcraft/skins/alder.png',
    portraitUrl: '/agentcraft/portraits/marlow.png',
    slim: false,
    color: '#6366F1',
    deskPos: [-11.0, -8.5],
    seatFacing: Math.PI,
    workZone: [-11.0, -8.5],
    roamSpots: [[-11.0, -8.5], [-1.2, -0.8], [-13.5, -6.5]],
  },

  // AREA 3 - DEVELOPMENT DEPARTMENT (5 Developers)
  kit: {
    roleLabel: 'Senior Backend Engineer',
    departmentShort: 'Software Dev',
    areaId: 'development_department',
    areaTitle: 'Development Department',
    skinUrl: '/agentcraft/skins/kit.png',
    portraitUrl: '/agentcraft/portraits/kit.png',
    slim: false,
    color: '#3C74B3',
    deskPos: [-13.2, -2.5],
    seatFacing: Math.PI / 2,
    workZone: [-13.2, -2.5],
    roamSpots: [[-13.2, -2.5], [-2.2, 2.2], [-12.0, 8.2]],
  },
  birch: {
    roleLabel: 'Database Architect & Migrations',
    departmentShort: 'Software Dev',
    areaId: 'development_department',
    areaTitle: 'Development Department',
    skinUrl: '/agentcraft/skins/birch.png',
    portraitUrl: '/agentcraft/portraits/kit.png',
    slim: false,
    color: '#B47332',
    deskPos: [-13.2, 1.0],
    seatFacing: Math.PI / 2,
    workZone: [-13.2, 1.0],
    roamSpots: [[-13.2, 1.0], [16.8, -5.0], [-2.0, 2.2]],
  },
  reed: {
    roleLabel: 'API Integration Specialist',
    departmentShort: 'Software Dev',
    areaId: 'development_department',
    areaTitle: 'Development Department',
    skinUrl: '/agentcraft/skins/reed.png',
    portraitUrl: '/agentcraft/portraits/kit.png',
    slim: false,
    color: '#287882',
    deskPos: [-13.2, 4.2],
    seatFacing: Math.PI / 2,
    workZone: [-13.2, 4.2],
    roamSpots: [[-13.2, 4.2], [-11.8, 8.2], [0.8, 2.2]],
  },
  wren: {
    roleLabel: 'Senior Frontend Engineer',
    departmentShort: 'Software Dev',
    areaId: 'development_department',
    areaTitle: 'Development Department',
    skinUrl: '/agentcraft/skins/wren.png',
    portraitUrl: '/agentcraft/portraits/wren.png',
    slim: true,
    color: '#E0A2BF',
    deskPos: [-8.8, -2.5],
    seatFacing: -Math.PI / 2,
    workZone: [-8.8, -2.5],
    roamSpots: [[-8.8, -2.5], [1.6, -0.8], [-11.5, 8.2]],
  },
  fern: {
    roleLabel: 'UI/UX Ergonomics Designer',
    departmentShort: 'Software Dev',
    areaId: 'development_department',
    areaTitle: 'Development Department',
    skinUrl: '/agentcraft/skins/fern.png',
    portraitUrl: '/agentcraft/portraits/wren.png',
    slim: true,
    color: '#5F916E',
    deskPos: [-8.8, 1.0],
    seatFacing: -Math.PI / 2,
    workZone: [-8.8, 1.0],
    roamSpots: [[-8.8, 1.0], [-8.8, -1.0], [-12.0, 8.5]],
  },

  // AREA 4 - QUALITY ASSURANCE (4 QA Engineers)
  finch: {
    roleLabel: 'Lead QA & Test Automation Engineer',
    departmentShort: 'Quality Assurance',
    areaId: 'quality_assurance',
    areaTitle: 'Quality Assurance Lab',
    skinUrl: '/agentcraft/skins/finch.png',
    portraitUrl: '/agentcraft/portraits/rowan.png',
    slim: false,
    color: '#EC4899',
    deskPos: [10.2, -1.5],
    seatFacing: Math.PI / 2,
    workZone: [17.8, 0.5],
    roamSpots: [[10.2, -1.5], [17.8, 0.5], [0.8, 2.2]],
  },
  clover: {
    roleLabel: 'Debugging & Automated Code Repair',
    departmentShort: 'Quality Assurance',
    areaId: 'quality_assurance',
    areaTitle: 'Quality Assurance Lab',
    skinUrl: '/agentcraft/skins/clover.png',
    portraitUrl: '/agentcraft/portraits/kit.png',
    slim: false,
    color: '#10B981',
    deskPos: [10.2, 2.0],
    seatFacing: Math.PI / 2,
    workZone: [10.2, 2.0],
    roamSpots: [[10.2, 2.0], [-0.8, 2.2], [17.8, 1.8]],
  },
  rowan: {
    roleLabel: 'Senior Code Reviewer & Auditor',
    departmentShort: 'Quality Assurance',
    areaId: 'quality_assurance',
    areaTitle: 'Quality Assurance Lab',
    skinUrl: '/agentcraft/skins/rowan.png',
    portraitUrl: '/agentcraft/portraits/rowan.png',
    slim: false,
    color: '#802F6E',
    deskPos: [14.8, -1.5],
    seatFacing: -Math.PI / 2,
    workZone: [14.8, -1.5],
    roamSpots: [[14.8, -1.5], [1.6, 2.2], [4.0, 10.5]],
  },
  ash: {
    roleLabel: 'Performance Profiler & Optimizer',
    departmentShort: 'Quality Assurance',
    areaId: 'quality_assurance',
    areaTitle: 'Quality Assurance Lab',
    skinUrl: '/agentcraft/skins/ash.png',
    portraitUrl: '/agentcraft/portraits/rowan.png',
    slim: false,
    color: '#F97316',
    deskPos: [14.8, 2.0],
    seatFacing: -Math.PI / 2,
    workZone: [14.8, 2.0],
    roamSpots: [[14.8, 2.0], [17.5, -5.0], [1.2, 2.2]],
  },

  // AREA 5 - SECURITY OFFICE
  sable: {
    roleLabel: 'Chief Application Security Engineer',
    departmentShort: 'Security',
    areaId: 'security_office',
    areaTitle: 'Security Office',
    skinUrl: '/agentcraft/skins/sable.png',
    portraitUrl: '/agentcraft/portraits/rowan.png',
    slim: false,
    color: '#DC2626',
    deskPos: [10.0, -8.5],
    seatFacing: Math.PI,
    workZone: [10.0, -8.5],
    roamSpots: [[10.0, -8.5], [16.5, -6.5], [2.2, -0.8]],
  },

  // AREA 6 - INFRASTRUCTURE & OPERATIONS
  moss: {
    roleLabel: 'Lead DevOps & Cloud Platform Engineer',
    departmentShort: 'Infra & Ops',
    areaId: 'infrastructure',
    areaTitle: 'Infrastructure & Server Room',
    skinUrl: '/agentcraft/skins/moss.png',
    portraitUrl: '/agentcraft/portraits/kit.png',
    slim: false,
    color: '#14B8A6',
    deskPos: [16.2, -8.2],
    seatFacing: Math.PI / 2,
    workZone: [16.2, -8.2],
    roamSpots: [[16.2, -8.2], [17.4, -6.2], [10.0, -6.5]],
  },
  maple: {
    roleLabel: 'Senior Data Engineer & Pipelines',
    departmentShort: 'Infra & Ops',
    areaId: 'infrastructure',
    areaTitle: 'Infrastructure & Server Room',
    skinUrl: '/agentcraft/skins/maple.png',
    portraitUrl: '/agentcraft/portraits/tove.png',
    slim: true,
    color: '#EAB308',
    deskPos: [16.2, -4.8],
    seatFacing: Math.PI / 2,
    workZone: [16.2, -4.8],
    roamSpots: [[16.2, -4.8], [15.5, 8.2], [17.4, -6.5]],
  },

  // AREA 7 - AI AND ML LAB
  bramble: {
    roleLabel: 'AI/ML Innovation & Embeddings Engineer',
    departmentShort: 'AI / ML Lab',
    areaId: 'ai_ml_lab',
    areaTitle: 'AI & ML Lab',
    skinUrl: '/agentcraft/skins/bramble.png',
    portraitUrl: '/agentcraft/portraits/juniper.png',
    slim: false,
    color: '#A855F7',
    deskPos: [15.5, 9.2],
    seatFacing: 0,
    workZone: [15.5, 9.2],
    roamSpots: [[15.5, 9.2], [13.0, 8.5], [-17.2, 0.5]],
  },

  // AREA 8 - DOCUMENTATION LIBRARY
  piper: {
    roleLabel: 'Lead Technical Documentarian',
    departmentShort: 'Documentation',
    areaId: 'documentation_library',
    areaTitle: 'Documentation & Memory Library',
    skinUrl: '/agentcraft/skins/piper.png',
    portraitUrl: '/agentcraft/portraits/tove.png',
    slim: true,
    color: '#0EA5E9',
    deskPos: [-17.8, 0.5],
    seatFacing: -Math.PI / 2,
    workZone: [-17.8, 0.5],
    roamSpots: [[-17.8, 0.5], [-17.6, -2.5], [-13.2, 8.2]],
  },
};

export const CONFERENCE_SPOTS: Record<string, [number, number]> = {
  marlow: [-1.8, -0.8],
  tove: [1.8, -0.8],
  alder: [-0.6, -0.8],
  juniper: [0.6, -0.8],
  kit: [-1.8, 2.2],
  wren: [1.8, 2.2],
  finch: [0.6, 2.2],
  clover: [-0.6, 2.2],
  rowan: [-2.6, 0.6],
  ash: [2.6, 0.6],
  birch: [-2.6, 1.8],
  fern: [2.6, 1.8],
  reed: [-1.2, 2.8],
  sable: [1.2, 2.8],
  moss: [-2.6, -0.4],
  maple: [2.6, -0.4],
  bramble: [0.0, 2.9],
  piper: [0.0, -1.2],
};

export function getOfficeRoleConfig(agent: Agent, idx: number): OfficeRoleConfig {
  const key = agent.id.toLowerCase();
  if (AGENT_OFFICE_MAP[key]) return AGENT_OFFICE_MAP[key];
  const fallback = Object.values(AGENT_OFFICE_MAP)[idx % 18];
  return { ...fallback, roleLabel: agent.title };
}

/**
 * 2D Grid A* Pathfinder matching GridPathfinder from AgentCraft.
 * Ensures all 18 agents walk cleanly around walls, desks, conference table, fireplace & server racks.
 */
export class OfficeWalkGrid {
  readonly minX = -22;
  readonly maxX = 22;
  readonly minZ = -12;
  readonly maxZ = 16;
  private blocked: Set<string> = new Set();

  blockCell(x: number, z: number) {
    this.blocked.add(`${Math.round(x)},${Math.round(z)}`);
  }

  blockRect(x0: number, z0: number, x1: number, z1: number) {
    for (let x = Math.round(x0); x <= Math.round(x1); x++) {
      for (let z = Math.round(z0); z <= Math.round(z1); z++) {
        this.blockCell(x, z);
      }
    }
  }

  unblockCell(x: number, z: number) {
    this.blocked.delete(`${Math.round(x)},${Math.round(z)}`);
  }

  isBlocked(x: number, z: number): boolean {
    if (x < this.minX + 1 || x > this.maxX - 1 || z < this.minZ + 1 || z > this.maxZ - 1) return true;
    return this.blocked.has(`${Math.round(x)},${Math.round(z)}`);
  }

  findPath(startX: number, startZ: number, goalX: number, goalZ: number): [number, number][] {
    const sx = Math.max(this.minX + 1, Math.min(this.maxX - 1, Math.round(startX)));
    const sz = Math.max(this.minZ + 1, Math.min(this.maxZ - 1, Math.round(startZ)));
    let gx = Math.max(this.minX + 1, Math.min(this.maxX - 1, Math.round(goalX)));
    let gz = Math.max(this.minZ + 1, Math.min(this.maxZ - 1, Math.round(goalZ)));

    // Snap goal to nearest open cell if slightly inside furniture footprint
    if (this.isBlocked(gx, gz)) {
      let best: [number, number] | null = null;
      let bestD = 999;
      for (let ox = -2; ox <= 2; ox++) {
        for (let oz = -2; oz <= 2; oz++) {
          if (!this.isBlocked(gx + ox, gz + oz)) {
            const d = Math.hypot(ox, oz);
            if (d < bestD) {
              bestD = d;
              best = [gx + ox, gz + oz];
            }
          }
        }
      }
      if (best) {
        gx = best[0];
        gz = best[1];
      }
    }

    if (sx === gx && sz === gz) return [[goalX, goalZ]];

    const key = (x: number, z: number) => `${x},${z}`;
    const open: { x: number; z: number; g: number; f: number }[] = [
      { x: sx, z: sz, g: 0, f: Math.hypot(gx - sx, gz - sz) },
    ];
    const gScore = new Map<string, number>([[key(sx, sz), 0]]);
    const cameFrom = new Map<string, [number, number]>();
    const closed = new Set<string>();
    const dirs: [number, number, number][] = [
      [1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1],
      [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414],
    ];

    let steps = 0;
    while (open.length > 0 && steps < 1800) {
      steps++;
      open.sort((a, b) => a.f - b.f);
      const cur = open.shift()!;
      const ck = key(cur.x, cur.z);
      if (cur.x === gx && cur.z === gz) {
        const path: [number, number][] = [[goalX, goalZ]];
        let px = cur.x;
        let pz = cur.z;
        while (cameFrom.has(key(px, pz))) {
          const prev = cameFrom.get(key(px, pz))!;
          if (prev[0] === sx && prev[1] === sz) break;
          path.unshift([prev[0], prev[1]]);
          px = prev[0];
          pz = prev[1];
        }
        return path;
      }
      closed.add(ck);

      for (const [dx, dz, cost] of dirs) {
        const nx = cur.x + dx;
        const nz = cur.z + dz;
        const nk = key(nx, nz);
        if (closed.has(nk)) continue;
        if (this.isBlocked(nx, nz) && !(nx === gx && nz === gz)) continue;
        if (dx !== 0 && dz !== 0) {
          if (this.isBlocked(cur.x + dx, cur.z) || this.isBlocked(cur.x, cur.z + dz)) continue;
        }
        const tentG = cur.g + cost;
        if (tentG < (gScore.get(nk) ?? Infinity)) {
          cameFrom.set(nk, [cur.x, cur.z]);
          gScore.set(nk, tentG);
          const f = tentG + Math.hypot(gx - nx, gz - nz);
          const existing = open.find((o) => o.x === nx && o.z === nz);
          if (existing) existing.f = f;
          else open.push({ x: nx, z: nz, g: tentG, f });
        }
      }
    }

    return [[goalX, goalZ]];
  }
}

export function buildOfficeWalkGrid(): OfficeWalkGrid {
  const g = new OfficeWalkGrid();
  // Perimeter walls
  g.blockRect(-22, -12, 22, -11);
  g.blockRect(-22, -11, -21, 15);
  g.blockRect(21, -11, 22, 15);
  // South hall divider at z = 5 with central & side doorways
  g.blockRect(-20, 5, -15, 5);
  g.blockRect(-10, 5, -3, 5);
  g.blockRect(3, 5, 10, 5);
  g.blockRect(15, 5, 20, 5);

  // Role-based department partitions (always leaving doorways open)
  // Research & Arch / Executive / Security / Infra north dividers
  g.blockRect(-6, -11, -6, -7);
  g.blockRect(6, -11, 6, -7);
  g.blockRect(-5, -5, -3, -5);
  g.blockRect(3, -5, 5, -5);
  g.blockRect(7, -5, 11, -5);
  g.blockRect(14, -10, 14, -8);
  // Documentation Library (Piper) vs Software Dev partition
  g.blockRect(-16, -4, -16, -1);
  g.blockRect(-16, 2, -16, 4);
  // AI/ML Lab (Bramble) vs Atrium partition
  g.blockRect(10, 6, 10, 8);
  g.blockRect(10, 11, 10, 13);

  // Desk slabs & server racks & library shelves
  Object.values(AGENT_OFFICE_MAP).forEach((cfg) => {
    const fwdX = Math.round(Math.sin(cfg.seatFacing) * 1.3);
    const fwdZ = Math.round(Math.cos(cfg.seatFacing) * 1.3);
    g.blockCell(cfg.deskPos[0] + fwdX, cfg.deskPos[1] + fwdZ);
    g.unblockCell(cfg.deskPos[0], cfg.deskPos[1]);
  });

  // Central Meeting Table (x: -2..2, z: 0..1)
  g.blockRect(-2, 0, 2, 1);
  // Executive Meeting Table (x: -1..1, z: -6)
  g.blockRect(-1, -6, 1, -6);
  // Documentation / Memory Archive shelves (x: -20, z: -4..4)
  g.blockRect(-20, -4, -20, 4);
  // Server racks (x: 19..20, z: -9..-4)
  g.blockRect(19, -9, 20, -4);
  // Fireplace hearth (x: -15..-12, z: 11..12)
  g.blockRect(-15, 11, -12, 12);
  // Goal Atrium plinth (0, 11)
  g.blockRect(-1, 10, 1, 12);
  // Task Wall (-6, 9..13) & Decision Podium (6, 11)
  g.blockRect(-7, 9, -6, 13);
  g.blockRect(6, 10, 7, 12);

  return g;
}

const STATE_COLOR: Record<string, string> = {
  idle: '#94A3B8',
  thinking: '#F59E0B',
  planning: '#A855F7',
  researching: '#8B5CF6',
  reading: '#8B5CF6',
  working: '#38BDF8',
  editing: '#38BDF8',
  running: '#0EA5E9',
  testing: '#EC4899',
  debugging: '#F43F5E',
  reviewing: '#6366F1',
  waiting_user: '#F97316',
  waiting_for_approval: '#F97316',
  celebrating: '#22C55E',
  completed: '#10B981',
  done: '#10B981',
  error: '#EF4444',
  failed: '#EF4444',
  blocked: '#EF4444',
  paused: '#64748B',
};

/** Paint dynamic Minecraft-style workstation monitor readout with live Python activity */
export function paintMonitorCanvas(
  ctx: CanvasRenderingContext2D,
  agent: Agent,
  cfg: OfficeRoleConfig,
  taskTitle?: string
) {
  const w = ctx.canvas.width;
  const h = ctx.canvas.height;
  const statusHex = STATE_COLOR[agent.state] || '#38BDF8';

  ctx.fillStyle = '#0F172A';
  ctx.fillRect(0, 0, w, h);

  // Header stripe
  ctx.fillStyle = '#1E293B';
  ctx.fillRect(0, 0, w, 34);
  ctx.fillStyle = statusHex;
  ctx.fillRect(0, 32, w, 3);

  ctx.font = 'bold 14px monospace';
  ctx.fillStyle = '#F8FAFC';
  ctx.fillText(`${agent.name.toUpperCase()} - ${cfg.departmentShort.toUpperCase()}`, 10, 22);

  ctx.font = 'bold 11px monospace';
  ctx.fillStyle = statusHex;
  const stLabel = `STATUS: ${agent.state.toUpperCase()}`;
  ctx.fillText(stLabel, w - ctx.measureText(stLabel).width - 10, 22);

  // Task & File
  ctx.font = '12px monospace';
  ctx.fillStyle = '#94A3B8';
  ctx.fillText('Task:', 10, 56);
  ctx.fillStyle = '#E2E8F0';
  ctx.fillText((taskTitle || agent.task_id || 'Standing by cleanly').slice(0, 28), 54, 56);

  ctx.fillStyle = '#94A3B8';
  ctx.fillText('File:', 10, 76);
  ctx.fillStyle = '#38BDF8';
  ctx.fillText((agent.current_file || 'workspace/ready').slice(0, 28), 54, 76);

  // Activity Feed
  ctx.fillStyle = '#94A3B8';
  ctx.fillText('Activity:', 10, 100);
  ctx.fillStyle = '#CBD5E1';
  const lines = [agent.activity, ...(agent.recent_activities || []).slice(-2).map((a) => a.activity)];
  const unique = Array.from(new Set(lines.filter(Boolean))).slice(0, 3);
  unique.forEach((line, idx) => {
    ctx.fillText(`> ${line.slice(0, 32)}`, 12, 120 + idx * 18);
  });
}

/** Paint 4-Column Interactive Minecraft Task Wall (TODO | DOING | REVIEW | DONE) */
export function paintTaskWallCanvas(ctx: CanvasRenderingContext2D, tasks: Task[]) {
  const w = ctx.canvas.width;
  const h = ctx.canvas.height;
  ctx.fillStyle = '#1E1B18';
  ctx.fillRect(0, 0, w, h);

  ctx.fillStyle = '#2B241E';
  ctx.fillRect(0, 0, w, 34);
  ctx.font = 'bold 16px monospace';
  ctx.fillStyle = '#FCD34D';
  ctx.fillText(`TASK WALL (${tasks.length} TASKS)`, 14, 23);

  const cols: { key: Task['status']; title: string; color: string }[] = [
    { key: 'todo', title: 'TODO', color: '#94A3B8' },
    { key: 'doing', title: 'DOING', color: '#38BDF8' },
    { key: 'review', title: 'REVIEW', color: '#A855F7' },
    { key: 'done', title: 'DONE', color: '#10B981' },
  ];

  const colW = (w - 20) / 4;
  cols.forEach((col, i) => {
    const x = 10 + i * colW;
    ctx.fillStyle = '#292524';
    ctx.fillRect(x + 3, 42, colW - 6, h - 50);
    ctx.fillStyle = col.color;
    ctx.fillRect(x + 3, 42, colW - 6, 4);

    const colTasks = tasks.filter((t) => t.status === col.key);
    ctx.font = 'bold 12px monospace';
    ctx.fillStyle = col.color;
    ctx.fillText(`${col.title} (${colTasks.length})`, x + 10, 62);

    colTasks.slice(0, 4).forEach((t, ti) => {
      const y = 74 + ti * 38;
      ctx.fillStyle = '#1C1917';
      ctx.fillRect(x + 8, y, colW - 16, 32);
      ctx.strokeStyle = col.color;
      ctx.strokeRect(x + 8, y, colW - 16, 32);
      ctx.font = 'bold 10px monospace';
      ctx.fillStyle = '#F8FAFC';
      ctx.fillText(t.title.slice(0, 14), x + 12, y + 14);
      ctx.font = '9px monospace';
      ctx.fillStyle = '#A8A29E';
      ctx.fillText(`@${(t.assignee || 'team').slice(0, 10)}`, x + 12, y + 26);
    });
  });
}

/** Paint Live Goal Atrium Project Overview Board */
export function paintGoalAtriumCanvas(
  ctx: CanvasRenderingContext2D,
  project: Project | null,
  tasks: Task[],
  decisions: Decision[],
  agents: Agent[]
) {
  const w = ctx.canvas.width;
  const h = ctx.canvas.height;
  ctx.fillStyle = '#0F172A';
  ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = '#38BDF8';
  ctx.lineWidth = 4;
  ctx.strokeRect(4, 4, w - 8, h - 8);

  const doneCount = tasks.filter((t) => t.status === 'done').length;
  const doingCount = tasks.filter((t) => t.status === 'doing' || t.status === 'review').length;
  const openDec = decisions.filter((d) => d.status === 'open').length;
  const activeAgents = agents.filter((a) => !a.paused && a.state !== 'idle' && a.state !== 'completed' && a.state !== 'done').length;
  const progress = project?.progress ?? (tasks.length ? Math.round((doneCount / tasks.length) * 100) : 0);

  ctx.font = 'bold 16px monospace';
  ctx.fillStyle = '#38BDF8';
  ctx.fillText((project?.name || 'MARLOW AI STUDIO HQ').slice(0, 26), 16, 30);

  ctx.font = '12px monospace';
  ctx.fillStyle = '#CBD5E1';
  ctx.fillText(`PROGRESS: ${progress}%   ACTIVE AGENTS: ${activeAgents}/18`, 16, 56);
  ctx.fillText(`TASKS DONE: ${doneCount}/${tasks.length}   RUNNING: ${doingCount}   APPROVALS: ${openDec}`, 16, 78);

  // Progress bar
  ctx.fillStyle = '#1E293B';
  ctx.fillRect(16, 94, w - 32, 16);
  ctx.fillStyle = progress >= 100 ? '#10B981' : '#38BDF8';
  ctx.fillRect(16, 94, Math.max(8, ((w - 32) * Math.min(100, progress)) / 100), 16);
}

/** Paint Live Minecraft Prompt Board showing User Prompts & Project Goal */
export function paintPromptBoardCanvas(
  ctx: CanvasRenderingContext2D,
  project: Project | null,
  messages: ProjectChatMessage[]
) {
  const w = ctx.canvas.width;
  const h = ctx.canvas.height;
  ctx.fillStyle = '#1A140F';
  ctx.fillRect(0, 0, w, h);

  ctx.fillStyle = '#332518';
  ctx.fillRect(0, 0, w, 38);
  ctx.fillStyle = '#C9A227';
  ctx.fillRect(0, 36, w, 3);

  ctx.font = 'bold 16px monospace';
  ctx.fillStyle = '#FCD34D';
  ctx.fillText('PROMPT BOARD - WHAT YOU PROMPTED', 14, 24);

  // Project Directive Box
  ctx.fillStyle = '#241B14';
  ctx.fillRect(12, 46, w - 24, 58);
  ctx.strokeStyle = '#6B5441';
  ctx.lineWidth = 2;
  ctx.strokeRect(12, 46, w - 24, 58);

  ctx.font = 'bold 12px monospace';
  ctx.fillStyle = '#38BDF8';
  ctx.fillText(`PROJECT: ${(project?.name || 'MARLOW AI WORKSPACE').slice(0, 42)}`, 20, 64);
  ctx.font = '11px monospace';
  ctx.fillStyle = '#E2E8F0';
  const desc = (project?.description || 'Submit a project prompt below to direct all 18 agents.').trim();
  ctx.fillText(desc.slice(0, 60), 20, 82);
  if (desc.length > 60) {
    ctx.fillText(desc.slice(60, 120), 20, 96);
  }

  // Recent User Prompts
  const userPrompts = messages.filter(
    (m) => m.category === 'user_message' || m.sender_id === 'user'
  );
  ctx.font = 'bold 11px monospace';
  ctx.fillStyle = '#C9A227';
  ctx.fillText(`USER PROMPTS (${userPrompts.length}):`, 14, 122);

  if (userPrompts.length === 0) {
    ctx.font = '11px monospace';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText('> Initial project build prompt active...', 16, 144);
  } else {
    userPrompts.slice(-3).reverse().forEach((msg, idx) => {
      const y = 132 + idx * 36;
      ctx.fillStyle = '#221C16';
      ctx.fillRect(12, y, w - 24, 30);
      ctx.strokeStyle = '#4B3A2C';
      ctx.strokeRect(12, y, w - 24, 30);
      ctx.font = 'bold 11px monospace';
      ctx.fillStyle = '#F8FAFC';
      ctx.fillText(`> ${msg.content.replace(/\s+/g, ' ').slice(0, 56)}`, 18, y + 19);
    });
  }
}

/** Paint Live Minecraft Completion Board showing Deliverables & Finished Work */
export function paintCompletionBoardCanvas(
  ctx: CanvasRenderingContext2D,
  project: Project | null,
  tasks: Task[],
  agents: Agent[]
) {
  const w = ctx.canvas.width;
  const h = ctx.canvas.height;
  ctx.fillStyle = '#0F1A15';
  ctx.fillRect(0, 0, w, h);

  ctx.fillStyle = '#152B21';
  ctx.fillRect(0, 0, w, 38);
  ctx.fillStyle = '#10B981';
  ctx.fillRect(0, 36, w, 3);

  const doneTasks = tasks.filter((t) => t.status === 'done');
  const activeCount = agents.filter((a) => !a.paused && a.state !== 'idle').length;
  const pct = project?.progress ?? (tasks.length ? Math.round((doneTasks.length / tasks.length) * 100) : 0);

  ctx.font = 'bold 16px monospace';
  ctx.fillStyle = '#34D399';
  ctx.fillText(`COMPLETION BOARD (${pct}%)`, 14, 24);

  // Progress Gauge
  ctx.fillStyle = '#1B2E26';
  ctx.fillRect(14, 48, w - 28, 20);
  ctx.fillStyle = pct >= 100 ? '#10B981' : '#2FA3A0';
  ctx.fillRect(14, 48, Math.max(8, ((w - 28) * Math.min(100, pct)) / 100), 20);
  ctx.font = 'bold 11px monospace';
  ctx.fillStyle = '#F8FAFC';
  ctx.fillText(`DONE: ${doneTasks.length}/${tasks.length} TASKS   |   ACTIVE STAFF: ${activeCount}/18`, 22, 62);

  // Completed Deliverables List
  ctx.font = 'bold 11px monospace';
  ctx.fillStyle = '#6EE7B7';
  ctx.fillText('COMPLETED DELIVERABLES:', 14, 88);

  const recentDone = doneTasks.slice(-4).reverse();
  if (recentDone.length === 0) {
    ctx.font = '11px monospace';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText('Waiting for agents to finish current milestone...', 16, 112);
  } else {
    recentDone.forEach((t, idx) => {
      const y = 96 + idx * 36;
      ctx.fillStyle = '#14241D';
      ctx.fillRect(14, y, w - 28, 30);
      ctx.strokeStyle = '#10B981';
      ctx.strokeRect(14, y, w - 28, 30);
      ctx.font = 'bold 11px monospace';
      ctx.fillStyle = '#ECFDF5';
      ctx.fillText(`[OK] ${t.title.slice(0, 38)}`, 20, y + 14);
      ctx.font = '10px monospace';
      ctx.fillStyle = '#6EE7B7';
      ctx.fillText(`by @${(t.assignee || 'team').slice(0, 14)}`, 20, y + 26);
    });
  }
}
