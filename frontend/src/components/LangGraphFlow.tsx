'use client';

import { useState, useEffect } from 'react';
import { Workflow, ArrowRight, CheckCircle2, Clock, Play, Pause, User } from 'lucide-react';

// Define agent flow structure
interface AgentNode {
    id: string;
    name: string;
    icon: string;
    description: string;
    tools: string[];
    status: 'pending' | 'running' | 'completed' | 'paused' | 'error';
    isHumanInLoop?: boolean;
}

const AGENT_FLOW: AgentNode[] = [
    {
        id: 'destination_finder',
        name: 'Destination Finder',
        icon: '🧳',
        description: 'Searches and analyzes destinations',
        tools: ['search_destinations', 'analyze_climate', 'calculate_distance'],
        status: 'pending'
    },
    {
        id: 'activity_planner',
        name: 'Activity Planner',
        icon: '🎯',
        description: 'Plans activities and optimizes schedules',
        tools: ['get_activities', 'optimize_schedule'],
        status: 'pending'
    },
    {
        id: 'budget_optimizer',
        name: 'Budget Optimizer',
        icon: '💰',
        description: 'Calculates costs and finds deals',
        tools: ['calculate_budget', 'find_deals'],
        status: 'pending'
    },
    {
        id: 'approval_manager',
        name: 'Approval Manager',
        icon: '✅',
        description: 'Human-in-the-Loop validation',
        tools: ['validate_recommendation', 'request_human_approval'],
        status: 'pending',
        isHumanInLoop: true
    },
    {
        id: 'travel_optimizer',
        name: 'Travel Optimizer',
        icon: '📊',
        description: 'Generates final recommendation',
        tools: ['combine_data', 'generate_final_recommendation'],
        status: 'pending'
    }
];

