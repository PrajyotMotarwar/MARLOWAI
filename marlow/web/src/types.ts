export type AgentState =
  | 'idle'
  | 'thinking'
  | 'planning'
  | 'working'
  | 'researching'
  | 'reading'
  | 'editing'
  | 'running'
  | 'testing'
  | 'debugging'
  | 'reviewing'
  | 'waiting_user'
  | 'waiting_for_approval'
  | 'blocked'
  | 'celebrating'
  | 'completed'
  | 'done'
  | 'failed'
  | 'paused'
  | 'error';

export type DepartmentType =
  | 'Executive Management'
  | 'Research and Architecture'
  | 'Software Development'
  | 'Quality Assurance'
  | 'Security'
  | 'Infrastructure and Operations'
  | 'AI and Machine Learning'
  | 'Documentation';

export interface AgentActivityItem {
  ts: number;
  state: string;
  activity: string;
  file?: string | null;
  area?: string;
}

export interface Agent {
  id: string;
  name: string;
  department: DepartmentType;
  title: string;
  model: string;
  assigned_model: string;
  primary_model?: string;
  backup_1_model?: string;
  backup_2_model?: string;
  active_model?: string;
  active_provider?: string;
  fallback_level?: number; // 0: Primary, 1: Backup 1, 2: Backup 2, -1: Unavailable
  model_status?: 'primary_active' | 'backup_1_active' | 'backup_2_active' | 'all_unavailable' | 'idle' | string;
  latency_ms?: number;
  tokens_spent?: number;
  state: AgentState;
  activity: string;
  task_id?: string | null;
  current_file?: string | null;
  area?: string;
  office_pos?: number[];
  recent_activities?: AgentActivityItem[];
  tasks_completed?: number;
  paused: boolean;
  workstation_pos: [number, number, number];
  allowed_tools?: string[];
}

export interface AgentModelRoute {
  agent_id: string;
  agent_name: string;
  primary_model: string;
  backup_1_model: string;
  backup_2_model: string;
  active_model: string;
  active_provider: string;
  fallback_level: number;
  model_status: 'primary_active' | 'backup_1_active' | 'backup_2_active' | 'all_unavailable' | 'idle' | string;
  request_latency_ms: number;
  tokens_spent: number;
  total_calls: number;
  last_failure?: string | null;
}


export interface ProjectMemoryLibrary {
  project_id: string;
  project_name: string;
  instructions: string;
  memories: {
    id: string;
    topic: string;
    content: string;
    category: string;
    author: string;
    timestamp: number;
  }[];
  documents: Record<string, string>;
  department_notes: { department: string; note: string }[];
  conversations_count: number;
}

export interface DepartmentWorkflow {
  name: string;
  description: string;
  steps: string[];
}

export interface Department {
  type: DepartmentType;
  manager: string;
  members: string[];
  rooms: number[];
  workflow: DepartmentWorkflow;
  task_queue: string[];
  memory_notes_count: number;
}

export type TaskStatus = 'todo' | 'doing' | 'review' | 'done' | 'blocked' | 'cancelled';

export interface Task {
  id: string;
  title: string;
  description?: string;
  status: TaskStatus;
  assignee?: string;
  department?: DepartmentType;
  deps: string[];
  repo_id?: string;
  goal_id?: string;
  priority: number;
  branch?: string;
  worktree?: string;
  ci?: 'unknown' | 'running' | 'pass' | 'fail';
  summary?: string;
  created_at: number;
  updated_at?: number;
}

export interface DecisionAnswer {
  option?: string;
  text?: string;
  ts: number;
}

export interface Decision {
  id: string;
  agent_id: string;
  kind: 'question' | 'permission' | 'merge';
  question: string;
  options: string[];
  context?: string;
  status: 'open' | 'answered' | 'cancelled';
  answer?: DecisionAnswer;
  task_id?: string;
  created_at: number;
}

