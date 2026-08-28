'use client';

import { useState, useRef, useEffect, FormEvent } from 'react';
import { Send, Bot, User, MapPin, Clock, Zap, CheckCircle2, Loader2 } from 'lucide-react';
import { locationApi, type LocationData } from '@/lib/api';
import { useStore } from '@/lib/store';

// Función para renderizar Markdown
const renderMarkdown = (text: string) => {
    let formatted = text;

    // Escapar HTML para seguridad
    formatted = formatted.replace(/</g, '&lt;').replace(/>/g, '&gt;');

    // Convertir **bold** a <strong>
    formatted = formatted.replace(/\*\*(.+?)\*\*/g, '<strong class="font-bold">$1</strong>');

    // Convertir *italic* a <em>
    formatted = formatted.replace(/\*(.+?)\*/g, '<em class="italic">$1</em>');

    // Convertir bullet points (•)
    formatted = formatted.replace(/^[•\-\*]\s+(.+)$/gm, '<div class="ml-4 my-1 flex gap-2"><span class="text-primary-600">•</span><span class="flex-1">$1</span></div>');

    // Convertir numbered lists
    formatted = formatted.replace(/^(\d+)\.\s+(.+)$/gm, '<div class="ml-4 my-1 flex gap-2"><span class="text-primary-600 font-semibold">$1.</span><span class="flex-1">$2</span></div>');

    // Convertir saltos de línea a <br>
    formatted = formatted.replace(/\n/g, '<br>');

    // Limpiar múltiples <br> seguidos
    formatted = formatted.replace(/(<br>\s*){3,}/g, '<br><br>');

    return formatted;
};

interface Message {
    id: string;
    type: 'user' | 'agent' | 'system';
    content: string;
    timestamp: Date;
    agentName?: string;
    agentIcon?: string;
}

interface AgentStep {
    name: string;
    icon: string;
    description: string;
    status: 'pending' | 'running' | 'completed';
    timestamp?: Date;
}

