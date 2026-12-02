import React, { useCallback, useEffect, useState } from 'react';
import { HelpCircle, Terminal } from 'lucide-react';
import { Navbar } from './components/Navbar';
import { Sidebar, TabId } from './components/Sidebar';
import { DashboardView } from './components/DashboardView';
import { NewProjectView } from './components/NewProjectView';
import { MyProjectsView } from './components/MyProjectsView';
import { ProjectTabId, ProjectWorkspaceView } from './components/ProjectWorkspaceView';
import { MarlowChatView } from './components/MarlowChatView';
import { AgentCraftWorld3D, SpeechBubbleEvent } from './components/AgentCraftWorld3D';
import { AgentManagementView } from './components/AgentManagementView';
import { DepartmentsView } from './components/DepartmentsView';
import { TaskBoardView } from './components/TaskBoardView';
import { SystemMonitoringView } from './components/SystemMonitoringView';
import { SettingsSubTab, SettingsView } from './components/SettingsView';
import { DecisionModal } from './components/DecisionModal';
import { AccountProfileView } from './components/AccountProfileView';
import { AuthPage } from './components/AuthPage';
import { api, hub, tokenStorage } from './services/api';
import {
  Agent,
  ChatMessage,
  Decision,
  Department,
  GitHubRepoItem,
  MetricsSummary,
  Project,
  ProjectWorkspace,
  Task,
  UserAccount,
} from './types';