export interface Goal {
  id: string;
  title: string;
  description?: string;
  status: 'planning' | 'active' | 'done' | 'failed' | 'cancelled';
  tasks: string[];
  created_at: number;
}

export interface ModelTelemetry {
  display_name: string;
  provider: string;
  is_available: boolean;
  calls: number;
  tokens: number;
  cost_usd: number;
  last_error?: string | null;
}

export interface MetricsSummary {
  total_calls: number;
  total_tokens: number;
  total_cost_usd: number;
  models: Record<string, ModelTelemetry>;
}

export interface TerminalAction {
  id: string;
  label: string;
  desc: string;
}

export interface InteractiveObject {
  id: string;
  name: string;
  room: string;
  interaction_type: string;
  description: string;
  actions: TerminalAction[];
}

export interface OrganizationSnapshot {
  v: number;
  type: string;
  timestamp: number;
  payload: {
    agents: Agent[];
    departments: Department[];
    tasks: Task[];
    decisions: Decision[];
    goals: Goal[];
    interactive_objects: InteractiveObject[];
    metrics: MetricsSummary;
  };
}

export interface ChatMessage {
  id: string;
  sender_id: string;
  recipient_id: string;
  content: string;
  message_type: 'direct' | 'broadcast' | 'handover' | 'review_request' | 'directive';
  task_id?: string;
  timestamp: number;
}

export interface UserAccount {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: string;
  github_username?: string | null;
  github_profile_url?: string | null;
  github_avatar_url?: string | null;
  github_repo_url?: string | null;
  github_connected: boolean;
  github_bio?: string | null;
  github_public_repos?: number;
  created_at: number;
}

export interface GitHubRepoItem {
  id: number;
  name: string;
  full_name: string;
  html_url: string;
  clone_url: string;
  description: string;
  language: string;
  stargazers_count: number;
  forks_count: number;
  default_branch: string;
  updated_at: string;
  private: boolean;
}

export interface AuthResponse {
  status: string;
  token: string;
  user: UserAccount;
}

export type OperatingMode = 'supervised' | 'balanced' | 'autonomous';

export interface Project {
  id: string;
  user_id?: string | null;
  name: string;
  description: string;
  category: string;
  language: string;
  tech_stack: string;
  project_type: string;
  github_repo?: string | null;
  preferences?: string;
  operating_mode: OperatingMode;
  status: string;
  progress: number;
  path: string;
  branch: string;
  created_at: number;
  updated_at: number;
}

export interface Conversation {
  id: string;
  project_id: string;
  title: string;
  created_at: number;
  updated_at: number;
}

export interface ChatAttachment {
  name: string;
  type: 'file' | 'code' | 'image';
  content: string;
}

export interface ProjectChatMessage {
  id: string;
  conversation_id: string;
  project_id: string;
  sender_id: string;
  sender_name: string;
  department?: string | null;
  assigned_model?: string | null;
  recipient_id: string;
  category:
    | 'information'
    | 'question'
    | 'progress_update'
    | 'bug_report'
    | 'approval_request'
    | 'critical_alert'
    | 'completed_task'
    | 'user_message';
  content: string;
  related_task_id?: string | null;
  decision_id?: string | null;
  attachments?: ChatAttachment[];
  created_at: number;
}

export interface AgentCheckpoint {
  id: string;
  task_id: string;
  agent_id: string;
  iteration: number;
  status: string;
  error_log?: string | null;
  updated_at: number;
}

export interface ProjectWorkspace {
  project: Project;
  conversations: Conversation[];
  messages: ProjectChatMessage[];
  tasks: Task[];
  decisions: Decision[];
  files: string[];
  checkpoints: AgentCheckpoint[];
}

export interface SystemSettingsStatus {
  gemini_configured: boolean;
  hf_configured: boolean;
  github_oauth_configured: boolean;
  google_oauth_configured: boolean;
  git_isolate_worktrees: boolean;
  require_human_merge_approval: boolean;
  allow_unrestricted_bash: boolean;
}
