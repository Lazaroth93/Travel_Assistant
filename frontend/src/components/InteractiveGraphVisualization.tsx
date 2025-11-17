'use client';

import { useState, useEffect } from 'react';
import { Network, ArrowRight, Play, Info, Zap } from 'lucide-react';
import { travelApi } from '@/lib/api';

interface GraphNode {
    id: string;
    name: string;
    icon: string;
    type: string;
    tools: string[];
    next: string[];
    isHumanInLoop?: boolean;
}

interface GraphEdge {
    from: string;
    to: string;
    type: string;
}

interface GraphData {
    nodes: GraphNode[];
    edges: GraphEdge[];
    metadata: {
        type: string;
        total_agents: number;
        total_tools: number;
        has_human_in_loop: boolean;
        langsmith_enabled: boolean;
    };
}

export const InteractiveGraphVisualization = () => {
    const [graphData, setGraphData] = useState<GraphData | null>(null);
    const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
    const [loading, setLoading] = useState(true);
    const [hoveredNode, setHoveredNode] = useState<string | null>(null);

    useEffect(() => {
        fetchGraphData();
    }, []);

    const fetchGraphData = async () => {
        setLoading(true);
        try {
            const response = await travelApi.getGraphVisualization();
            if (response.data.success) {
                setGraphData(response.data.graph);
            }
        } catch (error) {
            console.error('Error fetching graph:', error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="card-luxury p-8">
                <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
                </div>
            </div>
        );
    }

    if (!graphData) {
        return (
            <div className="card-luxury p-8">
                <p className="text-center text-neutral-600">Failed to load graph data</p>
            </div>
        );
    }

    return (
        <div className="card-luxury p-8">
            {/* Header */}
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                    <div className="p-3 bg-gradient-to-br from-purple-500 to-blue-600 rounded-xl shadow-lg">
                        <Network className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h3 className="text-2xl font-display font-semibold text-neutral-800">
                            LangGraph State Machine
                        </h3>
                        <p className="text-sm text-neutral-600">
                            Interactive multi-agent execution flow
                        </p>
                    </div>
                </div>

                <div className="flex items-center gap-4 text-sm">
                    <div className="px-3 py-1.5 bg-purple-100 rounded-lg">
                        <span className="font-semibold text-purple-700">
                            {graphData.metadata.total_agents} Agents
                        </span>
                    </div>
                    <div className="px-3 py-1.5 bg-blue-100 rounded-lg">
                        <span className="font-semibold text-blue-700">
                            {graphData.metadata.total_tools} Tools
                        </span>
                    </div>
                </div>
            </div>

            {/* Graph Visualization */}
            <div className="relative bg-gradient-to-br from-neutral-50 to-neutral-100 rounded-xl p-8 border border-neutral-200">
                {/* START Node */}
                <div className="flex flex-col items-center mb-8">
                    <div className="px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-600 text-white rounded-full font-bold shadow-lg flex items-center gap-2">
                        <Play className="w-4 h-4" />
                        START
                    </div>
                    <div className="w-0.5 h-12 bg-gradient-to-b from-green-500 to-neutral-300 mt-2"></div>
                </div>

                {/* Agent Nodes */}
                <div className="space-y-8">
                    {graphData.nodes.map((node, index) => (
                        <div key={node.id} className="relative">
                            {/* Agent Card */}
                            <div
                                className={`relative transition-all duration-300 ${hoveredNode === node.id ? 'scale-105' : ''
                                    } ${selectedNode?.id === node.id
                                        ? 'ring-4 ring-primary-300'
                                        : ''
                                    }`}
                                onMouseEnter={() => setHoveredNode(node.id)}
                                onMouseLeave={() => setHoveredNode(null)}
                                onClick={() => setSelectedNode(node)}
                            >
                                <div className="bg-white rounded-xl shadow-lg border-2 border-neutral-200 p-6 cursor-pointer hover:shadow-xl transition-shadow">
                                    <div className="flex items-start gap-4">
                                        {/* Icon */}
                                        <div className="w-16 h-16 bg-gradient-to-br from-primary-100 to-accent-100 rounded-xl flex items-center justify-center text-3xl flex-shrink-0">
                                            {node.icon}
                                        </div>

                                        {/* Content */}
                                        <div className="flex-1 min-w-0">
                                            <div className="flex items-center gap-2 mb-2">
                                                <h4 className="text-lg font-bold text-neutral-800">
                                                    {node.name}
                                                </h4>
                                                {node.isHumanInLoop && (
                                                    <span className="px-2 py-1 bg-yellow-100 text-yellow-700 text-xs font-bold rounded-full">
                                                        HITL
                                                    </span>
                                                )}
                                            </div>

                                            {/* Tools */}
                                            <div className="flex flex-wrap gap-1.5">
                                                {node.tools.map((tool) => (
                                                    <span
                                                        key={tool}
                                                        className="px-2 py-0.5 bg-neutral-100 text-neutral-700 text-xs rounded border border-neutral-300"
                                                    >
                                                        {tool}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>

                                        {/* Info Button */}
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                setSelectedNode(node);
                                            }}
                                            className="p-2 hover:bg-neutral-100 rounded-lg transition"
                                        >
                                            <Info className="w-5 h-5 text-neutral-400" />
                                        </button>
                                    </div>
                                </div>
                            </div>

                            {/* Arrow to next node */}
                            {index < graphData.nodes.length - 1 && (
                                <div className="flex justify-center my-4">
                                    <div className="flex flex-col items-center">
                                        <div className="w-0.5 h-8 bg-gradient-to-b from-primary-400 to-primary-300"></div>
                                        <ArrowRight className="w-6 h-6 text-primary-500 rotate-90" />
                                        <div className="w-0.5 h-8 bg-gradient-to-b from-primary-300 to-primary-200"></div>
                                    </div>
                                </div>
                            )}
                        </div>
                    ))}
                </div>

                {/* END Node */}
                <div className="flex flex-col items-center mt-8">
                    <div className="w-0.5 h-12 bg-gradient-to-b from-neutral-300 to-red-500 mb-2"></div>
                    <div className="px-6 py-3 bg-gradient-to-r from-red-500 to-orange-600 text-white rounded-full font-bold shadow-lg">
                        END
                    </div>
                </div>
            </div>

            {/* Node Details Panel */}
            {selectedNode && (
                <div className="mt-6 p-6 bg-gradient-to-br from-primary-50 to-accent-50 rounded-xl border-2 border-primary-200">
                    <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                            <span className="text-4xl">{selectedNode.icon}</span>
                            <div>
                                <h4 className="text-xl font-bold text-neutral-800">
                                    {selectedNode.name}
                                </h4>
                                <p className="text-sm text-neutral-600">
                                    Node ID: <code className="bg-white px-2 py-0.5 rounded">{selectedNode.id}</code>
                                </p>
                            </div>
                        </div>
                        <button
                            onClick={() => setSelectedNode(null)}
                            className="text-neutral-400 hover:text-neutral-600 text-xl"
                        >
                            ×
                        </button>
                    </div>

                    <div className="grid md:grid-cols-2 gap-4">
                        <div>
                            <h5 className="font-semibold text-neutral-700 mb-2 flex items-center gap-2">
                                <Zap className="w-4 h-4" />
                                Tools ({selectedNode.tools.length})
                            </h5>
                            <ul className="space-y-1">
                                {selectedNode.tools.map((tool) => (
                                    <li key={tool} className="text-sm text-neutral-600 flex items-center gap-2">
                                        <span className="w-1.5 h-1.5 bg-primary-500 rounded-full"></span>
                                        {tool}
                                    </li>
                                ))}
                            </ul>
                        </div>

                        <div>
                            <h5 className="font-semibold text-neutral-700 mb-2">
                                Properties
                            </h5>
                            <ul className="space-y-1">
                                <li className="text-sm text-neutral-600">
                                    Type: <span className="font-mono bg-white px-2 py-0.5 rounded">{selectedNode.type}</span>
                                </li>
                                <li className="text-sm text-neutral-600">
                                    Human-in-Loop: <span className={`font-bold ${selectedNode.isHumanInLoop ? 'text-yellow-600' : 'text-green-600'}`}>
                                        {selectedNode.isHumanInLoop ? 'Yes' : 'No'}
                                    </span>
                                </li>
                                <li className="text-sm text-neutral-600">
                                    Next Nodes: <span className="font-semibold">{selectedNode.next.length > 0 ? selectedNode.next.join(', ') : 'END'}</span>
                                </li>
                            </ul>
                        </div>
                    </div>
                </div>
            )}

            {/* Metadata */}
            <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="p-4 bg-white rounded-lg border border-neutral-200">
                    <p className="text-xs text-neutral-500 mb-1">Architecture</p>
                    <p className="font-bold text-neutral-800">{graphData.metadata.type}</p>
                </div>
                <div className="p-4 bg-white rounded-lg border border-neutral-200">
                    <p className="text-xs text-neutral-500 mb-1">Total Agents</p>
                    <p className="font-bold text-neutral-800">{graphData.metadata.total_agents}</p>
                </div>
                <div className="p-4 bg-white rounded-lg border border-neutral-200">
                    <p className="text-xs text-neutral-500 mb-1">Total Tools</p>
                    <p className="font-bold text-neutral-800">{graphData.metadata.total_tools}</p>
                </div>
                <div className="p-4 bg-white rounded-lg border border-neutral-200">
                    <p className="text-xs text-neutral-500 mb-1">LangSmith</p>
                    <p className={`font-bold ${graphData.metadata.langsmith_enabled ? 'text-green-600' : 'text-red-600'}`}>
                        {graphData.metadata.langsmith_enabled ? 'Enabled' : 'Disabled'}
                    </p>
                </div>
            </div>

            {/* Legend */}
            <div className="mt-6 p-4 bg-gradient-to-r from-neutral-50 to-neutral-100 rounded-lg border border-neutral-200">
                <h5 className="text-sm font-semibold text-neutral-700 mb-3">About LangGraph:</h5>
                <p className="text-sm text-neutral-600 leading-relaxed">
                    LangGraph is a framework for building stateful, multi-agent applications with LLMs.
                    Each node represents an agent with specific responsibilities and tools. The graph
                    defines the flow of execution, including conditional routing and human-in-the-loop
                    checkpoints for critical decisions. This architecture follows SOLID principles and
                    enables complex agent coordination while maintaining modularity and testability.
                </p>
            </div>
        </div>
    );
};
