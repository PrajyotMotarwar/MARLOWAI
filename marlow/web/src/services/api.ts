import {
  Agent,
  AuthResponse,
  ChatAttachment,
  Conversation,
  Decision,
  GitHubRepoItem,
  Goal,
  MetricsSummary,
  OrganizationSnapshot,
  Project,
  ProjectChatMessage,
  ProjectMemoryLibrary,
  ProjectWorkspace,
  SystemSettingsStatus,
  Task,
  UserAccount,
} from '../types';

const AUTH_TOKEN_KEY = 'marlow_auth_token';

export const tokenStorage = {
  get(): string | null {
    return localStorage.getItem(AUTH_TOKEN_KEY);
  },
  set(token: string): void {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
  },
  clear(): void {
    localStorage.removeItem(AUTH_TOKEN_KEY);
  },
};

function authHeaders(json: boolean = true): Record<string, string> {
  const headers: Record<string, string> = {};
  if (json) headers['Content-Type'] = 'application/json';
  const token = tokenStorage.get();
  if (token) headers['Authorization'] = `Bearer ${token}`;
  return headers;
}

async function parseErrorDetail(res: Response, fallback: string): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body?.detail === 'string') return body.detail;
  } catch {
    // ignore JSON parse issues
  }
  return fallback;
}

const API_BASE = import.meta.env.VITE_API_BASE_URL ||
  (window.location.origin.includes('5173')
    ? 'http://127.0.0.1:8000'
    : 'https://marlowai.onrender.com');
    