export const StreamingChatInterface = () => {
    const storeUserContext = useStore((s) => s.userContext);
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [agentSteps, setAgentSteps] = useState<AgentStep[]>([]);
    const [location, setLocation] = useState<LocationData | null>(null);
    const [locationLoading, setLocationLoading] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages, agentSteps]);

    // Get user location on mount
    useEffect(() => {
        const fetchLocation = async () => {
            setLocationLoading(true);
            try {
                let loc: LocationData | null = null;

                if (storeUserContext?.location?.city) {
                    loc = {
                        name: storeUserContext.location.city,
                        city: storeUserContext.location.city,
                        country: storeUserContext.location.country || '',
                        coordinates: {
                            lat: storeUserContext.location.latitude,
                            lng: storeUserContext.location.longitude
                        }
                    };
                }

                if (!loc) {
                    loc = await locationApi.getFullLocation();
                }

                setLocation(loc);

                // Add welcome message from assistant (sin mensaje de sistema de ubicación)
                const welcomeMessage: Message = {
                    id: `agent-welcome-${Date.now()}`,
                    type: 'agent',
                    content: `¡Hola! Soy tu asistente de viaje personal. ¿Qué te apetece hacer hoy? Estoy aquí para ayudarte en todo lo que puedas necesitar para tu próxima aventura.

¿Quieres explorar algún lugar en ${loc.city || loc.name} o estás pensando en un viaje más lejano?

Puedo ayudarte con:
• Recomendaciones de destinos
• Actividades según tus preferencias
• Planificación de presupuestos
• Mejor época para viajar`,
                    timestamp: new Date(),
                    agentName: 'Travel Assistant',
                    agentIcon: '🤖',
                };

                setMessages([welcomeMessage]);
            } catch (error) {
                console.error('Error getting location:', error);
            } finally {
                setLocationLoading(false);
            }
        };

        fetchLocation();
    }, []);

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();

        const messageText = input.trim();
        if (!messageText || isLoading) return;

        // Add user message
        const userMessage: Message = {
            id: `user-${Date.now()}`,
            type: 'user',
            content: messageText,
            timestamp: new Date(),
        };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        try {
            // Import travelApi
            const { travelApi } = await import('@/lib/api');

            // Prepare conversation history (last 10 messages)
            const conversationHistory = messages.slice(-10).map(msg => ({
                type: msg.type,
                content: msg.content,
                timestamp: msg.timestamp
            }));

            // Send natural chat message
            const response = await travelApi.sendChatMessage(messageText, location, conversationHistory);

            if (response.data.success) {
                // Add AI response
                const aiMessage: Message = {
                    id: `agent-${Date.now()}`,
                    type: 'agent',
                    content: response.data.response,
                    timestamp: new Date(),
                    agentName: 'Travel Assistant',
                    agentIcon: '🤖',
                };
                setMessages(prev => [...prev, aiMessage]);

                // Show agents used if available
                if (response.data.agents_used && response.data.agents_used.length > 0) {
                    const agentStepsFromResponse: AgentStep[] = response.data.agents_used.map((agentName: string) => {
                        // Map agent names to icons
                        const agentIcons: Record<string, string> = {
                            'Destination Finder': '🧳',
                            'Activity Planner': '🎯',
                            'Budget Optimizer': '💰',
                            'Approval Manager': '✅',
                            'Travel Optimizer': '📊'
                        };

                        return {
                            name: agentName,
                            icon: agentIcons[agentName] || '🤖',
                            description: `${agentName} processing...`,
                            status: 'completed' as const,
                            timestamp: new Date()
                        };
                    });
                    setAgentSteps(agentStepsFromResponse);
                }
            } else {
                throw new Error(response.data.error || 'Failed to get response');
            }
        } catch (error) {
            console.error('Chat error:', error);
            const errorMsg: Message = {
                id: `error-${Date.now()}`,
                type: 'system',
                content: `❌ Error: ${error instanceof Error ? error.message : 'Unknown error'}`,
                timestamp: new Date(),
            };
            setMessages(prev => [...prev, errorMsg]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="card-luxury p-6 h-[700px] flex flex-col">
            {/* Header */}
            <div className="flex items-center justify-between mb-4 pb-4 border-b border-neutral-200">
                <div className="flex items-center gap-3">
                    <div className="p-2 bg-gradient-to-br from-primary-500 to-primary-600 rounded-lg">
                        <Bot className="w-5 h-5 text-white" />
                    </div>
                    <div>
                        <h3 className="text-lg font-semibold text-neutral-800">
                            AI Travel Assistant
                        </h3>
                        <p className="text-xs text-neutral-600">Streaming Multi-Agent System</p>
                    </div>
                </div>

                {/* Location Display */}
                {locationLoading ? (
                    <div className="flex items-center gap-2 text-sm text-neutral-600">
                        <Loader2 className="w-4 h-4 animate-spin" />
                        <span>Getting location...</span>
                    </div>
                ) : location ? (
                    <div className="flex items-center gap-2 px-3 py-1.5 bg-primary-50 border border-primary-200 rounded-lg">
                        <MapPin className="w-4 h-4 text-primary-600" />
                        <span className="text-sm font-medium text-primary-700">
                            {location.city || location.name}, {location.country}
                        </span>
                    </div>
                ) : null}
            </div>

            {/* Agent Steps Progress */}
            {agentSteps.length > 0 && (
                <div className="mb-4 p-3 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border border-blue-200">
                    <div className="flex items-center gap-2 mb-2">
                        <Zap className="w-4 h-4 text-blue-600" />
                        <span className="text-sm font-semibold text-blue-700">
                            Agent Execution Pipeline
                        </span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                        {agentSteps.map((step, index) => (
                            <div
                                key={index}
                                className={`flex items-center gap-1.5 px-2 py-1 rounded text-xs font-medium transition-all ${step.status === 'completed'
                                    ? 'bg-green-100 text-green-700 border border-green-300'
                                    : step.status === 'running'
                                        ? 'bg-blue-100 text-blue-700 border border-blue-300 animate-pulse'
                                        : 'bg-gray-100 text-gray-600 border border-gray-300'
                                    }`}
                            >
                                <span>{step.icon}</span>
                                <span>{step.name}</span>
                                {step.status === 'completed' && (
                                    <CheckCircle2 className="w-3 h-3" />
                                )}
                                {step.status === 'running' && (
                                    <Loader2 className="w-3 h-3 animate-spin" />
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Messages */}
            <div className="flex-1 overflow-y-auto space-y-4 mb-4">
                {messages.length === 0 && (
                    <div className="text-center py-12">
                        <Bot className="w-16 h-16 mx-auto text-neutral-400 mb-4" />
                        <h4 className="text-lg font-semibold text-neutral-700 mb-2">
                            Cargando asistente...
                        </h4>
                        <p className="text-sm text-neutral-500 mb-4">
                            Detectando tu ubicación para personalizar las recomendaciones
                        </p>
                    </div>
                )}

                {messages.map(message => (
                    <div
                        key={message.id}
                        className={`flex items-start gap-3 ${message.type === 'user' ? 'flex-row-reverse' : ''
                            }`}
                    >
                        {/* Avatar */}
                        <div
                            className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${message.type === 'user'
                                ? 'bg-gradient-to-br from-primary-500 to-primary-600'
                                : message.type === 'agent'
                                    ? 'bg-gradient-to-br from-blue-500 to-purple-600'
                                    : 'bg-gradient-to-br from-gray-400 to-gray-500'
                                }`}
                        >
                            {message.type === 'user' ? (
                                <User className="w-4 h-4 text-white" />
                            ) : message.type === 'agent' ? (
                                <span className="text-sm">{message.agentIcon || '🤖'}</span>
                            ) : (
                                <Clock className="w-4 h-4 text-white" />
                            )}
                        </div>

                        {/* Message Bubble */}
                        <div
                            className={`flex-1 max-w-[80%] ${message.type === 'user' ? 'text-right' : ''
                                }`}
                        >
                            {message.agentName && (
                                <div className="text-xs font-semibold text-neutral-600 mb-1">
                                    {message.agentName}
                                </div>
                            )}
                            <div
                                className={`inline-block px-4 py-2 rounded-lg ${message.type === 'user'
                                    ? 'bg-gradient-to-r from-primary-500 to-primary-600 text-white'
                                    : message.type === 'agent'
                                        ? 'bg-white border border-neutral-200 text-neutral-800'
                                        : 'bg-neutral-100 border border-neutral-200 text-neutral-600 text-sm'
                                    }`}
                            >
                                {message.type === 'agent' ? (
                                    <div
                                        className="leading-relaxed"
                                        dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
                                    />
                                ) : (
                                    <span className="whitespace-pre-wrap">{message.content}</span>
                                )}
                            </div>
                            <div className="text-xs text-neutral-400 mt-1">
                                {message.timestamp.toLocaleTimeString()}
                            </div>
                        </div>
                    </div>
                ))}

                {isLoading && (
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                            <Loader2 className="w-4 h-4 text-white animate-spin" />
                        </div>
                        <div className="px-4 py-2 bg-white border border-neutral-200 rounded-lg">
                            <span className="text-neutral-600">Processing...</span>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input Form */}
            <form onSubmit={handleSubmit} className="flex gap-2">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Escribe tu pregunta aquí..."
                    disabled={isLoading}
                    className="flex-1 px-4 py-3 bg-white border border-neutral-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 disabled:bg-neutral-100 disabled:cursor-not-allowed"
                />
                <button
                    type="submit"
                    disabled={!input.trim() || isLoading}
                    className="px-6 py-3 bg-gradient-to-r from-primary-600 to-primary-700 text-white rounded-lg font-medium hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                >
                    <Send className="w-4 h-4" />
                    Enviar
                </button>
            </form>
        </div>
    );
};