export const LangGraphFlow: React.FC = () => {
    const [agents, setAgents] = useState<AgentNode[]>(AGENT_FLOW);
    const [isPlaying, setIsPlaying] = useState(false);
    const [currentAgentIndex, setCurrentAgentIndex] = useState(-1);

    // Simulate agent execution flow (for visualization)
    const simulateFlow = () => {
        setIsPlaying(true);
        setCurrentAgentIndex(0);

        const updateInterval = setInterval(() => {
            setCurrentAgentIndex(prev => {
                if (prev >= agents.length - 1) {
                    clearInterval(updateInterval);
                    setIsPlaying(false);
                    return -1;
                }
                return prev + 1;
            });
        }, 2000);
    };

    // Update agent statuses based on current index
    useEffect(() => {
        const updated = agents.map((agent, index) => {
            if (index < currentAgentIndex) {
                return { ...agent, status: 'completed' as const };
            } else if (index === currentAgentIndex) {
                return { ...agent, status: agent.isHumanInLoop ? 'paused' as const : 'running' as const };
            } else {
                return { ...agent, status: 'pending' as const };
            }
        });
        setAgents(updated);
    }, [currentAgentIndex]);

    const getStatusColor = (status: AgentNode['status']) => {
        switch (status) {
            case 'completed': return 'bg-green-100 border-green-500 text-green-700';
            case 'running': return 'bg-blue-100 border-blue-500 text-blue-700 animate-pulse';
            case 'paused': return 'bg-yellow-100 border-yellow-500 text-yellow-700';
            case 'error': return 'bg-red-100 border-red-500 text-red-700';
            default: return 'bg-gray-100 border-gray-300 text-gray-600';
        }
    };

    const getStatusIcon = (status: AgentNode['status'], isHumanInLoop?: boolean) => {
        switch (status) {
            case 'completed': return <CheckCircle2 className="w-5 h-5 text-green-600" />;
            case 'running': return <Play className="w-5 h-5 text-blue-600 animate-spin" />;
            case 'paused': return isHumanInLoop ? <User className="w-5 h-5 text-yellow-600" /> : <Pause className="w-5 h-5 text-yellow-600" />;
            default: return <Clock className="w-5 h-5 text-gray-400" />;
        }
    };

    return (
        <div className="card-luxury p-8">
            {/* Header */}
            <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-3">
                    <div className="p-3 bg-gradient-to-br from-primary-500 to-primary-600 rounded-xl shadow-lg">
                        <Workflow className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h3 className="text-2xl font-display font-semibold text-neutral-800">
                            LangGraph Multi-Agent Flow
                        </h3>
                        <p className="text-sm text-neutral-600">
                            Visual representation of agent execution pipeline
                        </p>
                    </div>
                </div>

                <button
                    onClick={simulateFlow}
                    disabled={isPlaying}
                    className={`px-6 py-3 rounded-lg font-medium transition-all flex items-center gap-2 ${isPlaying
                            ? 'bg-gray-300 text-gray-600 cursor-not-allowed'
                            : 'bg-gradient-to-r from-primary-600 to-primary-700 text-white hover:shadow-lg hover:scale-105'
                        }`}
                >
                    <Play className="w-4 h-4" />
                    {isPlaying ? 'Running...' : 'Simulate Flow'}
                </button>
            </div>

            {/* Flow Visualization */}
            <div className="relative">
                {/* Vertical Timeline */}
                <div className="absolute left-8 top-0 bottom-0 w-0.5 bg-gradient-to-b from-primary-300 to-accent-300" />

                <div className="space-y-6">
                    {agents.map((agent, index) => (
                        <div key={agent.id} className="relative">
                            {/* Agent Card */}
                            <div
                                className={`relative ml-20 p-6 rounded-xl border-2 transition-all duration-500 ${getStatusColor(
                                    agent.status
                                )}`}
                            >
                                {/* Timeline Dot */}
                                <div className="absolute -left-20 top-1/2 -translate-y-1/2 w-16 h-16 flex items-center justify-center">
                                    <div className={`w-12 h-12 rounded-full border-4 flex items-center justify-center text-2xl transition-all ${agent.status === 'completed'
                                            ? 'bg-green-500 border-green-600 shadow-lg'
                                            : agent.status === 'running'
                                                ? 'bg-blue-500 border-blue-600 shadow-lg animate-pulse'
                                                : agent.status === 'paused'
                                                    ? 'bg-yellow-500 border-yellow-600 shadow-lg'
                                                    : 'bg-white border-gray-300'
                                        }`}>
                                        {agent.icon}
                                    </div>
                                </div>

                                {/* Content */}
                                <div className="flex items-start justify-between">
                                    <div className="flex-1">
                                        <div className="flex items-center gap-3 mb-2">
                                            <h4 className="text-lg font-semibold">
                                                {agent.name}
                                            </h4>
                                            {getStatusIcon(agent.status, agent.isHumanInLoop)}
                                        </div>

                                        <p className="text-sm opacity-80 mb-3">
                                            {agent.description}
                                        </p>

                                        {/* Tools */}
                                        <div className="flex flex-wrap gap-2">
                                            {agent.tools.map(tool => (
                                                <span
                                                    key={tool}
                                                    className="px-2 py-1 bg-white/50 rounded text-xs font-medium border border-current/20"
                                                >
                                                    {tool}
                                                </span>
                                            ))}
                                        </div>

                                        {/* Human-in-the-Loop Badge */}
                                        {agent.isHumanInLoop && (
                                            <div className="mt-3 inline-flex items-center gap-2 px-3 py-1.5 bg-yellow-200 border border-yellow-400 rounded-lg text-sm font-semibold">
                                                <User className="w-4 h-4" />
                                                Human-in-the-Loop
                                            </div>
                                        )}
                                    </div>

                                    {/* Status Badge */}
                                    <div className="ml-4">
                                        <span className="px-3 py-1 rounded-full text-xs font-bold uppercase">
                                            {agent.status}
                                        </span>
                                    </div>
                                </div>

                                {/* Running Animation */}
                                {agent.status === 'running' && (
                                    <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-blue-500 to-transparent animate-slide-right" />
                                )}
                            </div>

                            {/* Arrow between agents */}
                            {index < agents.length - 1 && (
                                <div className="absolute left-8 -bottom-3 flex items-center justify-center">
                                    <ArrowRight className="w-5 h-5 text-primary-400 rotate-90" />
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            </div>

            {/* Legend */}
            <div className="mt-8 p-4 bg-gradient-to-r from-neutral-50 to-neutral-100 rounded-lg border border-neutral-200">
                <h5 className="text-sm font-semibold text-neutral-700 mb-3">Legend:</h5>
                <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-xs">
                    <div className="flex items-center gap-2">
                        <Clock className="w-4 h-4 text-gray-400" />
                        <span>Pending</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <Play className="w-4 h-4 text-blue-600" />
                        <span>Running</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4 text-green-600" />
                        <span>Completed</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <User className="w-4 h-4 text-yellow-600" />
                        <span>Human Approval</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <Workflow className="w-4 h-4 text-primary-600" />
                        <span>LangGraph Flow</span>
                    </div>
                </div>
            </div>

            {/* Tech Info */}
            <div className="mt-6 p-4 bg-gradient-to-r from-primary-50 to-accent-50 rounded-lg border border-primary-200">
                <p className="text-sm text-neutral-700">
                    <strong>Architecture:</strong> This flow represents a LangGraph StateGraph with 5 specialized agents
                    coordinated through conditional edges. Each agent has specific tools and responsibilities,
                    following SOLID principles for maintainability and scalability.
                </p>
            </div>
        </div>
    );
};
