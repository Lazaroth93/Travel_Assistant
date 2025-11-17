'use client';

import { useState, useEffect } from 'react';
import { Activity, CheckCircle2, Zap, Package, MapPin } from 'lucide-react';
import { travelApi } from '@/lib/api';

interface SystemStatus {
    system: string;
    version: string;
    status: string;
    total_agents: number;
    total_tools: number;
    architecture: string;
    agents: Array<{
        id: number;
        name: string;
        icon: string;
        tools: string[];
        status: string;
        description: string;
        features?: string[];
    }>;
    features: string[];
}

export const SystemStatusDashboard = () => {
    const [status, setStatus] = useState<SystemStatus | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchStatus = async () => {
            try {
                const response = await travelApi.getMultiAgentStatus();
                setStatus(response.data.data);
            } catch (error) {
                console.error('Error fetching system status:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchStatus();
    }, []);

    if (loading) {
        return (
            <div className="card-luxury p-8">
                <div className="flex items-center justify-center py-12">
                    <Activity className="w-8 h-8 animate-spin text-primary-600" />
                </div>
            </div>
        );
    }

    if (!status) {
        return (
            <div className="card-luxury p-8">
                <p className="text-center text-neutral-600">Unable to load system status</p>
            </div>
        );
    }

    return (
        <div className="card-luxury p-8">
            {/* Header */}
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h3 className="text-3xl font-display font-bold text-neutral-800 mb-2">
                        System Status
                    </h3>
                    <p className="text-neutral-600">{status.system}</p>
                </div>

                <div className="flex items-center gap-2 px-4 py-2 bg-green-100 border border-green-300 rounded-lg">
                    <CheckCircle2 className="w-5 h-5 text-green-600" />
                    <span className="font-semibold text-green-700">{status.status.toUpperCase()}</span>
                </div>
            </div>

            {/* Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
                <div className="p-4 bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg border border-blue-200">
                    <div className="flex items-center gap-2 mb-2">
                        <Package className="w-5 h-5 text-blue-600" />
                        <span className="text-sm font-medium text-blue-700">Version</span>
                    </div>
                    <p className="text-2xl font-bold text-blue-900">{status.version}</p>
                </div>

                <div className="p-4 bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg border border-purple-200">
                    <div className="flex items-center gap-2 mb-2">
                        <Activity className="w-5 h-5 text-purple-600" />
                        <span className="text-sm font-medium text-purple-700">Agents</span>
                    </div>
                    <p className="text-2xl font-bold text-purple-900">{status.total_agents}</p>
                </div>

                <div className="p-4 bg-gradient-to-br from-green-50 to-green-100 rounded-lg border border-green-200">
                    <div className="flex items-center gap-2 mb-2">
                        <Zap className="w-5 h-5 text-green-600" />
                        <span className="text-sm font-medium text-green-700">Tools</span>
                    </div>
                    <p className="text-2xl font-bold text-green-900">{status.total_tools}</p>
                </div>

                <div className="p-4 bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg border border-orange-200">
                    <div className="flex items-center gap-2 mb-2">
                        <MapPin className="w-5 h-5 text-orange-600" />
                        <span className="text-sm font-medium text-orange-700">Architecture</span>
                    </div>
                    <p className="text-sm font-bold text-orange-900">LangGraph</p>
                </div>
            </div>

            {/* Agents List */}
            <div className="mb-8">
                <h4 className="text-xl font-semibold text-neutral-800 mb-4">
                    Specialized Agents
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {status.agents.map((agent) => (
                        <div
                            key={agent.id}
                            className="p-4 bg-white border border-neutral-200 rounded-lg hover:shadow-lg transition-shadow"
                        >
                            <div className="flex items-start gap-3 mb-3">
                                <span className="text-3xl">{agent.icon}</span>
                                <div className="flex-1">
                                    <h5 className="font-semibold text-neutral-800">{agent.name}</h5>
                                    <p className="text-xs text-neutral-600 mt-1">{agent.description}</p>
                                </div>
                            </div>

                            <div className="space-y-2">
                                <div>
                                    <span className="text-xs font-medium text-neutral-500">Tools ({agent.tools.length})</span>
                                    <div className="flex flex-wrap gap-1 mt-1">
                                        {agent.tools.map((tool, idx) => (
                                            <span
                                                key={idx}
                                                className="px-2 py-0.5 bg-neutral-100 text-neutral-700 rounded text-xs"
                                            >
                                                {tool}
                                            </span>
                                        ))}
                                    </div>
                                </div>

                                {agent.features && agent.features.length > 0 && (
                                    <div>
                                        <span className="text-xs font-medium text-neutral-500">Features</span>
                                        <div className="flex flex-wrap gap-1 mt-1">
                                            {agent.features.map((feature, idx) => (
                                                <span
                                                    key={idx}
                                                    className="px-2 py-0.5 bg-primary-100 text-primary-700 rounded text-xs font-medium"
                                                >
                                                    {feature}
                                                </span>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* System Features */}
            <div>
                <h4 className="text-xl font-semibold text-neutral-800 mb-4">
                    System Capabilities
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {status.features.map((feature, idx) => (
                        <div
                            key={idx}
                            className="flex items-center gap-3 p-3 bg-gradient-to-r from-primary-50 to-accent-50 border border-primary-200 rounded-lg"
                        >
                            <CheckCircle2 className="w-5 h-5 text-primary-600 flex-shrink-0" />
                            <span className="text-sm font-medium text-neutral-700">{feature}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* Architecture Info */}
            <div className="mt-8 p-4 bg-gradient-to-r from-neutral-50 to-neutral-100 rounded-lg border border-neutral-200">
                <p className="text-sm text-neutral-700">
                    <strong>Architecture:</strong> {status.architecture}
                </p>
                <p className="text-xs text-neutral-600 mt-2">
                    This system uses LangGraph's StateGraph with conditional routing to coordinate {status.total_agents} specialized
                    agents, each equipped with specific tools. The architecture follows SOLID principles for maintainability
                    and scalability, with full LangSmith observability integration.
                </p>
            </div>
        </div>
    );
};