export const api = {
  async getSnapshot(): Promise<OrganizationSnapshot> {
    const res = await fetch(`${API_BASE}/api/snapshot`);
    if (!res.ok) throw new Error(`Failed to fetch snapshot: ${res.statusText}`);
    return res.json();
  },

  async getAgents(): Promise<Agent[]> {
    const res = await fetch(`${API_BASE}/api/agents`);
    if (!res.ok) throw new Error('Failed to fetch agents');
    return res.json();
  },

  async reassignModel(agentId: string, model: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/agents/${agentId}/model`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model }),
    });
    if (!res.ok) throw new Error('Failed to reassign model');
    return res.json();
  },

  async pauseAgent(agentId: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/agents/${agentId}/pause`, { method: 'POST' });
    if (!res.ok) throw new Error('Failed to pause agent');
    return res.json();
  },

  async resumeAgent(agentId: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/agents/${agentId}/resume`, { method: 'POST' });
    if (!res.ok) throw new Error('Failed to resume agent');
    return res.json();
  },

  async getModelRoutes(): Promise<Record<string, any>> {
    const res = await fetch(`${API_BASE}/api/models/routes`);
    if (!res.ok) throw new Error('Failed to fetch model routes');
    return res.json();
  },

  async recoverAgentRoute(agentId: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/models/routes/${agentId}/recover`, { method: 'POST' });
    if (!res.ok) throw new Error('Failed to recover agent route');
    return res.json();
  },

  async recoverAllRoutes(): Promise<any> {
    const res = await fetch(`${API_BASE}/api/models/recover-all`, { method: 'POST' });
    if (!res.ok) throw new Error('Failed to recover all routes');
    return res.json();
  },

  async getTasks(): Promise<Task[]> {
    const res = await fetch(`${API_BASE}/api/tasks`);
    if (!res.ok) throw new Error('Failed to fetch tasks');
    return res.json();
  },

  async createTask(task: Partial<Task>): Promise<Task> {
    const res = await fetch(`${API_BASE}/api/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(task),
    });
    if (!res.ok) throw new Error('Failed to create task');
    return res.json();
  },

  async getGoals(): Promise<Goal[]> {
    const res = await fetch(`${API_BASE}/api/goals`);
    if (!res.ok) throw new Error('Failed to fetch goals');
    return res.json();
  },

  async createGoal(title: string, prompt?: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/goals`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, prompt }),
    });
    if (!res.ok) throw new Error('Failed to create goal');
    return res.json();
  },

  async getDecisions(): Promise<Decision[]> {
    const res = await fetch(`${API_BASE}/api/decisions`);
    if (!res.ok) throw new Error('Failed to fetch decisions');
    return res.json();
  },

  async answerDecision(decisionId: string, option?: string, text?: string): Promise<Decision> {
    const res = await fetch(`${API_BASE}/api/decisions/${decisionId}/answer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ option, text }),
    });
    if (!res.ok) throw new Error('Failed to answer decision');
    return res.json();
  },

  async getAnalytics(): Promise<MetricsSummary> {
    const res = await fetch(`${API_BASE}/api/analytics`);
    if (!res.ok) throw new Error('Failed to fetch analytics');
    return res.json();
  },

  async executeInteractiveAction(objectId: string, actionId: string, params: Record<string, any> = {}): Promise<any> {
    const res = await fetch(`${API_BASE}/api/interactive/${objectId}/action`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action_id: actionId, params }),
    });
    if (!res.ok) throw new Error('Failed to execute terminal action');
    return res.json();
  },

  async registerAccount(payload: {
    username: string;
    email: string;
    password: string;
    full_name: string;
    github_link?: string;
  }): Promise<AuthResponse> {
    const res = await fetch(`${API_BASE}/api/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Account creation failed'));
    }
    const data: AuthResponse = await res.json();
    tokenStorage.set(data.token);
    return data;
  },

  async loginAccount(identifier: string, password: string, rememberMe: boolean = true): Promise<AuthResponse> {
    const res = await fetch(`${API_BASE}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ identifier, password, remember_me: rememberMe }),
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Sign in failed'));
    }
    const data: AuthResponse = await res.json();
    tokenStorage.set(data.token);
    return data;
  },

  async forgotPassword(email: string): Promise<{ status: string; recovery_token: string; expires_in_minutes: number }> {
    const res = await fetch(`${API_BASE}/api/auth/forgot-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to issue recovery token'));
    return res.json();
  },

  async resetPassword(email: string, recoveryToken: string, newPassword: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/auth/reset-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, recovery_token: recoveryToken, new_password: newPassword }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to reset password'));
    return res.json();
  },

  async updateProfile(fullName: string, role: string): Promise<UserAccount> {
    const res = await fetch(`${API_BASE}/api/auth/profile`, {
      method: 'PATCH',
      headers: authHeaders(true),
      body: JSON.stringify({ full_name: fullName, role }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to update profile'));
    const data = await res.json();
    return data.user;
  },

  async getGoogleOAuthStatus(): Promise<{ oauth_configured: boolean; redirect_uri: string }> {
    const res = await fetch(`${API_BASE}/api/auth/google/status`);
    if (!res.ok) return { oauth_configured: false, redirect_uri: '' };
    return res.json();
  },

  async getCurrentUser(token?: string): Promise<UserAccount> {
    const activeToken = token || tokenStorage.get();
    if (!activeToken) throw new Error('No session token');
    const res = await fetch(`${API_BASE}/api/auth/me`, {
      headers: { Authorization: `Bearer ${activeToken}` },
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Session expired'));
    }
    const data = await res.json();
    return data.user;
  },

  async linkGithubAccount(githubLink: string): Promise<{ user: UserAccount; verified_via_api: boolean }> {
    const activeToken = tokenStorage.get();
    if (!activeToken) throw new Error('Please sign in first before linking a GitHub account.');
    const res = await fetch(`${API_BASE}/api/auth/github/link`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${activeToken}`,
      },
      body: JSON.stringify({ github_link: githubLink }),
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Failed to link GitHub account'));
    }
    return res.json();
  },

  async unlinkGithubAccount(): Promise<{ user: UserAccount }> {
    const activeToken = tokenStorage.get();
    if (!activeToken) throw new Error('Not signed in.');
    const res = await fetch(`${API_BASE}/api/auth/github/unlink`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${activeToken}` },
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Failed to disconnect GitHub account'));
    }
    return res.json();
  },

  async getGithubOAuthStatus(): Promise<{ oauth_configured: boolean; redirect_uri: string }> {
    const res = await fetch(`${API_BASE}/api/auth/github/status`);
    if (!res.ok) return { oauth_configured: false, redirect_uri: '' };
    return res.json();
  },

  getGithubOAuthUrl(): string {
    return `${API_BASE}/api/auth/github/oauth`;
  },

  async getGithubRepos(): Promise<{ username: string; repos: GitHubRepoItem[]; source: string }> {
    const res = await fetch(`${API_BASE}/api/auth/github/repos`, {
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to fetch GitHub repositories'));
    return res.json();
  },

  async importGithubRepo(payload: {
    repo_url: string;
    name?: string;
    description?: string;
    language?: string;
    operating_mode?: string;
  }): Promise<{
    project: Project;
    default_conversation_id: string;
    files_pulled: number;
    cloned: boolean;
    reused?: boolean;
  }> {
    const res = await fetch(`${API_BASE}/api/projects/import-github`, {
      method: 'POST',
      headers: authHeaders(true),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to pull repository from GitHub'));
    return res.json();
  },

  async listProjects(): Promise<Project[]> {
    const res = await fetch(`${API_BASE}/api/projects`, { headers: authHeaders(false) });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to fetch projects'));
    return res.json();
  },

  async createProject(payload: {
    name: string;
    description: string;
    category?: string;
    language?: string;
    tech_stack?: string;
    project_type?: string;
    github_repo?: string;
    preferences?: string;
    operating_mode?: string;
  }): Promise<{ project: Project; default_conversation_id: string }> {
    const res = await fetch(`${API_BASE}/api/projects`, {
      method: 'POST',
      headers: authHeaders(true),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to create project'));
    return res.json();
  },

  async getProjectWorkspace(projectId: string): Promise<ProjectWorkspace> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}`, {
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load workspace'));
    return res.json();
  },

  async getProjectMemory(projectId: string): Promise<ProjectMemoryLibrary> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/memory`, {
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load project memory'));
    return res.json();
  },

  async updateProject(projectId: string, updates: Partial<Project>): Promise<Project> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}`, {
      method: 'PATCH',
      headers: authHeaders(true),
      body: JSON.stringify(updates),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to update project'));
    const data = await res.json();
    return data.project;
  },

  async deleteProject(projectId: string): Promise<{ status: string; deleted_project_id: string }> {
    const res = await fetch(`${API_BASE}/api/projects/${encodeURIComponent(projectId)}`, {
      method: 'DELETE',
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to delete project'));
    return res.json();
  },

  async readProjectFile(projectId: string, filePath: string): Promise<{ file: string; content: string }> {
    const res = await fetch(
      `${API_BASE}/api/projects/${projectId}/files?path=${encodeURIComponent(filePath)}`,
      { headers: authHeaders(false) }
    );
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to read file'));
    return res.json();
  },

  getProjectPreviewUrl(projectId: string, filePath: string = 'src/static/index.html'): string {
    const tok = tokenStorage.get() || '';
    const cleanPath = filePath.replace(/^\/+/, '');
    return `${API_BASE}/api/projects/${projectId}/preview/${cleanPath}?token=${encodeURIComponent(tok)}`;
  },

  async pauseProject(projectId: string): Promise<Project> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/pause`, {
      method: 'POST',
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to pause project'));
    const data = await res.json();
    return data.project;
  },

  async resumeProject(projectId: string): Promise<Project> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/resume`, {
      method: 'POST',
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to resume project'));
    const data = await res.json();
    return data.project;
  },

  async runRepairLoop(projectId: string): Promise<any> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/loop/repair`, {
      method: 'POST',
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Repair loop failed'));
    return res.json();
  },

  async createConversation(projectId: string, title: string): Promise<Conversation> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/conversations`, {
      method: 'POST',
      headers: authHeaders(true),
      body: JSON.stringify({ title }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to create chat'));
    return res.json();
  },

  async renameConversation(projectId: string, conversationId: string, title: string): Promise<Conversation> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/conversations/${conversationId}`, {
      method: 'PATCH',
      headers: authHeaders(true),
      body: JSON.stringify({ title }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to rename chat'));
    return res.json();
  },

  async deleteConversation(projectId: string, conversationId: string): Promise<void> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/conversations/${conversationId}`, {
      method: 'DELETE',
      headers: authHeaders(false),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to delete chat'));
  },

  async sendProjectChat(
    projectId: string,
    conversationId: string,
    content: string,
    attachments: ChatAttachment[] = [],
    executeBuild: boolean = false
  ): Promise<{ user_message: ProjectChatMessage; agent_replies: ProjectChatMessage[] }> {
    const res = await fetch(`${API_BASE}/api/projects/${projectId}/chat`, {
      method: 'POST',
      headers: authHeaders(true),
      body: JSON.stringify({
        conversation_id: conversationId,
        content,
        attachments,
        execute_build: executeBuild,
      }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Chat message failed'));
    return res.json();
  },

  async getSettingsStatus(): Promise<SystemSettingsStatus> {
    const res = await fetch(`${API_BASE}/api/settings/status`);
    if (!res.ok) {
      return {
        gemini_configured: false,
        hf_configured: false,
        github_oauth_configured: false,
        google_oauth_configured: false,
        git_isolate_worktrees: true,
        require_human_merge_approval: true,
        allow_unrestricted_bash: false,
      };
    }
    return res.json();
  },
};

type Listener = (payload: any) => void;

class RealtimeHub {
  private ws: WebSocket | null = null;
  private listeners: Map<string, Set<Listener>> = new Map();
  private isConnected: boolean = false;
  private statusListeners: Set<(connected: boolean) => void> = new Set();
  private reconnectTimer: number | null = null;

  connect() {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }
    if (this.reconnectTimer !== null) {
      window.clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    const wsUrl = window.location.origin.includes('5173')
      ? 'ws://127.0.0.1:8000/ws'
      : `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws`;

    try {
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        this.isConnected = true;
        this.notifyStatus(true);
        this.send('hello', { client: 'React_Dashboard', version: '1.0.0' });
        this.send('snapshot.request', {});
      };

      this.ws.onclose = () => {
        this.isConnected = false;
        this.ws = null;
        this.notifyStatus(false);
        if (this.reconnectTimer === null) {
          this.reconnectTimer = window.setTimeout(() => {
            this.reconnectTimer = null;
            this.connect();
          }, 2000);
        }
      };

      this.ws.onerror = () => {
        this.isConnected = false;
        this.notifyStatus(false);
      };

      this.ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          const type = msg.type;
          const payload = msg.payload || msg;
          this.dispatch(type, payload);
          this.dispatch('*', msg);
        } catch (err) {
          console.warn('Error parsing WS message:', err);
        }
      };
    } catch (err) {
      console.warn('WS connection failed, retrying in 2s...', err);
      if (this.reconnectTimer === null) {
        this.reconnectTimer = window.setTimeout(() => {
          this.reconnectTimer = null;
          this.connect();
        }, 2000);
      }
    }
  }

  on(event: string, callback: Listener) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event)!.add(callback);
    return () => this.off(event, callback);
  }

  off(event: string, callback: Listener) {
    this.listeners.get(event)?.delete(callback);
  }

  onStatusChange(callback: (connected: boolean) => void) {
    this.statusListeners.add(callback);
    callback(this.isConnected);
    return () => this.statusListeners.delete(callback);
  }

  private notifyStatus(connected: boolean) {
    this.statusListeners.forEach((cb) => cb(connected));
  }

  private dispatch(event: string, payload: any) {
    this.listeners.get(event)?.forEach((cb) => {
      try {
        cb(payload);
      } catch (err) {
        console.error(`Error in WS event listener for ${event}:`, err);
      }
    });
  }

  send(type: string, payload: any = {}) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ v: 1, type, payload }));
    }
  }
}

export const hub = new RealtimeHub();
