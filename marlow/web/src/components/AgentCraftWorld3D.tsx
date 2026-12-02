import React, { Component, ErrorInfo, ReactNode, useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  Compass,
  Eye,
  ListChecks,
  Maximize2,
  MessageSquare,
  Minimize2,
  Moon,
  Pause,
  Play,
  RefreshCw,
  Sun,
  Target,
  Terminal,
  User,
  Users,
} from 'lucide-react';
import { Agent, Decision, Project, ProjectChatMessage, Task } from '../types';
import {
  AGENT_OFFICE_MAP,
  buildOfficeWalkGrid,
  CONFERENCE_SPOTS,
  getOfficeRoleConfig,
  OfficeRoleConfig,
  paintCompletionBoardCanvas,
  paintGoalAtriumCanvas,
  paintMonitorCanvas,
  paintPromptBoardCanvas,
  paintTaskWallCanvas,
} from './officeLayout';
import {
  createMinecraftCharacterRig,
  loadPixelTexture,
  makeZoneSignSprite,
  MinecraftCharacterRig,
} from './minecraft3d';
import { AgentCraftOfficeOverlays, StudioInspectorMode } from './AgentCraftOfficeOverlays';

export interface SpeechBubbleEvent {
  agentId: string;
  agentName: string;
  text: string;
  to?: string;
  ts: number;
  expiresAt: number;
}

interface AgentCraftWorld3DProps {
  agents: Agent[];
  tasks: Task[];
  decisions: Decision[];
  activeProject: Project | null;
  speechBubbles: Record<string, SpeechBubbleEvent>;
  messages?: ProjectChatMessage[];
  compactHeight?: boolean;
  onToggleExpand?: () => void;
  expanded?: boolean;
  onSelectAgent?: (agent: Agent) => void;
  onMentionAgent?: (agentName: string) => void;
  onPauseAgent?: (agentId: string) => Promise<void>;
  onResumeAgent?: (agentId: string) => Promise<void>;
  onAnswerDecision?: (decisionId: string, option: string, text?: string) => Promise<void>;
}

const CORE_SIX_IDS = ['marlow', 'alder', 'kit', 'wren', 'finch', 'clover'];

const STATE_HEX: Record<string, string> = {
  idle: '#94A3B8',
  thinking: '#F59E0B',
  planning: '#A855F7',
  researching: '#8B5CF6',
  reading: '#8B5CF6',
  working: '#2FA3A0',
  editing: '#38BDF8',
  running: '#0EA5E9',
  testing: '#EC4899',
  debugging: '#E11D48',
  reviewing: '#6366F1',
  waiting_user: '#F97316',
  waiting_for_approval: '#F97316',
  celebrating: '#449635',
  completed: '#10B981',
  done: '#10B981',
  error: '#EF4444',
  failed: '#DC2626',
  blocked: '#DC2626',
  paused: '#64748B',
};

type CameraPreset = 'inside' | 'walk' | 'agent' | 'exec' | 'devqa' | 'atrium' | 'infra';

interface HuddleInfo {
  peerId: string;
  topic: string;
  expiresAt: number;
}

interface LiveAgentRuntime {
  id: string;
  cfg: OfficeRoleConfig;
  rig: MinecraftCharacterRig;
  x: number;
  z: number;
  yaw: number;
  targetX: number;
  targetZ: number;
  waypoints: [number, number][];
  walkPhase: number;
  sitFactor: number;
  roamTimer: number;
  monCanvas: HTMLCanvasElement;
  monTex: THREE.CanvasTexture;
  lampMesh: THREE.Mesh;
  lampMat: THREE.MeshBasicMaterial;
}

class SceneErrorBoundary extends Component<
  { children: ReactNode; onReset: () => void },
  { hasError: boolean; message: string }