export const App: React.FC = () => {
  const [user, setUser] = useState<UserAccount | null>(null);
  const [authChecking, setAuthChecking] = useState<boolean>(true);
  const [currentTab, setCurrentTab] = useState<TabId>('dashboard');
  const [workspaceInitialTab, setWorkspaceInitialTab] = useState<ProjectTabId>('chat');
  const [settingsSubTab, setSettingsSubTab] = useState<SettingsSubTab>('profile');
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(false);
  const [theme, setTheme] = useState<'dark' | 'light'>(() =>
    localStorage.getItem('marlow_theme') === 'light' ? 'light' : 'dark'
  );

  // Realtime Backend Organization State
  const [connected, setConnected] = useState<boolean>(false);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [metrics, setMetrics] = useState<MetricsSummary | undefined>();
  const [globalMessages, setGlobalMessages] = useState<ChatMessage[]>([]);
  const [speechBubbles, setSpeechBubbles] = useState<Record<string, SpeechBubbleEvent>>({});
  const [autoBuildingProjectId, setAutoBuildingProjectId] = useState<string | null>(null);
  const [showDecisionModal, setShowDecisionModal] = useState<boolean>(false);

  // User-Isolated Projects State + Pulled GitHub Repos
  const [projects, setProjects] = useState<Project[]>([]);
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [activeWorkspace, setActiveWorkspace] = useState<ProjectWorkspace | null>(null);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [githubRepos, setGithubRepos] = useState<GitHubRepoItem[]>([]);
  const [githubReposLoading, setGithubReposLoading] = useState<boolean>(false);
  const [importingRepoUrl, setImportingRepoUrl] = useState<string | null>(null);
  const [githubSyncNotice, setGithubSyncNotice] = useState<string | null>(null);

  const loadWorkspace = useCallback(async (projectId: string) => {
    try {
      const ws = await api.getProjectWorkspace(projectId);
      setActiveWorkspace(ws);
      setActiveProjectId(projectId);
      setActiveConversationId((prev) =>
        prev && ws.conversations.some((c) => c.id === prev)
          ? prev
          : ws.conversations[0]?.id || null
      );
    } catch (err) {
      console.warn('Workspace load failed:', err);
    }
  }, []);

  const refreshUserProjects = useCallback(
    async (preferredProjectId?: string) => {
      try {
        const list = await api.listProjects();
        setProjects(list);
        const targetId = preferredProjectId || activeProjectId || list[0]?.id || null;
        if (targetId) {
          await loadWorkspace(targetId);
        } else {
          setActiveWorkspace(null);
          setActiveProjectId(null);
        }
      } catch (err) {
        console.warn('Could not load user projects:', err);
      }
    },
    [activeProjectId, loadWorkspace]
  );

  const refreshGithubRepos = useCallback(async () => {
    setGithubReposLoading(true);
    try {
      const res = await api.getGithubRepos();
      setGithubRepos(res.repos || []);
    } catch (err) {
      console.warn('Could not fetch GitHub repositories:', err);
    } finally {
      setGithubReposLoading(false);
    }
  }, []);

  const handleImportGithubRepo = useCallback(
    async (payload: {
      repo_url: string;
      name?: string;
      description?: string;
      language?: string;
      operating_mode?: string;
    }) => {
      setImportingRepoUrl(payload.repo_url);
      setGithubSyncNotice(null);
      try {
        const res = await api.importGithubRepo(payload);
        await refreshUserProjects(res.project.id);
        setActiveConversationId(res.default_conversation_id || null);
        setWorkspaceInitialTab('chat');
        setCurrentTab('workspace');
        setGithubSyncNotice(
          `Pulled ${res.project.name} (${res.files_pulled} files) from GitHub!`
        );
        setTimeout(() => setGithubSyncNotice(null), 5000);
      } catch (err: any) {
        setGithubSyncNotice(err?.message || 'Failed to pull GitHub repository.');
        throw err;
      } finally {
        setImportingRepoUrl(null);
      }
    },
    [refreshUserProjects]
  );

  // Check session on startup
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const oauthToken = params.get('auth_token');
    if (oauthToken) {
      tokenStorage.set(oauthToken);
      window.history.replaceState({}, '', window.location.pathname);
    }

    const token = oauthToken || tokenStorage.get();
    if (!token) {
      setAuthChecking(false);
      return;
    }

    api
      .getCurrentUser(token)
      .then((account) => setUser(account))
      .catch(() => {
        tokenStorage.clear();
        setUser(null);
      })
      .finally(() => setAuthChecking(false));
  }, []);

  // Load org snapshot, WebSocket, user projects & pulled GitHub repositories once authenticated
  useEffect(() => {
    if (!user) return;

    (async () => {
      await refreshUserProjects();
      if (user.github_connected) {
        await refreshGithubRepos();
        // If user attached a specific repository URL on signup/profile, auto-pull it once into workspaces
        const linkedRepo = user.github_repo_url;
        if (linkedRepo && !localStorage.getItem(`marlow_auto_pulled_${user.id}_${linkedRepo}`)) {
          localStorage.setItem(`marlow_auto_pulled_${user.id}_${linkedRepo}`, '1');
          try {
            const imported = await api.importGithubRepo({ repo_url: linkedRepo });
            await refreshUserProjects(imported.project.id);
          } catch (err) {
            console.warn('Auto-pull linked signup repo skipped:', err);
          }
        }
      }
    })();

    api
      .getSnapshot()
      .then((data) => {
        const p = data.payload;
        setAgents(p.agents || []);
        setDepartments(p.departments || []);
        setTasks(p.tasks || []);
        setDecisions(p.decisions || []);
        setMetrics(p.metrics);
      })
      .catch(() => {});

    hub.connect();
    const unsubStatus = hub.onStatusChange(setConnected);

    const unsubSnapshot = hub.on('snapshot', (p: any) => {
      if (p.agents) setAgents(p.agents);
      if (p.departments) setDepartments(p.departments);
      if (p.tasks) setTasks(p.tasks);
      if (p.decisions) setDecisions(p.decisions);
      if (p.metrics) setMetrics(p.metrics);
    });

    const handleAgentPayload = (payload: any) => {
      const aid = payload?.agent_id ? String(payload.agent_id).toLowerCase() : null;
      if (!aid) return;
      setAgents((prev) =>
        prev.map((a) =>
          a.id === aid
            ? {
                ...a,
                state: payload.state || a.state,
                activity: payload.activity || a.activity,
                task_id: payload.task_id !== undefined ? payload.task_id : a.task_id,
                current_file: payload.current_file !== undefined ? payload.current_file : a.current_file,
                area: payload.area || a.area,
                office_pos: payload.office_pos || a.office_pos,
                recent_activities: payload.recent_activities || a.recent_activities,
                paused: payload.paused !== undefined ? payload.paused : a.paused,
              }
            : a
        )
      );
    };

    const unsubAgentState = hub.on('agent.state', handleAgentPayload);
    const unsubAgentStateChanged = hub.on('agent_state_changed', handleAgentPayload);
    const unsubAgentActivity = hub.on('agent_activity_updated', handleAgentPayload);
    const unsubAgentPos = hub.on('agent_position_changed', (p: any) => {
      const aid = p?.agent_id ? String(p.agent_id).toLowerCase() : null;
      if (!aid) return;
      setAgents((prev) =>
        prev.map((a) =>
          a.id === aid
            ? {
                ...a,
                area: p.area || a.area,
                office_pos: p.x !== undefined && p.z !== undefined ? [p.x, p.y || 0, p.z] : a.office_pos,
              }
            : a
        )
      );
    });

    const unsubModelChanged = hub.on('agent.model_changed', (payload: any) => {
      const aid = payload.agent_id;
      const model = payload.model || payload.new_model;
      if (aid && model) {
        setAgents((prev) =>
          prev.map((a) => (a.id === aid ? { ...a, model, assigned_model: model } : a))
        );
      }
    });

    const handleTaskPayload = (taskData: any) => {
      const task: Task = taskData.task || taskData;
      if (!task || !task.id) return;
      const upsert = (arr: Task[]) => {
        const idx = arr.findIndex((t) => t.id === task.id);
        if (idx >= 0) {
          const next = [...arr];
          next[idx] = task;
          return next;
        }
        return [...arr, task];
      };
      setTasks(upsert);
      setActiveWorkspace((prev) =>
        prev && (!task.repo_id || task.repo_id === prev.project.id)
          ? { ...prev, tasks: upsert(prev.tasks) }
          : prev
      );
    };

    const unsubTask = hub.on('task.upsert', handleTaskPayload);
    const unsubTaskCreated = hub.on('task_created', handleTaskPayload);
    const unsubTaskUpdated = hub.on('task_updated', handleTaskPayload);
    const unsubTaskCompleted = hub.on('task_completed', handleTaskPayload);

    const handleDecisionPayload = (decData: any) => {
      const dec: Decision = decData.decision || decData;
      if (!dec || !dec.id) return;
      const upsert = (arr: Decision[]) => {
        const idx = arr.findIndex((d) => d.id === dec.id);
        if (idx >= 0) {
          const next = [...arr];
          next[idx] = dec;
          return next;
        }
        return [...arr, dec];
      };
      setDecisions(upsert);
      setActiveWorkspace((prev) => (prev ? { ...prev, decisions: upsert(prev.decisions) } : prev));
    };

    const unsubDecision = hub.on('decision.upsert', handleDecisionPayload);
    const unsubDecisionRequested = hub.on('decision_requested', handleDecisionPayload);
    const unsubProjectProgress = hub.on('project_progress_updated', (p: any) => {
      if (!p || !p.project_id) return;
      setProjects((prev) =>
        prev.map((proj) =>
          proj.id === p.project_id
            ? { ...proj, status: p.status || proj.status, progress: p.progress ?? proj.progress }
            : proj
        )
      );
      setActiveWorkspace((prev) =>
        prev && prev.project.id === p.project_id
          ? {
              ...prev,
              project: {
                ...prev.project,
                status: p.status || prev.project.status,
                progress: p.progress ?? prev.project.progress,
              },
            }
          : prev
      );
    });

    const unsubGlobalChat = hub.on('chat.message', (m: any) => {
      if (!m || !m.content) return;
      setGlobalMessages((prev) => [
        {
          id: m.id || `evt-${Date.now()}`,
          sender_id: m.sender_id || 'marlow',
          recipient_id: m.recipient_id || 'all',
          content: m.content,
          message_type: 'direct',
          timestamp: m.created_at || Date.now(),
        },
        ...prev.slice(0, 49),
      ]);

      // Live append project chat message into active workspace if it belongs to the active project
      if (m.project_id && m.id && m.conversation_id) {
        setActiveWorkspace((prev) => {
          if (!prev || prev.project.id !== m.project_id) return prev;
          if (prev.messages.some((existing) => existing.id === m.id)) return prev;
          return { ...prev, messages: [...prev.messages, m] };
        });
      }

      // Sync speech bubble if sender is one of the studio agents (and not user)
      if (m.sender_id && m.category !== 'user_message' && m.sender_id !== user.id) {
        const clean = String(m.content)
          .replace(/```[\s\S]*?```/g, '')
          .replace(/[#*_`>]+/g, '')
          .replace(/\s+/g, ' ')
          .trim();
        if (clean) {
          const shortText = clean.length > 120 ? `${clean.slice(0, 119)}…` : clean;
          const duration = Math.min(10500, Math.max(5000, 3500 + shortText.length * 55));
          const aid = String(m.sender_id).toLowerCase();
          setSpeechBubbles((prev) => ({
            ...prev,
            [aid]: {
              agentId: aid,
              agentName: m.sender_name || aid,
              text: shortText,
              ts: Date.now(),
              expiresAt: Date.now() + duration,
            },
          }));
        }
      }
    });

    const handleAgentSay = (p: any) => {
      if (!p || !p.agent_id || !p.text) return;
      const aid = String(p.agent_id).toLowerCase();
      const text = String(p.text).trim();
      if (!text) return;
      const duration = Math.min(10500, Math.max(5200, 3800 + text.length * 60));
      setSpeechBubbles((prev) => ({
        ...prev,
        [aid]: {
          agentId: aid,
          agentName: p.agent_name || aid,
          text,
          to: p.to,
          ts: p.ts || Date.now(),
          expiresAt: Date.now() + duration,
        },
      }));
    };

    const unsubAgentSay = hub.on('agent.say', handleAgentSay);
    const unsubAgentMessage = hub.on('agent_message', handleAgentSay);

    return () => {
      unsubStatus();
      unsubSnapshot();
      unsubAgentState();
      unsubAgentStateChanged();
      unsubAgentActivity();
      unsubAgentPos();
      unsubModelChanged();
      unsubTask();
      unsubTaskCreated();
      unsubTaskUpdated();
      unsubTaskCompleted();
      unsubDecision();
      unsubDecisionRequested();
      unsubProjectProgress();
      unsubGlobalChat();
      unsubAgentSay();
      unsubAgentMessage();
    };
  }, [user]);

  const handleToggleTheme = () => {
    setTheme((prev) => {
      const next = prev === 'dark' ? 'light' : 'dark';
      localStorage.setItem('marlow_theme', next);
      return next;
    });
  };

  const handleLogout = () => {
    tokenStorage.clear();
    setUser(null);
    setProjects([]);
    setActiveWorkspace(null);
    setActiveProjectId(null);
    setCurrentTab('dashboard');
  };

  const handleOpenProject = async (projectId: string, targetTab: ProjectTabId = 'chat') => {
    setWorkspaceInitialTab(targetTab);
    await loadWorkspace(projectId);
    setCurrentTab('workspace');
  };

  const handleDeleteProject = async (projectId: string) => {
    await api.deleteProject(projectId);
    const remaining = projects.filter((p) => p.id !== projectId);
    setProjects(remaining);
    if (activeProjectId === projectId) {
      setActiveWorkspace(null);
      setActiveProjectId(remaining[0]?.id || null);
      setActiveConversationId(null);
      setCurrentTab('dashboard');
    }
  };

  const handleReassignModel = async (agentId: string, model: string) => {
    await api.reassignModel(agentId, model);
    setAgents((prev) =>
      prev.map((a) => (a.id === agentId ? { ...a, model, assigned_model: model } : a))
    );
  };

  const handlePauseAgent = async (agentId: string) => {
    await api.pauseAgent(agentId);
    setAgents((prev) => prev.map((a) => (a.id === agentId ? { ...a, paused: true } : a)));
  };

  const handleResumeAgent = async (agentId: string) => {
    await api.resumeAgent(agentId);
    setAgents((prev) => prev.map((a) => (a.id === agentId ? { ...a, paused: false } : a)));
  };

  const handleAnswerDecision = async (decisionId: string, option: string, text?: string) => {
    const answered = await api.answerDecision(decisionId, option, text);
    setDecisions((prev) => prev.map((d) => (d.id === decisionId ? answered : d)));
    if (activeWorkspace) {
      setActiveWorkspace((prev) =>
        prev
          ? { ...prev, decisions: prev.decisions.map((d) => (d.id === decisionId ? answered : d)) }
          : prev
      );
    }
  };

  const handleResetMetrics = async () => {
    await api.executeInteractiveAction('analytics_monitor', 'reset_metrics');
    const updated = await api.getAnalytics();
    setMetrics(updated);
  };

  if (authChecking) {
    return (
      <div className="mc-gui min-h-screen bg-[#18130F] text-[#F4EFE6] flex items-center justify-center text-sm font-mono">
        Loading MARLOW AI Minecraft Studio...
      </div>
    );
  }

  // Mandatory Authentication Gate (Sec. 19 & 29)
  if (!user) {
    return (
      <AuthPage
        initialMode="signin"
        onAuthenticated={(loggedInUser) => {
          setUser(loggedInUser);
          setCurrentTab('dashboard');
        }}
      />
    );
  }

  // Compulsory GitHub Connection Gate (User Policy)
  if (!user.github_connected) {
    return (
      <div className="mc-gui min-h-screen bg-[#18130F] text-[#F4EFE6] flex items-center justify-center p-6">
        <div className="w-full max-w-2xl space-y-4">
          <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-xs text-amber-200 text-center font-medium">
            GitHub connection is compulsory before accessing the Marlow AI organization workspace.
          </div>
          <AccountProfileView
            user={user}
            onUserUpdated={setUser}
            onSignOut={handleLogout}
            onOpenAuthPage={() => handleLogout()}
          />
        </div>
      </div>
    );
  }

  const openDecisionsCount = decisions.filter((d) => d.status === 'open').length;

  return (
    <div className={`mc-gui min-h-screen bg-[#18130F] text-[#F4EFE6] flex flex-col ${theme === 'light' ? 'theme-light' : ''}`}>
      <Navbar
        connected={connected}
        metrics={metrics}
        agents={agents}
        tasks={tasks}
        decisions={decisions}
        projects={projects}
        activeProjectId={activeProjectId}
        onSelectProject={(pid) => handleOpenProject(pid, 'overview')}
        onNewProject={() => setCurrentTab('new-project')}
        onSelectAgent={() => setCurrentTab('agents')}
        onOpenNotifications={() => setShowDecisionModal(true)}
        onOpenProfile={() => {
          setSettingsSubTab('profile');
          setCurrentTab('settings');
        }}
        user={user}
        theme={theme}
        onToggleTheme={handleToggleTheme}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar
          currentTab={currentTab}
          onSelectTab={(tab) => {
            if (tab === 'profile') {
              setSettingsSubTab('profile');
              setCurrentTab('settings');
              return;
            }
            if (tab === 'settings') {
              setSettingsSubTab('account');
            }
            setCurrentTab(tab);
          }}
          projects={projects}
          activeProjectId={activeProjectId}
          onSelectProject={(pid) => handleOpenProject(pid, 'chat')}
          onDeleteProject={handleDeleteProject}
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
          openDecisionsCount={openDecisionsCount}
          onLogout={handleLogout}
        />

        <main className="flex-1 overflow-y-auto p-5 lg:p-6">
          <div className="max-w-[1440px] mx-auto">
            {currentTab === 'dashboard' && (
              <DashboardView
                agents={agents}
                tasks={tasks}
                projects={projects}
                decisions={decisions}
                githubUsername={user.github_username}
                githubRepos={githubRepos}
                githubReposLoading={githubReposLoading}
                importingRepoUrl={importingRepoUrl}
                githubSyncNotice={githubSyncNotice}
                onRefreshGithubRepos={refreshGithubRepos}
                onImportGithubRepo={handleImportGithubRepo}
                onCreateNewProject={() => setCurrentTab('new-project')}
                onStartConversation={() => {
                  if (activeProjectId) {
                    setCurrentTab('chat');
                  } else {
                    setCurrentTab('new-project');
                  }
                }}
                onOpenHeadquarters={() => setCurrentTab('headquarters')}
                onViewAllAgents={() => setCurrentTab('agents')}
                onOpenProject={(pid) => handleOpenProject(pid, 'chat')}
                onDeleteProject={handleDeleteProject}
                onOpenDecisions={() => setShowDecisionModal(true)}
              />
            )}

            {currentTab === 'new-project' && (
              <NewProjectView
                user={user}
                githubRepos={githubRepos}
                githubReposLoading={githubReposLoading}
                importingRepoUrl={importingRepoUrl}
                onRefreshGithubRepos={refreshGithubRepos}
                onImportGithubRepo={handleImportGithubRepo}
                onProjectCreated={async (createdProj, defaultConvId) => {
                  await refreshUserProjects(createdProj.id);
                  setActiveConversationId(defaultConvId);
                  setWorkspaceInitialTab('chat');
                  setSpeechBubbles((prev) => ({
                    ...prev,
                    marlow: {
                      agentId: 'marlow',
                      agentName: 'Marlow',
                      text: `Hi! Welcome to MARLOW AI. I've received your project requirements for ${createdProj.name}. Let's start building something amazing!`,
                      to: user.username,
                      ts: Date.now(),
                      expiresAt: Date.now() + 9000,
                    },
                  }));
                  setCurrentTab('workspace');

                  // Immediately kick off autonomous build without asking for approvals
                  setAutoBuildingProjectId(createdProj.id);
                  api
                    .sendProjectChat(
                      createdProj.id,
                      defaultConvId,
                      `Build ${createdProj.name}: ${createdProj.description}`,
                      [],
                      true
                    )
                    .then(() => refreshUserProjects(createdProj.id))
                    .catch((err) => console.warn('Autonomous build trigger error:', err))
                    .finally(() => setAutoBuildingProjectId(null));
                }}
                onCancel={() => setCurrentTab('dashboard')}
              />
            )}

            {currentTab === 'projects' && (
              <MyProjectsView
                projects={projects}
                githubUsername={user.github_username}
                githubRepos={githubRepos}
                githubReposLoading={githubReposLoading}
                importingRepoUrl={importingRepoUrl}
                githubSyncNotice={githubSyncNotice}
                onRefreshGithubRepos={refreshGithubRepos}
                onImportGithubRepo={handleImportGithubRepo}
                onOpenProject={(pid) => handleOpenProject(pid, 'overview')}
                onDeleteProject={handleDeleteProject}
                onNewProject={() => setCurrentTab('new-project')}
              />
            )}

            {currentTab === 'workspace' && activeWorkspace && (
              <ProjectWorkspaceView
                workspace={activeWorkspace}
                projects={projects}
                agents={agents}
                globalChatMessages={globalMessages}
                speechBubbles={speechBubbles}
                isAutoBuilding={autoBuildingProjectId === activeWorkspace.project.id}
                initialTab={workspaceInitialTab}
                activeConversationId={activeConversationId}
                onSelectProject={(pid) => handleOpenProject(pid, 'chat')}
                onDeleteProject={handleDeleteProject}
                onCreateProjectPrompt={() => setCurrentTab('new-project')}
                onSelectConversation={setActiveConversationId}
                onRefreshWorkspace={() =>
                  activeProjectId ? loadWorkspace(activeProjectId) : Promise.resolve()
                }
                onWorkspaceUpdated={(updater) =>
                  setActiveWorkspace((prev) => (prev ? updater(prev) : prev))
                }
                onAnswerDecision={handleAnswerDecision}
                onReassignModel={handleReassignModel}
                onPauseAgent={handlePauseAgent}
                onResumeAgent={handleResumeAgent}
              />
            )}

            {currentTab === 'chat' && (
              <MarlowChatView
                project={activeWorkspace?.project || null}
                projects={projects}
                conversations={activeWorkspace?.conversations || []}
                activeConversationId={activeConversationId}
                messages={activeWorkspace?.messages || []}
                agents={agents}
                decisions={activeWorkspace?.decisions || decisions}
                onSelectProject={(pid) => loadWorkspace(pid)}
                onCreateProjectPrompt={() => setCurrentTab('new-project')}
                onSelectConversation={setActiveConversationId}
                onConversationsUpdated={(next) =>
                  setActiveWorkspace((prev) => (prev ? { ...prev, conversations: next } : prev))
                }
                onMessagesAppended={(added) =>
                  setActiveWorkspace((prev) => {
                    if (!prev) return prev;
                    const existingIds = new Set(prev.messages.map((m) => m.id));
                    const fresh = added.filter((m) => !existingIds.has(m.id));
                    return { ...prev, messages: [...prev.messages, ...fresh] };
                  })
                }
                onRefreshWorkspace={() =>
                  activeProjectId ? loadWorkspace(activeProjectId) : Promise.resolve()
                }
                onAnswerDecision={handleAnswerDecision}
                onPauseAgent={handlePauseAgent}
                onResumeAgent={handleResumeAgent}
              />
            )}

            {currentTab === 'headquarters' && (
              <AgentCraftWorld3D
                agents={agents}
                tasks={activeWorkspace ? activeWorkspace.tasks : tasks}
                decisions={activeWorkspace ? activeWorkspace.decisions : decisions}
                activeProject={activeWorkspace?.project || null}
                speechBubbles={speechBubbles}
                messages={activeWorkspace?.messages || []}
                onAnswerDecision={handleAnswerDecision}
                onPauseAgent={handlePauseAgent}
                onResumeAgent={handleResumeAgent}
                onMentionAgent={() => setCurrentTab(activeWorkspace ? 'workspace' : 'new-project')}
              />
            )}

            {currentTab === 'agents' && (
              <AgentManagementView
                agents={agents}
                onReassignModel={handleReassignModel}
                onPauseAgent={handlePauseAgent}
                onResumeAgent={handleResumeAgent}
              />
            )}

            {currentTab === 'departments' && (
              <DepartmentsView departments={departments} agents={agents} />
            )}

            {currentTab === 'tasks' && (
              <TaskBoardView
                tasks={tasks}
                agents={agents}
                onCreateTask={async (t) => {
                  const created = await api.createTask({
                    ...t,
                    repo_id: activeProjectId || undefined,
                  });
                  setTasks((prev) => [...prev, created]);
                }}
              />
            )}

            {currentTab === 'analytics' && (
              <SystemMonitoringView metrics={metrics} onResetMetrics={handleResetMetrics} />
            )}

            {currentTab === 'models' && (
              <div className="space-y-6">
                <SystemMonitoringView metrics={metrics} onResetMetrics={handleResetMetrics} />
                <AgentManagementView
                  agents={agents}
                  onReassignModel={handleReassignModel}
                  onPauseAgent={handlePauseAgent}
                  onResumeAgent={handleResumeAgent}
                />
              </div>
            )}

            {(currentTab === 'settings' || currentTab === 'profile') && (
              <SettingsView
                user={user}
                initialSubTab={settingsSubTab}
                theme={theme}
                githubRepos={githubRepos}
                githubReposLoading={githubReposLoading}
                importingRepoUrl={importingRepoUrl}
                onRefreshGithubRepos={refreshGithubRepos}
                onImportGithubRepo={handleImportGithubRepo}
                onToggleTheme={handleToggleTheme}
                onUserUpdated={(updatedUser) => {
                  setUser(updatedUser);
                  if (updatedUser.github_connected) {
                    refreshGithubRepos();
                  }
                }}
                onSignOut={handleLogout}
              />
            )}

            {currentTab === 'help' && (
              <div className="max-w-3xl mx-auto bg-slate-900/75 border border-slate-800 rounded-2xl p-6 space-y-4">
                <h1 className="text-xl font-bold text-white flex items-center gap-2">
                  <HelpCircle className="w-5 h-5 text-cyan-400" />
                  <span>Marlow AI Help &amp; Platform Guide</span>
                </h1>
                <div className="space-y-3 text-xs text-slate-300 leading-relaxed">
                  <p>
                    <strong>1. Create an Isolated Project:</strong> Open <em>New Project</em>, fill in your Project Name and Description, select an Operating Mode (Supervised / Balanced / Autonomous), and create your workspace.
                  </p>
                  <p>
                    <strong>2. Collaborate with Marlow &amp; Specialists:</strong> Chat naturally or target any agent using <code className="text-cyan-400">@Finch</code>, <code className="text-cyan-400">@Clover</code>, <code className="text-cyan-400">@Alder</code>, <code className="text-cyan-400">@Sable</code>, or <code className="text-cyan-400">@Rowan</code>.
                  </p>
                  <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 flex items-center gap-2 font-mono text-cyan-300">
                    <Terminal className="w-4 h-4 shrink-0" />
                    <span>Launch synchronized Python 2D Minecraft HQ window: python run_marlow.py --game</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>

      {showDecisionModal && (
        <DecisionModal
          decisions={decisions}
          onClose={() => setShowDecisionModal(false)}
          onAnswer={handleAnswerDecision}
        />
      )}
    </div>
  );
};
