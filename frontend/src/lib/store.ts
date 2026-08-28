import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { UserContext } from './types';

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  agentType?: string;
}

export interface TravelPreferences {
  destination?: string;
  budget?: number;
  startDate?: string;
  endDate?: string;
  travelers?: number;
  interests?: string[];
  transportPreference?: 'flight' | 'train' | 'bus' | 'car';
}

export interface AgentExecution {
  agentName: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  startTime?: Date;
  endTime?: Date;
  output?: string;
}

export interface SystemStatus {
  isConnected: boolean;
  backendHealth: 'healthy' | 'unhealthy' | 'unknown';
  lastChecked?: Date;
}

export interface ExecutionLog {
  action: string;
  timestamp: Date;
  [key: string]: any;
}

interface AppState {
  messages: Message[];
  addMessage: (message: Omit<Message, 'id' | 'timestamp'>) => void;
  clearMessages: () => void;
  preferences: TravelPreferences;
  updatePreferences: (prefs: Partial<TravelPreferences>) => void;
  agentExecutions: AgentExecution[];
  addAgentExecution: (execution: AgentExecution) => void;
  updateAgentExecution: (agentName: string, updates: Partial<AgentExecution>) => void;
  clearAgentExecutions: () => void;
  systemStatus: SystemStatus;
  updateSystemStatus: (status: Partial<SystemStatus>) => void;
  isStreaming: boolean;
  setIsStreaming: (streaming: boolean) => void;
  userContext: UserContext | null;
  setUserContext: (context: UserContext | null) => void;
  pendingApproval?: {
    id: string;
    action: string;
    details: any;
  };
  setPendingApproval: (approval?: { id: string; action: string; details: any }) => void;
  
  // Additional state for components
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
  currentDestination: string | null;
  setCurrentDestination: (destination: string | null) => void;
  executionLog: ExecutionLog[];
  addExecutionLog: (log: Omit<ExecutionLog, 'timestamp'> & { timestamp?: Date | string }) => void;
  clearExecutionLog: () => void;
  pendingApprovals: Record<string, any>;
  setPendingApprovals: (approvals: Record<string, any>) => void;
}

export const useStore = create<AppState>()(
  persist(
    (set) => ({
      messages: [],
      addMessage: (message) =>
        set((state) => ({
          messages: [
            ...state.messages,
            {
              ...message,
              id: `msg-${Date.now()}-${Math.random()}`,
              timestamp: new Date(),
            },
          ],
        })),
      clearMessages: () => set({ messages: [] }),
      preferences: {},
      updatePreferences: (prefs) =>
        set((state) => ({
          preferences: { ...state.preferences, ...prefs },
        })),
      agentExecutions: [],
      addAgentExecution: (execution) =>
        set((state) => ({
          agentExecutions: [...state.agentExecutions, execution],
        })),
      updateAgentExecution: (agentName, updates) =>
        set((state) => ({
          agentExecutions: state.agentExecutions.map((exec) =>
            exec.agentName === agentName ? { ...exec, ...updates } : exec
          ),
        })),
      clearAgentExecutions: () => set({ agentExecutions: [] }),
      systemStatus: {
        isConnected: false,
        backendHealth: 'unknown',
      },
      updateSystemStatus: (status) =>
        set((state) => ({
          systemStatus: { ...state.systemStatus, ...status },
        })),
      isStreaming: false,
      setIsStreaming: (streaming) => set({ isStreaming: streaming }),
      userContext: null,
      setUserContext: (context) => set({ userContext: context }),
      pendingApproval: undefined,
      setPendingApproval: (approval) => set({ pendingApproval: approval }),
      
      // Additional state implementation
      isLoading: false,
      setIsLoading: (loading) => set({ isLoading: loading }),
      currentDestination: null,
      setCurrentDestination: (destination) => set({ currentDestination: destination }),
      executionLog: [],
      addExecutionLog: (log) =>
        set((state) => {
          const timestamp = log.timestamp instanceof Date
            ? log.timestamp
            : log.timestamp
              ? new Date(log.timestamp)
              : new Date();
          const newLog: ExecutionLog = { ...log, timestamp } as ExecutionLog;
          return { executionLog: [...state.executionLog, newLog] };
        }),
      clearExecutionLog: () => set({ executionLog: [] }),
      pendingApprovals: {},
      setPendingApprovals: (approvals) => set({ pendingApprovals: approvals }),
    }),
    {
      name: 'travel-assistant-storage',
      partialize: (state) => ({
        preferences: state.preferences,
        messages: state.messages.slice(-50),
        userContext: state.userContext,
      }),
    }
  )
);

// Export as useAppStore for backward compatibility
export const useAppStore = useStore;