> {
  constructor(props: { children: ReactNode; onReset: () => void }) {
    super(props);
    this.state = { hasError: false, message: '' };
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, message: error.message || '3D Renderer error' };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.warn('AgentCraft 3D recovered from error:', error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex flex-col items-center justify-center h-full bg-[#18130F] text-[#F4EFE6] p-6 text-center gap-3">
          <AlertTriangle className="w-8 h-8 text-amber-400" />
          <div className="text-sm font-bold text-amber-300">3D Office Renderer Paused</div>
          <p className="text-xs text-[#C7B8A5] max-w-md">{this.state.message}</p>
          <button
            type="button"
            onClick={() => {
              this.setState({ hasError: false, message: '' });
              this.props.onReset();
            }}
            className="px-3 py-1.5 bg-[#449635] border border-[#72D65E] text-white text-xs font-bold flex items-center gap-1.5 cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Reload 3D Office</span>
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

export const AgentCraftWorld3D: React.FC<AgentCraftWorld3DProps> = (props) => {
  const {
    agents,
    tasks,
    decisions,
    activeProject,
    speechBubbles,
    messages = [],
    compactHeight = false,
    onToggleExpand,
    expanded = false,
    onSelectAgent,
    onMentionAgent,
    onPauseAgent,
    onResumeAgent,
    onAnswerDecision,
  } = props;

  const containerRef = useRef<HTMLDivElement>(null);
  const [sceneKey, setSceneKey] = useState(0);
  const [contextLost, setContextLost] = useState(false);

  const [selectedAgentId, setSelectedAgentId] = useState<string>('marlow');
  const [cameraMode, setCameraMode] = useState<CameraPreset>('inside');
  const [showAll18, setShowAll18] = useState<boolean>(true);
  const [timeOfDay, setTimeOfDay] = useState<'day' | 'golden' | 'night'>('day');
  const [inspectorMode, setInspectorMode] = useState<StudioInspectorMode>(null);
  const [nearbyHint, setNearbyHint] = useState<string>('');

  // Mutable refs for 0-allocation animation loop (never rebuild WebGL scene on state updates)
  const agentsRef = useRef<Agent[]>(agents);
  const tasksRef = useRef<Task[]>(tasks);
  const decisionsRef = useRef<Decision[]>(decisions);
  const projectRef = useRef<Project | null>(activeProject);
  const messagesRef = useRef<ProjectChatMessage[]>(messages);
  const bubblesRef = useRef<Record<string, SpeechBubbleEvent>>(speechBubbles);
  const selectedIdRef = useRef<string>(selectedAgentId);
  const showAll18Ref = useRef<boolean>(showAll18);
  const cameraModeRef = useRef<CameraPreset>(cameraMode);
  const timeRef = useRef<'day' | 'golden' | 'night'>(timeOfDay);
  const huddlesRef = useRef<Record<string, HuddleInfo>>({});
  const playerRef = useRef({
    x: 0.0,
    z: 7.4,
    yaw: Math.PI,
    waypoints: [] as [number, number][],
    walkPhase: 0,
  });

  // Camera transition callback stored so UI preset buttons smoothly reposition OrbitControls
  const applyPresetRef = useRef<((mode: CameraPreset) => void) | null>(null);

  useEffect(() => {
    agentsRef.current = agents;
  }, [agents]);
  useEffect(() => {
    tasksRef.current = tasks;
  }, [tasks]);
  useEffect(() => {
    decisionsRef.current = decisions;
  }, [decisions]);
  useEffect(() => {
    projectRef.current = activeProject;
  }, [activeProject]);
  useEffect(() => {
    messagesRef.current = messages;
  }, [messages]);
  useEffect(() => {
    bubblesRef.current = speechBubbles;
    const now = Date.now();
    Object.values(speechBubbles).forEach((b) => {
      if (b.to) {
        const fromId = b.agentId.toLowerCase();
        const toId = b.to.toLowerCase();
        if (AGENT_OFFICE_MAP[fromId] && AGENT_OFFICE_MAP[toId] && fromId !== toId) {
          huddlesRef.current[fromId] = { peerId: toId, topic: b.text, expiresAt: now + 9000 };
          huddlesRef.current[toId] = { peerId: fromId, topic: b.text, expiresAt: now + 9000 };
        }
      }
    });
  }, [speechBubbles]);
  useEffect(() => {
    selectedIdRef.current = selectedAgentId;
  }, [selectedAgentId]);
  useEffect(() => {
    showAll18Ref.current = showAll18;
  }, [showAll18]);
  useEffect(() => {
    cameraModeRef.current = cameraMode;
    applyPresetRef.current?.(cameraMode);
  }, [cameraMode]);
  useEffect(() => {
    timeRef.current = timeOfDay;
  }, [timeOfDay]);

  const visibleAgents = useMemo(
    () => (showAll18 ? agents : agents.filter((a) => CORE_SIX_IDS.includes(a.id.toLowerCase()))),
    [agents, showAll18]
  );

  const selectedAgent = useMemo(
    () => agents.find((a) => a.id === selectedAgentId) || agents[0] || null,
    [agents, selectedAgentId]
  );

  const getRoleCfg = (agent: Agent, idx: number): OfficeRoleConfig => getOfficeRoleConfig(agent, idx);

  // Main Stable Three.js Engine (runs strictly once per mount / manual reset)
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const disposables: { dispose: () => void }[] = [];
    const track = <T extends { dispose: () => void }>(item: T): T => {
      disposables.push(item);
      return item;
    };

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#18130F');
    scene.fog = new THREE.Fog('#18130F', 34, 58);

    const w0 = Math.max(container.clientWidth, 320);
    const h0 = Math.max(container.clientHeight, 260);
    const camera = new THREE.PerspectiveCamera(48, w0 / h0, 0.25, 85);
    camera.position.set(0, 5.8, 12.6);

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: 'high-performance',
      alpha: false,
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
    renderer.setSize(w0, h0);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.domElement.style.display = 'block';
    renderer.domElement.style.width = '100%';
    renderer.domElement.style.height = '100%';
    renderer.domElement.style.outline = 'none';
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    const handleContextLost = (e: Event) => {
      e.preventDefault();
      setContextLost(true);
    };
    const handleContextRestored = () => {
      setContextLost(false);
    };
    renderer.domElement.addEventListener('webglcontextlost', handleContextLost);
    renderer.domElement.addEventListener('webglcontextrestored', handleContextRestored);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minPolarAngle = 0.28;
    controls.maxPolarAngle = Math.PI / 2 - 0.08;
    controls.minDistance = 2.8;
    controls.maxDistance = 20.5;
    controls.target.set(0, 1.4, -2.5);
    controls.update();

    // Lighting Rig (no harsh flickering shadows)
    const hemiLight = new THREE.HemisphereLight('#FFF4DF', '#3D2B1F', 1.15);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight('#FFF6E3', 1.05);
    dirLight.position.set(8, 13, 7);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.set(1024, 1024);
    dirLight.shadow.camera.near = 1;
    dirLight.shadow.camera.far = 36;
    dirLight.shadow.camera.left = -22;
    dirLight.shadow.camera.right = 22;
    dirLight.shadow.camera.top = 15;
    dirLight.shadow.camera.bottom = -15;
    dirLight.shadow.bias = -0.0008;
    scene.add(dirLight);

    const fireLight = new THREE.PointLight('#FF7A2F', 2.2, 10, 1.6);
    fireLight.position.set(-13.5, 1.4, 11.4);
    scene.add(fireLight);

    const atriumLight = new THREE.PointLight('#38BDF8', 1.8, 11, 1.6);
    atriumLight.position.set(0, 2.5, 11.0);
    scene.add(atriumLight);

    // Helper Materials with cached AgentCraft Pixel Textures
    const makeTexMat = (url: string, rx = 1, ry = 1, emissiveHex?: string) =>
      track(
        new THREE.MeshLambertMaterial({
          map: loadPixelTexture(url, rx, ry),
          ...(emissiveHex ? { emissive: new THREE.Color(emissiveHex), emissiveIntensity: 0.45 } : {}),
        })
      );

    const oakFloorMat = makeTexMat('/agentcraft/blocks/oak_parquet.png', 43, 26);
    const runnerMat = makeTexMat('/agentcraft/blocks/terracotta_tile.png', 3, 20);
    const walnutColMat = makeTexMat('/agentcraft/blocks/walnut_panel.png', 1, 7);
    const walnutTrimMat = makeTexMat('/agentcraft/blocks/walnut_trim.png', 4, 1);
    const plasterWallMat = makeTexMat('/agentcraft/blocks/plaster_panel.png', 6, 4);
    const glassMat = track(
      new THREE.MeshLambertMaterial({
        color: '#88C8E8',
        transparent: true,
        opacity: 0.32,
      })
    );
    const windowBackdropMat = track(
      new THREE.MeshBasicMaterial({
        color: '#BFDFF2',
      })
    );
    const ceilingGlowMat = makeTexMat('/agentcraft/blocks/glow_panel_emissive.png', 1, 1, '#FFE6A3');
    const darkOakMat = track(new THREE.MeshLambertMaterial({ color: '#4A3423' }));
    const chairOakMat = track(new THREE.MeshLambertMaterial({ color: '#785538' }));
    const consoleFrontMat = makeTexMat('/agentcraft/blocks/console_front.png');
    const monitorBackMat = makeTexMat('/agentcraft/blocks/monitor_back.png');
    const memArchiveMat = makeTexMat('/agentcraft/blocks/memory_archive_front.png');
    const memCatalogMat = makeTexMat('/agentcraft/blocks/memory_catalog_front.png');
    const podiumFrontMat = makeTexMat('/agentcraft/blocks/decision_podium_front_lit.png', 1, 1, '#D97706');
    const podiumTopMat = makeTexMat('/agentcraft/blocks/decision_podium_top_lit.png', 1, 1, '#F59E0B');
    const mergeTopMat = makeTexMat('/agentcraft/blocks/merge_station_top_emissive.png', 1, 1, '#38BDF8');

    const walkFloorMeshes: THREE.Object3D[] = [];
    const clickableMeshes: THREE.Object3D[] = [];

    const addBox = (
      w: number,
      h: number,
      d: number,
      x: number,
      y: number,
      z: number,
      mat: THREE.Material,
      castShadow = false,
      receiveShadow = true,
      userData?: Record<string, string>
    ) => {
      const geo = track(new THREE.BoxGeometry(w, h, d));
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(x, y, z);
      mesh.castShadow = castShadow;
      mesh.receiveShadow = receiveShadow;
      if (userData) {
        Object.assign(mesh.userData, userData);
        clickableMeshes.push(mesh);
      }
      scene.add(mesh);
      return mesh;
    };

    // 1. INDOOR-ONLY STUDIO FLOOR & PERIMETER WALLS (No outside grass/void!)
    const mainFloorGeo = track(new THREE.PlaneGeometry(43, 26));
    const mainFloor = new THREE.Mesh(mainFloorGeo, oakFloorMat);
    mainFloor.rotation.x = -Math.PI / 2;
    mainFloor.position.set(0, 0, 1.5);
    mainFloor.receiveShadow = true;
    mainFloor.userData.walkFloor = true;
    scene.add(mainFloor);
    walkFloorMeshes.push(mainFloor);

    // Central terracotta walkway (y = 0.015 prevents z-fighting)
    const runnerGeo = track(new THREE.PlaneGeometry(3.0, 20.0));
    const runner = new THREE.Mesh(runnerGeo, runnerMat);
    runner.rotation.x = -Math.PI / 2;
    runner.position.set(0, 0.015, 3.5);
    runner.receiveShadow = true;
    runner.userData.walkFloor = true;
    scene.add(runner);
    walkFloorMeshes.push(runner);

    // Role-based Department Floor Carpets (prevents z-fighting at y = 0.016)
    const addDeptRug = (w: number, d: number, x: number, z: number, hex: string) => {
      const g = track(new THREE.PlaneGeometry(w, d));
      const m = track(
        new THREE.MeshLambertMaterial({
          map: loadPixelTexture('/agentcraft/blocks/plaster_panel.png', Math.max(1, Math.round(w)), Math.max(1, Math.round(d))),
          color: hex,
        })
      );
      const mesh = new THREE.Mesh(g, m);
      mesh.rotation.x = -Math.PI / 2;
      mesh.position.set(x, 0.016, z);
      mesh.receiveShadow = true;
      mesh.userData.walkFloor = true;
      scene.add(mesh);
      walkFloorMeshes.push(mesh);
    };
    addDeptRug(11.0, 5.5, 0, -8.3, '#8C6D46');       // 1. Executive Suite (Marlow, Tove)
    addDeptRug(13.5, 5.5, -13.8, -8.3, '#553C7A');   // 2. Research & Arch (Juniper, Alder)
    addDeptRug(9.2, 9.4, -11.5, 0.0, '#1E4E68');     // 3. Software Dev (Kit, Birch, Reed, Wren, Fern)
    addDeptRug(3.8, 9.4, -18.5, 0.0, '#1B4965');     // 4. Docs & Memory Library (Piper)
    addDeptRug(7.2, 5.5, 10.2, -8.3, '#6B242B');     // 5. Security Office (Sable)
    addDeptRug(6.2, 7.2, 17.6, -7.2, '#1A4D4A');     // 6. Infra & Servers (Moss, Maple)
    addDeptRug(10.5, 8.2, 12.2, 0.5, '#6B2A52');     // 7. Quality Assurance Lab (Finch, Clover, Rowan, Ash)
    addDeptRug(9.8, 7.8, 15.8, 9.6, '#4A2574');      // 8. AI & ML Lab (Bramble)
    addDeptRug(10.0, 7.0, -13.5, 9.5, '#9C7A54');    // 9. Common Lounge (Fireplace & Sofas)

    // Enclosed Outer Perimeter Walls (Height = 7.4) with warm sunlit frosted windows
    const WALL_H = 7.4;
    // North Wall (z = -11.5) with large studio windows
    addBox(43.4, 1.4, 0.6, 0, 0.7, -11.5, walnutColMat);
    addBox(43.4, 2.2, 0.6, 0, 6.3, -11.5, plasterWallMat);
    for (let px = -21; px <= 21; px += 7) {
      addBox(0.85, WALL_H, 0.72, px, WALL_H / 2, -11.5, walnutColMat, true);
      if (px < 21) {
        // Frosted sunlit window backing + glass pane
        addBox(6.15, 3.8, 0.25, px + 3.5, 3.3, -11.65, windowBackdropMat, false, false);
        addBox(6.15, 3.8, 0.14, px + 3.5, 3.3, -11.42, glassMat, false, false);
      }
    }
    // South Wall (z = 14.5)
    addBox(43.4, 2.2, 0.6, 0, 1.1, 14.5, walnutColMat);
    addBox(43.4, 2.0, 0.6, 0, 6.4, 14.5, plasterWallMat);
    for (let px = -21; px <= 21; px += 7) {
      addBox(0.85, WALL_H, 0.72, px, WALL_H / 2, 14.5, walnutColMat);
      if (px < 21) {
        addBox(6.15, 3.2, 0.25, px + 3.5, 3.8, 14.65, windowBackdropMat, false, false);
        addBox(6.15, 3.2, 0.14, px + 3.5, 3.8, 14.42, glassMat, false, false);
      }
    }
    // West & East Walls (x = -21.5 and x = 21.5)
    addBox(0.6, WALL_H, 26.4, -21.5, WALL_H / 2, 1.5, plasterWallMat);
    addBox(0.6, WALL_H, 26.4, 21.5, WALL_H / 2, 1.5, plasterWallMat);
    for (let pz = -11; pz <= 14; pz += 5) {
      addBox(0.75, WALL_H, 0.8, -21.5, WALL_H / 2, pz, walnutColMat);
      addBox(0.75, WALL_H, 0.8, 21.5, WALL_H / 2, pz, walnutColMat);
    }

    // Timber Ceiling Cross-Beams & Recessed Studio Lantern Panels (y = 7.2)
    addBox(43.6, 0.3, 26.6, 0, 7.55, 1.5, darkOakMat, false, false);
    for (let bx = -14; bx <= 14; bx += 7) {
      addBox(0.45, 0.45, 26.0, bx, 7.15, 1.5, walnutTrimMat, false, false);
    }
    for (let lx = -14; lx <= 14; lx += 7) {
      for (let lz = -7; lz <= 10; lz += 8.5) {
        addBox(1.8, 0.14, 1.2, lx, 7.36, lz, ceilingGlowMat, false, false);
      }
    }

    // Interior Role-Based Walnut & Glass Department Partitions (matching WalkGrid doorways)
    const addDivider = (x0: number, z0: number, x1: number, z1: number) => {
      const cx = (x0 + x1) / 2;
      const cz = (z0 + z1) / 2;
      const sx = Math.max(0.35, Math.abs(x1 - x0) + 0.35);
      const sz = Math.max(0.35, Math.abs(z1 - z0) + 0.35);
      addBox(sx, 0.9, sz, cx, 0.45, cz, walnutTrimMat, true);
      addBox(sx * 0.96, 1.1, sz * 0.7, cx, 1.45, cz, glassMat, false, false);
    };
    addDivider(-20, 5, -15, 5);
    addDivider(-10, 5, -3, 5);
    addDivider(3, 5, 10, 5);
    addDivider(15, 5, 20, 5);
    // Executive / Research / Security / Infra north department walls with doorways
    addDivider(-6, -11, -6, -7);
    addDivider(6, -11, 6, -7);
    addDivider(-5, -5, -3, -5);
    addDivider(3, -5, 5, -5);
    addDivider(7, -5, 11, -5);
    addDivider(14, -10, 14, -8);
    // Docs Library vs Software Dev & AI Lab vs Atrium dividers
    addDivider(-16, -4, -16, -1);
    addDivider(-16, 2, -16, 4);
    addDivider(10, 6, 10, 8);
    addDivider(10, 11, 10, 13);

    // 9 Indoor Department Zone Wall Plaques (by Role Roster)
    const zoneSigns: [string, string, number, number, number][] = [
      ['EXECUTIVE • MARLOW & TOVE', '#C9A227', 0, 5.5, -10.8],
      ['RESEARCH & ARCH • JUNIPER & ALDER', '#8B5CF6', -13.5, 5.5, -10.8],
      ['SOFTWARE DEV • KIT BIRCH REED WREN FERN', '#38BDF8', -11.5, 4.4, -5.2],
      ['QA & DEBUG LAB • FINCH CLOVER ROWAN ASH', '#EC4899', 12.2, 4.4, -5.2],
      ['SECURITY • SABLE', '#EF4444', 10.2, 5.5, -10.8],
      ['INFRA & DATA • MOSS & MAPLE', '#14B8A6', 17.8, 5.5, -10.8],
      ['AI & ML LAB • BRAMBLE', '#A855F7', 15.8, 4.6, 5.4],
      ['DOCS & MEMORY • PIPER', '#0EA5E9', -18.4, 4.6, -4.5],
      ['COMMON LOUNGE & ATRIUM', '#449635', -13.5, 4.6, 5.4],
    ];
    zoneSigns.forEach(([title, col, sx, sy, sz]) => {
      const z = track(makeZoneSignSprite(title, col));
      z.sprite.position.set(sx, sy, sz);
      scene.add(z.sprite);
    });

    // Central Meeting Table & Executive Table
    addBox(4.4, 0.16, 2.0, 0, 0.78, 0.5, darkOakMat, true);
    addBox(0.35, 0.76, 0.35, -1.6, 0.38, 0.5, walnutColMat);
    addBox(0.35, 0.76, 0.35, 1.6, 0.38, 0.5, walnutColMat);
    addBox(2.4, 0.16, 1.2, 0, 0.78, -6.0, darkOakMat, true);
    addBox(0.3, 0.76, 0.3, 0, 0.38, -6.0, walnutColMat);

    // 8. Documentation / Memory Library Bookshelves (x = -20.2, z = -4..4)
    for (let bz = -4; bz <= 4; bz += 2) {
      addBox(1.1, 3.0, 1.8, -20.2, 1.5, bz, bz % 4 === 0 ? memArchiveMat : memCatalogMat, true, true, {
        station: 'memory_library',
      });
    }

    // 6. Infrastructure Server Racks (x = 19.6, z = -9..-4) with animated LED strips
    const serverLeds: THREE.MeshBasicMaterial[] = [];
    const rackBodyMat = track(new THREE.MeshLambertMaterial({ color: '#1A202C' }));
    for (let rz = -9; rz <= -4.5; rz += 1.5) {
      addBox(1.1, 3.2, 1.1, 19.6, 1.6, rz, rackBodyMat, true);
      const ledMat = track(new THREE.MeshBasicMaterial({ color: '#2FA3A0' }));
      serverLeds.push(ledMat);
      addBox(0.14, 2.2, 0.14, 18.98, 1.7, rz - 0.25, ledMat, false, false);
      addBox(0.14, 2.2, 0.14, 18.98, 1.7, rz + 0.25, ledMat, false, false);
    }

    // 7. AI/ML Lab Glowing Core Station (15.5, 11.2)
    addBox(1.8, 0.9, 1.8, 15.5, 0.45, 11.2, mergeTopMat, true);

    // 9. Cozy Lounge Fireplace (x = -13.5, z = 12.2) + Sofas + Flames
    const hearthMat = makeTexMat('/agentcraft/blocks/terracotta_tile.png', 3, 2);
    addBox(3.4, 2.8, 1.4, -13.5, 1.4, 12.2, hearthMat, true);
    const emberMat = track(new THREE.MeshBasicMaterial({ color: '#FF5A1F' }));
    addBox(1.8, 0.35, 0.7, -13.5, 0.25, 11.8, emberMat, false, false);
    const flameMat = track(new THREE.MeshBasicMaterial({ color: '#FACC15' }));
    const flames: THREE.Mesh[] = [];
    for (let fi = 0; fi < 4; fi++) {
      const f = addBox(0.28, 0.55, 0.28, -14.0 + fi * 0.35, 0.7, 11.75, flameMat, false, false);
      flames.push(f);
    }
    const sofaMat = track(new THREE.MeshLambertMaterial({ color: '#7C4A2D' }));
    addBox(3.0, 0.65, 1.1, -13.5, 0.32, 8.2, sofaMat, true);
    addBox(3.0, 0.55, 0.28, -13.5, 0.75, 7.75, sofaMat, true);
    addBox(1.8, 0.42, 0.9, -13.5, 0.21, 9.8, darkOakMat, true);

    // Decorative Potted Office Plants
    const leafMat = track(new THREE.MeshLambertMaterial({ color: '#2F855A' }));
    const potMat = track(new THREE.MeshLambertMaterial({ color: '#9C4221' }));
    [[-19.5, 12.8], [-7.5, -10.0], [7.5, -10.0], [19.5, 12.8], [-3.2, 4.2], [3.2, 4.2]].forEach(([px, pz]) => {
      addBox(0.7, 0.55, 0.7, px, 0.275, pz, potMat, true);
      addBox(0.95, 0.95, 0.95, px, 1.0, pz, leafMat, true);
    });

    // Interactive Command Boards & Central Stations:
    // A) Task Board (-6.5, 11.2 Atrium + North Wall Left -13.5, 3.3, -10.8)
    const taskCanvas = document.createElement('canvas');
    taskCanvas.width = 512;
    taskCanvas.height = 256;
    const taskTex = track(new THREE.CanvasTexture(taskCanvas));
    taskTex.colorSpace = THREE.SRGBColorSpace;
    const taskScreenMat = track(new THREE.MeshBasicMaterial({ map: taskTex }));
    addBox(4.2, 2.2, 0.35, -6.5, 1.7, 11.4, darkOakMat, true, true, { station: 'task_wall' });
    addBox(3.9, 1.9, 0.1, -6.5, 1.7, 11.18, taskScreenMat, false, false, { station: 'task_wall' });
    // Prominent North Wall Task Board overlooking Research & Software Dev
    addBox(6.2, 2.7, 0.24, -13.5, 3.3, -10.95, darkOakMat, false, false, { station: 'task_wall' });
    addBox(5.85, 2.4, 0.08, -13.5, 3.3, -10.78, taskScreenMat, false, false, { station: 'task_wall' });

    // B) Prompt Board ("What You Prompted" Center Executive North Wall + Near Atrium)
    const promptCanvas = document.createElement('canvas');
    promptCanvas.width = 560;
    promptCanvas.height = 256;
    const promptTex = track(new THREE.CanvasTexture(promptCanvas));
    promptTex.colorSpace = THREE.SRGBColorSpace;
    const promptScreenMat = track(new THREE.MeshBasicMaterial({ map: promptTex }));
    const brassFrameMat = track(new THREE.MeshLambertMaterial({ color: '#9A7820' }));
    addBox(6.8, 2.9, 0.24, 0, 3.3, -10.95, brassFrameMat, false, false, { station: 'prompt_board' });
    addBox(6.45, 2.58, 0.08, 0, 3.3, -10.78, promptScreenMat, false, false, { station: 'prompt_board' });

    // C) Completion Board ("Completed Deliverables" North Wall Right overlooking QA & Infra)
    const completionCanvas = document.createElement('canvas');
    completionCanvas.width = 512;
    completionCanvas.height = 256;
    const completionTex = track(new THREE.CanvasTexture(completionCanvas));
    completionTex.colorSpace = THREE.SRGBColorSpace;
    const completionScreenMat = track(new THREE.MeshBasicMaterial({ map: completionTex }));
    const emeraldFrameMat = track(new THREE.MeshLambertMaterial({ color: '#1F5C3F' }));
    addBox(6.2, 2.7, 0.24, 13.5, 3.3, -10.95, emeraldFrameMat, false, false, { station: 'completion_board' });
    addBox(5.85, 2.4, 0.08, 13.5, 3.3, -10.78, completionScreenMat, false, false, { station: 'completion_board' });

    // D) Goal Atrium Plinth + Rotating Cyan Crystal + Holo Board (0, 11.0)
    addBox(2.4, 0.65, 2.4, 0, 0.325, 11.0, mergeTopMat, true, true, { station: 'goal_atrium' });
    const crystalGeo = track(new THREE.OctahedronGeometry(0.45, 0));
    const crystalMat = track(new THREE.MeshBasicMaterial({ color: '#38BDF8', wireframe: false }));
    const crystalMesh = new THREE.Mesh(crystalGeo, crystalMat);
    crystalMesh.position.set(0, 1.35, 11.0);
    crystalMesh.userData.station = 'goal_atrium';
    clickableMeshes.push(crystalMesh);
    scene.add(crystalMesh);

    const goalCanvas = document.createElement('canvas');
    goalCanvas.width = 480;
    goalCanvas.height = 144;
    const goalTex = track(new THREE.CanvasTexture(goalCanvas));
    goalTex.colorSpace = THREE.SRGBColorSpace;
    const goalBoardMat = track(new THREE.MeshBasicMaterial({ map: goalTex }));
    addBox(3.4, 1.1, 0.18, 0, 2.55, 11.3, darkOakMat, false, false, { station: 'goal_atrium' });
    addBox(3.2, 0.92, 0.08, 0, 2.55, 11.18, goalBoardMat, false, false, { station: 'goal_atrium' });

    // C) Decision Podium (6.5, 11.0)
    addBox(1.4, 1.15, 1.2, 6.5, 0.575, 11.0, podiumFrontMat, true, true, { station: 'decision_podium' });
    addBox(1.5, 0.16, 1.3, 6.5, 1.23, 11.0, podiumTopMat, true, true, { station: 'decision_podium' });
    const podiumBeaconMat = track(new THREE.MeshBasicMaterial({ color: '#FACC15' }));
    const podiumBeacon = addBox(0.38, 0.38, 0.38, 6.5, 1.9, 11.0, podiumBeaconMat, false, false, {
      station: 'decision_podium',
    });

    // Build all 18 Agent Workstations & 3D Minecraft Skin Rigs
    const walkGrid = buildOfficeWalkGrid();
    const agentMap = new Map<string, LiveAgentRuntime>();

    const deskTopMat = track(new THREE.MeshLambertMaterial({ color: '#5D4030' }));
    const legMat = track(new THREE.MeshLambertMaterial({ color: '#2D1E15' }));

    Object.entries(AGENT_OFFICE_MAP).forEach(([id, cfg]) => {
      const rig = createMinecraftCharacterRig(id, cfg.skinUrl, cfg.slim, cfg.color);
      rig.root.position.set(cfg.deskPos[0], 0, cfg.deskPos[1]);
      rig.root.rotation.y = cfg.seatFacing;
      scene.add(rig.root);
      clickableMeshes.push(rig.root);

      // Desk placed strictly along seatFacing direction
      const fwdX = Math.sin(cfg.seatFacing);
      const fwdZ = Math.cos(cfg.seatFacing);
      const deskX = cfg.deskPos[0] + fwdX * 1.18;
      const deskZ = cfg.deskPos[1] + fwdZ * 1.18;

      // Desk Table + Legs
      addBox(1.65, 0.14, 0.92, deskX, 0.78, deskZ, deskTopMat, true);
      addBox(0.14, 0.72, 0.14, deskX - 0.7, 0.36, deskZ - 0.35, legMat);
      addBox(0.14, 0.72, 0.14, deskX + 0.7, 0.36, deskZ + 0.35, legMat);
      // Console / Keyboard slab
      addBox(0.9, 0.08, 0.38, deskX - fwdX * 0.15, 0.88, deskZ - fwdZ * 0.15, consoleFrontMat);

      // Oak Chair at deskPos
      addBox(0.62, 0.12, 0.62, cfg.deskPos[0], 0.44, cfg.deskPos[1], chairOakMat, true);
      addBox(0.62, 0.65, 0.12, cfg.deskPos[0] - fwdX * 0.28, 0.82, cfg.deskPos[1] - fwdZ * 0.28, chairOakMat, true);

      // Dynamic Live Workstation Monitor facing the agent
      const monCanvas = document.createElement('canvas');
      monCanvas.width = 256;
      monCanvas.height = 160;
      const monTex = track(new THREE.CanvasTexture(monCanvas));
      monTex.colorSpace = THREE.SRGBColorSpace;
      const monScreenMat = track(new THREE.MeshBasicMaterial({ map: monTex }));

      const monGroup = new THREE.Group();
      monGroup.position.set(deskX + fwdX * 0.18, 1.24, deskZ + fwdZ * 0.18);
      monGroup.rotation.y = cfg.seatFacing + Math.PI;
      const bezel = new THREE.Mesh(track(new THREE.BoxGeometry(1.16, 0.76, 0.12)), monitorBackMat);
      bezel.castShadow = true;
      bezel.userData.agentId = id;
      const screen = new THREE.Mesh(track(new THREE.PlaneGeometry(1.06, 0.66)), monScreenMat);
      screen.position.z = 0.068;
      screen.userData.agentId = id;
      monGroup.add(bezel, screen);
      scene.add(monGroup);
      clickableMeshes.push(bezel, screen);

      // Per-Agent Desk Status Lamp Cube
      const lampMat = track(new THREE.MeshBasicMaterial({ color: '#94A3B8' }));
      const lampMesh = new THREE.Mesh(track(new THREE.BoxGeometry(0.24, 0.24, 0.24)), lampMat);
      lampMesh.position.set(deskX + Math.cos(cfg.seatFacing) * 0.62, 1.0, deskZ - Math.sin(cfg.seatFacing) * 0.62);
      lampMesh.userData.agentId = id;
      scene.add(lampMesh);
      clickableMeshes.push(lampMesh);

      agentMap.set(id, {
        id,
        cfg,
        rig,
        x: cfg.deskPos[0],
        z: cfg.deskPos[1],
        yaw: cfg.seatFacing,
        targetX: cfg.deskPos[0],
        targetZ: cfg.deskPos[1],
        waypoints: [],
        walkPhase: Math.random() * 6,
        sitFactor: 1,
        roamTimer: 4 + Math.random() * 6,
        monCanvas,
        monTex,
        lampMesh,
        lampMat,
      });
    });

    // Build Playable "YOU" 3D Minecraft Avatar
    const playerRig = createMinecraftCharacterRig('you', null, false, '#449635');
    playerRig.updateNameplate('YOU (Director)', '#449635', 'WALK MODE', false);
    playerRig.ringMesh.visible = true;
    playerRig.root.position.set(playerRef.current.x, 0, playerRef.current.z);
    scene.add(playerRig.root);

    // Camera Presets Setup (strictly inside office)
    const applyPreset = (mode: CameraPreset) => {
      if (mode === 'inside') {
        camera.position.set(0, 6.2, 12.6);
        controls.target.set(0, 1.4, -2.5);
      } else if (mode === 'exec') {
        camera.position.set(0, 4.0, -2.2);
        controls.target.set(0, 1.3, -8.5);
      } else if (mode === 'devqa') {
        camera.position.set(0, 5.2, 8.8);
        controls.target.set(0, 1.2, -0.5);
      } else if (mode === 'atrium') {
        camera.position.set(0, 3.8, 3.8);
        controls.target.set(0, 1.5, 11.0);
      } else if (mode === 'infra') {
        camera.position.set(8.5, 4.2, -0.5);
        controls.target.set(17.5, 1.4, -6.5);
      } else if (mode === 'walk') {
        const p = playerRef.current;
        camera.position.set(p.x - Math.sin(p.yaw) * 4.8, 3.2, p.z - Math.cos(p.yaw) * 4.8);
        controls.target.set(p.x, 1.4, p.z);
      }
      controls.update();
    };
    applyPresetRef.current = applyPreset;
    applyPreset(cameraModeRef.current);

    // Keyboard WASD + Arrow keys + [E] inspect
    const keysDown = new Set<string>();
    const onKeyDown = (e: KeyboardEvent) => {
      const tag = (document.activeElement?.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea') return;
      const k = e.key.toLowerCase();
      if (['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(k)) {
        keysDown.add(k);
        if (cameraModeRef.current !== 'walk') {
          setCameraMode('walk');
        }
      }
      if (k === 'e') {
        const p = playerRef.current;
        let nearestId: string | null = null;
        let bestD = 3.6;
        agentMap.forEach((rt, id) => {
          const d = Math.hypot(rt.x - p.x, rt.z - p.z);
          if (d < bestD) {
            bestD = d;
            nearestId = id;
          }
        });
        if (nearestId) {
          setSelectedAgentId(nearestId);
          setInspectorMode({ kind: 'agent', agentId: nearestId });
          return;
        }
        if (Math.hypot(-6.5 - p.x, 11.0 - p.z) < 3.8 || Math.hypot(-13.5 - p.x, -9.8 - p.z) < 3.8)
          setInspectorMode({ kind: 'task_wall' });
        else if (Math.hypot(0 - p.x, -9.8 - p.z) < 3.8) setInspectorMode({ kind: 'prompt_board' });
        else if (Math.hypot(13.5 - p.x, -9.8 - p.z) < 3.8) setInspectorMode({ kind: 'completion_board' });
        else if (Math.hypot(0 - p.x, 11.0 - p.z) < 3.8) setInspectorMode({ kind: 'goal_atrium' });
        else if (Math.hypot(6.5 - p.x, 11.0 - p.z) < 3.8) setInspectorMode({ kind: 'decision_podium' });
        else if (Math.hypot(-19.5 - p.x, 0 - p.z) < 4.5) setInspectorMode({ kind: 'memory_library' });
      }
    };
    const onKeyUp = (e: KeyboardEvent) => {
      keysDown.delete(e.key.toLowerCase());
    };
    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('keyup', onKeyUp);

    // Pointer Raycaster (Zero-allocation reuse)
    const raycaster = new THREE.Raycaster();
    const pointerNdc = new THREE.Vector2();
    const downPos = { x: 0, y: 0 };

    const onPointerDown = (e: PointerEvent) => {
      downPos.x = e.clientX;
      downPos.y = e.clientY;
    };

    const onPointerUp = (e: PointerEvent) => {
      if (Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) > 6) return; // Dragged camera, don't trigger click
      const rect = renderer.domElement.getBoundingClientRect();
      pointerNdc.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      pointerNdc.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointerNdc, camera);

      const hits = raycaster.intersectObjects(clickableMeshes, true);
      if (hits.length > 0) {
        let obj: THREE.Object3D | null = hits[0].object;
        while (obj) {
          if (obj.userData.agentId) {
            const aid = String(obj.userData.agentId);
            setSelectedAgentId(aid);
            setInspectorMode({ kind: 'agent', agentId: aid });
            const matched = agentsRef.current.find((a) => a.id.toLowerCase() === aid.toLowerCase());
            if (matched) onSelectAgent?.(matched);
            return;
          }
          if (obj.userData.station) {
            setInspectorMode({
              kind: obj.userData.station as
                | 'task_wall'
                | 'prompt_board'
                | 'completion_board'
                | 'goal_atrium'
                | 'decision_podium'
                | 'memory_library',
            });
            return;
          }
          obj = obj.parent;
        }
      }

      // Click empty floor -> Walk "YOU" smoothly using A* pathfinding
      const floorHits = raycaster.intersectObjects(walkFloorMeshes, false);
      if (floorHits.length > 0) {
        const pt = floorHits[0].point;
        const p = playerRef.current;
        p.waypoints = walkGrid.findPath(p.x, p.z, pt.x, pt.z);
      }
    };

    renderer.domElement.addEventListener('pointerdown', onPointerDown);
    renderer.domElement.addEventListener('pointerup', onPointerUp);

    // ResizeObserver keeps projection crisp
    const ro = new ResizeObserver((entries) => {
      const rect = entries[0]?.contentRect;
      if (!rect || rect.width < 10 || rect.height < 10) return;
      camera.aspect = rect.width / rect.height;
      camera.updateProjectionMatrix();
      renderer.setSize(rect.width, rect.height, false);
    });
    ro.observe(container);

    // Pre-allocated vectors for 0-GC animation loop
    const fwdVec = new THREE.Vector3();
    const rightVec = new THREE.Vector3();
    const upVec = new THREE.Vector3(0, 1, 0);
    const prevPlayerPos = new THREE.Vector3();

    let lastFrameTime = performance.now();
    let monitorSyncTimer = 0;
    let hintTimer = 0;
    let rafId = 0;

    const animate = (nowMs: number) => {
      rafId = requestAnimationFrame(animate);
      const dt = Math.min(0.05, Math.max(0.001, (nowMs - lastFrameTime) / 1000));
      lastFrameTime = nowMs;
      const nowWall = Date.now();
      const tSec = nowMs * 0.001;

      // 1. Lighting & Atmosphere
      if (timeRef.current === 'night') {
        hemiLight.intensity = 0.65;
        dirLight.intensity = 0.45;
        windowBackdropMat.color.set('#1E293B');
      } else if (timeRef.current === 'golden') {
        hemiLight.intensity = 1.05;
        dirLight.intensity = 1.15;
        windowBackdropMat.color.set('#FDBA74');
      } else {
        hemiLight.intensity = 1.18;
        dirLight.intensity = 1.05;
        windowBackdropMat.color.set('#BFDFF2');
      }

      // Animated Fireplace, Atrium Crystal, Decision Beacon, Server LEDs
      fireLight.intensity = 2.0 + Math.sin(tSec * 9.5) * 0.45;
      flames.forEach((f, idx) => {
        f.scale.y = 0.7 + 0.45 * Math.abs(Math.sin(tSec * 7.5 + idx * 1.4));
        f.position.y = 0.48 + f.scale.y * 0.25;
      });
      crystalMesh.rotation.y += dt * 1.3;
      crystalMesh.position.y = 1.35 + Math.sin(tSec * 2.5) * 0.14;
      const openDecCount = decisionsRef.current.filter((d) => d.status === 'open').length;
      podiumBeacon.visible = openDecCount > 0;
      if (openDecCount > 0) {
        podiumBeacon.rotation.y += dt * 2.5;
        podiumBeacon.position.y = 1.85 + Math.sin(tSec * 4.5) * 0.15;
      }
      serverLeds.forEach((m, idx) => {
        const pulse = Math.sin(tSec * 4.5 + idx * 1.3) > 0;
        m.color.setHex(pulse ? 0x38bdf8 : 0x10b981);
      });

      // 2. Playable YOU Avatar Movement (WASD / Camera-relative OR Click Waypoint)
      const p = playerRef.current;
      prevPlayerPos.set(p.x, 0, p.z);
      let moveX = 0;
      let moveZ = 0;
      camera.getWorldDirection(fwdVec);
      fwdVec.y = 0;
      if (fwdVec.lengthSq() > 0.001) fwdVec.normalize();
      else fwdVec.set(0, 0, -1);
      rightVec.crossVectors(fwdVec, upVec).normalize();

      if (keysDown.has('w') || keysDown.has('arrowup')) {
        moveX += fwdVec.x;
        moveZ += fwdVec.z;
      }
      if (keysDown.has('s') || keysDown.has('arrowdown')) {
        moveX -= fwdVec.x;
        moveZ -= fwdVec.z;
      }
      if (keysDown.has('a') || keysDown.has('arrowleft')) {
        moveX -= rightVec.x;
        moveZ -= rightVec.z;
      }
      if (keysDown.has('d') || keysDown.has('arrowright')) {
        moveX += rightVec.x;
        moveZ += rightVec.z;
      }

      let playerWalking = false;
      if (moveX !== 0 || moveZ !== 0) {
        p.waypoints = [];
        const len = Math.hypot(moveX, moveZ);
        const speed = 5.4;
        const nx = p.x + (moveX / len) * speed * dt;
        const nz = p.z + (moveZ / len) * speed * dt;
        if (!walkGrid.isBlocked(Math.round(nx), Math.round(p.z))) p.x = Math.max(-20.2, Math.min(20.2, nx));
        if (!walkGrid.isBlocked(Math.round(p.x), Math.round(nz))) p.z = Math.max(-10.2, Math.min(13.2, nz));
        p.yaw = Math.atan2(moveX, moveZ);
        p.walkPhase += dt * 11;
        playerWalking = true;
      } else if (p.waypoints.length > 0) {
        const [wx, wz] = p.waypoints[0];
        const dx = wx - p.x;
        const dz = wz - p.z;
        const dist = Math.hypot(dx, dz);
        if (dist < 0.25) {
          p.waypoints.shift();
        } else {
          const step = Math.min(dist, 5.0 * dt);
          p.x += (dx / dist) * step;
          p.z += (dz / dist) * step;
          p.yaw = Math.atan2(dx, dz);
          p.walkPhase += dt * 11;
          playerWalking = true;
        }
      }

      playerRig.root.position.set(p.x, 0, p.z);
      playerRig.root.rotation.y = p.yaw;
      const pSwing = playerWalking ? Math.sin(p.walkPhase) * 0.65 : 0;
      playerRig.rightLegPivot.rotation.x = pSwing;
      playerRig.leftLegPivot.rotation.x = -pSwing;
      playerRig.rightArmPivot.rotation.x = -pSwing * 0.8;
      playerRig.leftArmPivot.rotation.x = pSwing * 0.8;

      // In Walk mode, translate camera & orbit target along with YOU delta cleanly
      if (cameraModeRef.current === 'walk') {
        const dx = p.x - prevPlayerPos.x;
        const dz = p.z - prevPlayerPos.z;
        controls.target.x += dx;
        controls.target.z += dz;
        camera.position.x += dx;
        camera.position.z += dz;
      }

      // 3. Synchronize & Animate All 18 3D Minecraft Agents
      const allLive = agentsRef.current;
      for (let i = 0; i < allLive.length; i++) {
        const agent = allLive[i];
        const aid = agent.id.toLowerCase();
        const rt = agentMap.get(aid);
        if (!rt) continue;

        const isVisible = showAll18Ref.current || CORE_SIX_IDS.includes(aid);
        rt.rig.root.visible = isVisible;
        if (!isVisible) continue;

        const st = (agent.state || 'idle').toLowerCase();
        const isWorking = ['working', 'editing', 'running', 'testing', 'debugging', 'planning', 'researching', 'reading', 'reviewing'].includes(st);
        const isCelebrating = ['celebrating', 'completed', 'done'].includes(st);
        const huddle = huddlesRef.current[aid] && huddlesRef.current[aid].expiresAt > nowWall ? huddlesRef.current[aid] : null;

        // Target Resolution (Collaboration Huddle > Celebration > Desk Work)
        let desiredX = rt.cfg.deskPos[0];
        let desiredZ = rt.cfg.deskPos[1];
        if (huddle) {
          const spot = CONFERENCE_SPOTS[aid] || rt.cfg.workZone;
          desiredX = spot[0];
          desiredZ = spot[1];
        } else if (isCelebrating) {
          desiredX = rt.cfg.workZone[0];
          desiredZ = rt.cfg.workZone[1];
        } else if (st === 'idle' && !agent.paused) {
          rt.roamTimer -= dt;
          if (rt.roamTimer <= 0) {
            rt.roamTimer = 7 + Math.random() * 8;
            const pick = rt.cfg.roamSpots[Math.floor(Math.random() * rt.cfg.roamSpots.length)];
            desiredX = pick[0];
            desiredZ = pick[1];
          } else {
            desiredX = rt.targetX;
            desiredZ = rt.targetZ;
          }
        }

        if (Math.hypot(desiredX - rt.targetX, desiredZ - rt.targetZ) > 0.35) {
          rt.targetX = desiredX;
          rt.targetZ = desiredZ;
          rt.waypoints = walkGrid.findPath(rt.x, rt.z, desiredX, desiredZ);
        }

        let wpX = rt.targetX;
        let wpZ = rt.targetZ;
        if (rt.waypoints.length > 0) {
          wpX = rt.waypoints[0][0];
          wpZ = rt.waypoints[0][1];
          if (Math.hypot(wpX - rt.x, wpZ - rt.z) < 0.25) {
            rt.waypoints.shift();
            if (rt.waypoints.length > 0) {
              wpX = rt.waypoints[0][0];
              wpZ = rt.waypoints[0][1];
            } else {
              wpX = rt.targetX;
              wpZ = rt.targetZ;
            }
          }
        }

        const dx = wpX - rt.x;
        const dz = wpZ - rt.z;
        const dist = Math.hypot(dx, dz);
        const walking = dist > 0.14 || rt.waypoints.length > 0;

        if (walking && dist > 0.01) {
          const step = Math.min(dist, (huddle ? 3.4 : 2.4) * dt);
          rt.x += (dx / dist) * step;
          rt.z += (dz / dist) * step;
          rt.yaw = Math.atan2(dx, dz);
          rt.walkPhase += dt * 9.5;
          rt.sitFactor = 0;

          const sw = Math.sin(rt.walkPhase) * 0.65;
          rt.rig.bodyGroup.position.y = Math.abs(Math.cos(rt.walkPhase)) * 0.04;
          rt.rig.rightLegPivot.rotation.x = sw;
          rt.rig.leftLegPivot.rotation.x = -sw;
          rt.rig.rightArmPivot.rotation.x = -sw * 0.75;
          rt.rig.leftArmPivot.rotation.x = sw * 0.75;
        } else {
          const atDesk = Math.hypot(rt.x - rt.cfg.deskPos[0], rt.z - rt.cfg.deskPos[1]) < 0.4 && !huddle && !isCelebrating;
          if (huddle && agentMap.has(huddle.peerId)) {
            const peer = agentMap.get(huddle.peerId)!;
            rt.yaw = Math.atan2(peer.x - rt.x, peer.z - rt.z);
          } else if (atDesk) {
            rt.yaw = rt.cfg.seatFacing;
          }

          if (atDesk) {
            rt.rig.bodyGroup.position.y = -0.26;
            rt.rig.rightLegPivot.rotation.x = -1.35;
            rt.rig.leftLegPivot.rotation.x = -1.35;
            const typeBob = isWorking ? Math.sin(tSec * 12 + i) * 0.22 : 0;
            rt.rig.rightArmPivot.rotation.x = -0.75 + typeBob;
            rt.rig.leftArmPivot.rotation.x = -0.75 - typeBob;
          } else {
            rt.rig.bodyGroup.position.y = isCelebrating ? Math.abs(Math.sin(tSec * 6 + i)) * 0.28 : 0;
            rt.rig.rightLegPivot.rotation.x = 0;
            rt.rig.leftLegPivot.rotation.x = 0;
            rt.rig.rightArmPivot.rotation.x = isCelebrating ? -2.4 : Math.sin(tSec * 2 + i) * 0.08;
            rt.rig.leftArmPivot.rotation.x = isCelebrating ? -2.4 : -Math.sin(tSec * 2 + i) * 0.08;
          }
          rt.rig.headGroup.rotation.y = st === 'thinking' ? Math.sin(tSec * 1.8 + i) * 0.28 : 0;
        }

        rt.rig.root.position.set(rt.x, 0, rt.z);
        rt.rig.root.rotation.y = rt.yaw;
        const isSel = aid === selectedIdRef.current.toLowerCase();
        rt.rig.ringMesh.visible = isSel;

        const hex = STATE_HEX[st] || '#94A3B8';
        rt.lampMat.color.set(hex);
        rt.rig.updateNameplate(agent.name, hex, st, isSel);

        const bubble = bubblesRef.current[aid] || bubblesRef.current[agent.id];
        const bubbleText = bubble && bubble.expiresAt > nowWall ? bubble.text : '';
        rt.rig.updateSpeechBubble(bubbleText, huddle ? '#2FA3A0' : hex);
      }

      // 4. Follow Agent Mode Tracking
      if (cameraModeRef.current === 'agent') {
        const sel = agentMap.get(selectedIdRef.current.toLowerCase());
        if (sel) {
          controls.target.x += (sel.x - controls.target.x) * Math.min(1, dt * 6);
          controls.target.y += (1.3 - controls.target.y) * Math.min(1, dt * 6);
          controls.target.z += (sel.z - controls.target.z) * Math.min(1, dt * 6);
        }
      }

      // 5. Strict Indoor-Only Bounds Clamping (NEVER clips into sky, floor, or exterior void!)
      controls.target.x = Math.max(-18.5, Math.min(18.5, controls.target.x));
      controls.target.y = Math.max(0.8, Math.min(3.2, controls.target.y));
      controls.target.z = Math.max(-9.5, Math.min(11.5, controls.target.z));
      controls.update();

      camera.position.x = Math.max(-20.4, Math.min(20.4, camera.position.x));
      camera.position.y = Math.max(1.2, Math.min(6.75, camera.position.y));
      camera.position.z = Math.max(-10.4, Math.min(13.6, camera.position.z));

      // 6. Throttled Canvas Texture Updates (Task Board, Prompt Board, Completion Board, Monitors) ~1x/sec
      monitorSyncTimer += dt;
      if (monitorSyncTimer >= 0.9) {
        monitorSyncTimer = 0;
        const tCtx = taskCanvas.getContext('2d');
        if (tCtx) {
          paintTaskWallCanvas(tCtx, tasksRef.current);
          taskTex.needsUpdate = true;
        }
        const pCtx = promptCanvas.getContext('2d');
        if (pCtx) {
          paintPromptBoardCanvas(pCtx, projectRef.current, messagesRef.current);
          promptTex.needsUpdate = true;
        }
        const cCtx = completionCanvas.getContext('2d');
        if (cCtx) {
          paintCompletionBoardCanvas(cCtx, projectRef.current, tasksRef.current, agentsRef.current);
          completionTex.needsUpdate = true;
        }
        const gCtx = goalCanvas.getContext('2d');
        if (gCtx) {
          paintGoalAtriumCanvas(gCtx, projectRef.current, tasksRef.current, decisionsRef.current, agentsRef.current);
          goalTex.needsUpdate = true;
        }
        agentsRef.current.forEach((ag) => {
          const rt = agentMap.get(ag.id.toLowerCase());
          if (!rt || !rt.rig.root.visible) return;
          const mCtx = rt.monCanvas.getContext('2d');
          if (mCtx) {
            const linkedTask = tasksRef.current.find((t) => t.id === ag.task_id)?.title;
            paintMonitorCanvas(mCtx, ag, rt.cfg, linkedTask);
            rt.monTex.needsUpdate = true;
          }
        });
      }

      // 7. Nearby Interaction Hint (~4x/sec)
      hintTimer += dt;
      if (hintTimer >= 0.25) {
        hintTimer = 0;
        let hint = '';
        let bestD = 3.4;
        agentMap.forEach((rt) => {
          if (!rt.rig.root.visible) return;
          const d = Math.hypot(rt.x - p.x, rt.z - p.z);
          if (d < bestD) {
            bestD = d;
            hint = `Press [E] to inspect ${rt.id.toUpperCase()}`;
          }
        });
        if (!hint) {
          if (Math.hypot(-6.5 - p.x, 11.0 - p.z) < 3.6 || Math.hypot(-13.5 - p.x, -9.8 - p.z) < 3.6)
            hint = 'Press [E] to open Task Board';
          else if (Math.hypot(0 - p.x, -9.8 - p.z) < 3.6) hint = 'Press [E] to open Prompt Board';
          else if (Math.hypot(13.5 - p.x, -9.8 - p.z) < 3.6) hint = 'Press [E] to open Completion Board';
          else if (Math.hypot(0 - p.x, 11.0 - p.z) < 3.6) hint = 'Press [E] to open Goal Atrium';
          else if (Math.hypot(6.5 - p.x, 11.0 - p.z) < 3.6) hint = 'Press [E] to open Decision Podium';
          else if (Math.hypot(-19.5 - p.x, 0 - p.z) < 4.2) hint = 'Press [E] to open Memory Library';
        }
        setNearbyHint((prev) => (prev === hint ? prev : hint));
      }

      renderer.render(scene, camera);
    };

    rafId = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(rafId);
      ro.disconnect();
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('keyup', onKeyUp);
      renderer.domElement.removeEventListener('pointerdown', onPointerDown);
      renderer.domElement.removeEventListener('pointerup', onPointerUp);
      renderer.domElement.removeEventListener('webglcontextlost', handleContextLost);
      renderer.domElement.removeEventListener('webglcontextrestored', handleContextRestored);
      controls.dispose();
      agentMap.forEach((rt) => rt.rig.dispose());
      playerRig.dispose();
      disposables.forEach((d) => d.dispose());
      renderer.dispose();
    };
  }, [sceneKey]);

  const openDecisionsCount = decisions.filter((d) => d.status === 'open').length;
  const activeAgentCount = agents.filter(
    (a) => !a.paused && a.state !== 'idle' && a.state !== 'completed' && a.state !== 'done'
  ).length;

  return (
    <div
      className={`relative w-full bg-[#18130F] overflow-hidden border-2 border-[#5A4636] flex flex-col select-none shadow-2xl ${
        compactHeight ? 'h-[470px]' : 'h-full min-h-[540px]'
      }`}
    >
      {/* Minecraft Warm Studio Header Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-3 py-1.5 bg-[#261F19] border-b-2 border-[#5A4636] z-20 shrink-0">
        <div className="flex items-center space-x-2 min-w-0">
          <span className="w-2.5 h-2.5 bg-[#449635] border border-[#72D65E]" />
          <span className="text-xs font-bold text-[#F4EFE6] truncate">
            AgentCraft 3D Office — {activeProject?.name || 'Studio HQ'}
          </span>
          <span className="text-[10px] font-mono px-2 py-0.5 bg-[#14100D] border border-[#5A4636] text-[#2FA3A0]">
            {activeAgentCount} / {agents.length} Active
          </span>
        </div>

        {/* Station & Board Shortcuts */}
        <div className="flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={() => setInspectorMode({ kind: 'prompt_board' })}
            className="px-2 py-1 bg-[#332A22] hover:bg-[#44382D] border border-[#C9A227]/70 text-[10px] font-mono text-amber-200 flex items-center gap-1 cursor-pointer"
          >
            <Terminal className="w-3 h-3 text-amber-400" />
            <span>Prompt Board</span>
          </button>
          <button
            type="button"
            onClick={() => setInspectorMode({ kind: 'task_wall' })}
            className="px-2 py-1 bg-[#332A22] hover:bg-[#44382D] border border-[#6B5441] text-[10px] font-mono text-cyan-300 flex items-center gap-1 cursor-pointer"
          >
            <ListChecks className="w-3 h-3" />
            <span>Task Board ({tasks.length})</span>
          </button>
          <button
            type="button"
            onClick={() => setInspectorMode({ kind: 'completion_board' })}
            className="px-2 py-1 bg-[#1B2B22] hover:bg-[#233B2E] border border-emerald-600/70 text-[10px] font-mono text-emerald-300 flex items-center gap-1 cursor-pointer"
          >
            <CheckCircle2 className="w-3 h-3" />
            <span>Done ({tasks.filter((t) => t.status === 'done').length})</span>
          </button>
          <button
            type="button"
            onClick={() => setInspectorMode({ kind: 'goal_atrium' })}
            className="px-2 py-1 bg-[#332A22] hover:bg-[#44382D] border border-[#6B5441] text-[10px] font-mono text-sky-300 flex items-center gap-1 cursor-pointer"
          >
            <Target className="w-3 h-3" />
            <span className="hidden 2xl:inline">Atrium</span>
          </button>
          <button
            type="button"
            onClick={() => setInspectorMode({ kind: 'memory_library' })}
            className="px-2 py-1 bg-[#332A22] hover:bg-[#44382D] border border-[#6B5441] text-[10px] font-mono text-purple-300 flex items-center gap-1 cursor-pointer"
          >
            <BookOpen className="w-3 h-3" />
            <span className="hidden 2xl:inline">Memory</span>
          </button>
          <button
            type="button"
            onClick={() => setInspectorMode({ kind: 'decision_podium' })}
            className={`px-2 py-1 border text-[10px] font-mono flex items-center gap-1 cursor-pointer ${
              openDecisionsCount > 0
                ? 'bg-amber-600 text-black font-bold border-amber-300 animate-pulse'
                : 'bg-[#332A22] hover:bg-[#44382D] border-[#6B5441] text-slate-300'
            }`}
          >
            <AlertTriangle className="w-3 h-3" />
            <span>Podium ({openDecisionsCount})</span>
          </button>
        </div>

        {/* 3D Indoor Camera Presets & Controls */}
        <div className="flex items-center space-x-1 shrink-0">
          <div className="flex items-center bg-[#14100D] border border-[#5A4636] p-0.5 text-[10px]">
            {(
              [
                ['inside', 'Inside HQ'],
                ['exec', 'Exec'],
                ['devqa', 'Dev/QA'],
                ['atrium', 'Atrium'],
                ['infra', 'Servers'],
              ] as [CameraPreset, string][]
            ).map(([id, label]) => (
              <button
                key={id}
                type="button"
                onClick={() => setCameraMode(id)}
                className={`px-2 py-1 cursor-pointer ${
                  cameraMode === id ? 'bg-[#C9A227] text-black font-bold' : 'text-slate-300 hover:text-white'
                }`}
              >
                {label}
              </button>
            ))}
            <button
              type="button"
              onClick={() => setCameraMode('walk')}
              title="Walk inside the 3D office with WASD / Arrows"
              className={`px-2 py-1 flex items-center gap-1 cursor-pointer ${
                cameraMode === 'walk' ? 'bg-[#449635] text-white font-bold' : 'text-slate-300 hover:text-white'
              }`}
            >
              <User className="w-3 h-3" />
              <span>Walk</span>
            </button>
            <button
              type="button"
              onClick={() => setCameraMode('agent')}
              title="Follow selected agent"
              className={`px-2 py-1 flex items-center gap-1 cursor-pointer ${
                cameraMode === 'agent' ? 'bg-[#C9A227] text-black font-bold' : 'text-slate-300 hover:text-white'
              }`}
            >
              <Eye className="w-3 h-3" />
            </button>
          </div>

          <button
            type="button"
            onClick={() => setShowAll18((s) => !s)}
            className={`px-2 py-1 text-[10px] font-medium border flex items-center gap-1 cursor-pointer ${
              showAll18
                ? 'bg-[#332A22] border-[#C9A227] text-amber-200'
                : 'bg-[#14100D] border-[#5A4636] text-slate-300'
            }`}
          >
            <Users className="w-3 h-3" />
            <span>{showAll18 ? 'All 18' : 'Core 6'}</span>
          </button>

          <button
            type="button"
            onClick={() => setTimeOfDay((t) => (t === 'day' ? 'golden' : t === 'golden' ? 'night' : 'day'))}
            title="Switch Indoor Office Lighting"
            className="p-1.5 bg-[#332A22] border border-[#6B5441] text-amber-300 cursor-pointer"
          >
            {timeOfDay === 'night' ? <Moon className="w-3.5 h-3.5" /> : <Sun className="w-3.5 h-3.5" />}
          </button>

          {onToggleExpand && (
            <button
              type="button"
              onClick={onToggleExpand}
              title={expanded ? 'Compact 3D View' : 'Expand 3D View'}
              className="p-1.5 bg-[#332A22] border border-[#6B5441] text-slate-200 cursor-pointer"
            >
              {expanded ? <Minimize2 className="w-3.5 h-3.5" /> : <Maximize2 className="w-3.5 h-3.5" />}
            </button>
          )}
        </div>
      </div>

      {/* 3D WebGL Viewport with Error Boundary & Context-Loss Recovery */}
      <div className="relative flex-1 overflow-hidden">
        <SceneErrorBoundary onReset={() => setSceneKey((k) => k + 1)}>
          <div ref={containerRef} className="w-full h-full" />
        </SceneErrorBoundary>

        {contextLost && (
          <div className="absolute inset-0 bg-[#18130F]/95 flex flex-col items-center justify-center gap-3 z-30">
            <Compass className="w-8 h-8 text-amber-400 animate-spin" />
            <p className="text-xs font-mono text-amber-200">Restoring WebGL 3D Office Context...</p>
            <button
              type="button"
              onClick={() => {
                setContextLost(false);
                setSceneKey((k) => k + 1);
              }}
              className="px-3 py-1.5 bg-[#449635] border border-[#72D65E] text-white text-xs font-bold cursor-pointer"
            >
              Reload 3D Engine
            </button>
          </div>
        )}

        {/* Walk & Controls HUD */}
        <div className="absolute top-2.5 left-2.5 pointer-events-none flex flex-wrap items-center gap-2 z-10">
          <div className="px-2.5 py-1 bg-[#1B1510]/90 border border-[#5A4636] text-[10px] font-mono text-amber-200 shadow-lg">
            Drag to Look &bull; Scroll to Zoom &bull; <b>WASD / Click Floor</b> to Walk &bull; Click Agent/Monitor
          </div>
          {nearbyHint && (
            <div className="px-2.5 py-1 bg-[#2FA3A0]/95 border border-[#A5F3FC] text-[10px] font-mono font-bold text-black shadow-lg">
              {nearbyHint}
            </div>
          )}
        </div>

        {/* Bottom 18-Agent Quick Switcher + Selected Card */}
        <div className="absolute bottom-2 left-2.5 right-2.5 flex items-end justify-between gap-2 pointer-events-none z-10">
          <div className="flex gap-1 overflow-x-auto pb-0.5 pointer-events-auto max-w-[70%]">
            {visibleAgents.map((a) => {
              const selected = a.id === selectedAgentId;
              const dotCol = STATE_HEX[a.state] || '#94A3B8';
              return (
                <button
                  key={a.id}
                  type="button"
                  onClick={() => {
                    setSelectedAgentId(a.id);
                    onSelectAgent?.(a);
                  }}
                  className={`flex items-center space-x-1.5 px-2 py-1 text-[10px] whitespace-nowrap cursor-pointer border-2 transition ${
                    selected
                      ? 'bg-[#332A22] border-[#C9A227] text-amber-200 font-bold'
                      : 'bg-[#1B1510]/95 border-[#4B3A2C] text-[#D8CEBF] hover:border-[#8C6D4F]'
                  }`}
                >
                  <span className="w-2 h-2 inline-block shrink-0" style={{ backgroundColor: dotCol }} />
                  <span className="font-semibold">{a.name}</span>
                </button>
              );
            })}
          </div>

          {selectedAgent && (
            <div className="pointer-events-auto flex items-center space-x-2.5 px-3 py-1.5 bg-[#201914]/95 border-2 border-[#6B5441] shadow-xl max-w-sm">
              <div className="min-w-0">
                <div className="flex items-center space-x-1.5">
                  <span className="text-xs font-bold text-[#F4EFE6]">{selectedAgent.name}</span>
                  <span className="text-[9px] uppercase font-mono px-1.5 py-0.5 bg-[#14100D] border border-[#5A4636] text-cyan-300">
                    {selectedAgent.state}
                  </span>
                </div>
                <div className="text-[10px] text-[#C7B8A5] truncate max-w-[200px] mt-0.5">
                  {selectedAgent.activity || selectedAgent.title}
                </div>
              </div>
              <button
                type="button"
                onClick={() => setInspectorMode({ kind: 'agent', agentId: selectedAgent.id })}
                className="px-2 py-1 bg-[#C9A227] hover:bg-[#D9B43A] text-black text-[10px] font-bold cursor-pointer shrink-0"
              >
                Inspect
              </button>
              {onMentionAgent && (
                <button
                  type="button"
                  onClick={() => onMentionAgent(selectedAgent.name)}
                  title={`Ask ${selectedAgent.name}`}
                  className="p-1.5 bg-[#2FA3A0] hover:bg-[#38B7B4] text-black cursor-pointer shrink-0"
                >
                  <MessageSquare className="w-3 h-3" />
                </button>
              )}
              {selectedAgent.paused
                ? onResumeAgent && (
                    <button
                      type="button"
                      onClick={() => onResumeAgent(selectedAgent.id)}
                      className="p-1.5 bg-[#449635] text-white cursor-pointer shrink-0"
                    >
                      <Play className="w-3 h-3" />
                    </button>
                  )
                : onPauseAgent && (
                    <button
                      type="button"
                      onClick={() => onPauseAgent(selectedAgent.id)}
                      className="p-1.5 bg-[#332A22] border border-[#6B5441] text-slate-200 cursor-pointer shrink-0"
                    >
                      <Pause className="w-3 h-3" />
                    </button>
                  )}
            </div>
          )}
        </div>

        <AgentCraftOfficeOverlays
          mode={inspectorMode}
          onClose={() => setInspectorMode(null)}
          agents={agents}
          tasks={tasks}
          decisions={decisions}
          activeProject={activeProject}
          messages={messages}
          getRoleCfg={getRoleCfg}
          onMentionAgent={onMentionAgent}
          onPauseAgent={onPauseAgent}
          onResumeAgent={onResumeAgent}
          onAnswerDecision={onAnswerDecision}
        />
      </div>
    </div>
  );
};
