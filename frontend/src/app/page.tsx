'use client';

import { useState, useEffect } from 'react';
import { Plane, Sparkles, CheckCircle2, AlertCircle } from 'lucide-react';
import { SearchDestinations } from '@/components/SearchDestinations';
import { ActivitiesPanel } from '@/components/ActivitiesPanel';
import { HumanApprovalPanel } from '@/components/HumanApprovalPanel';
import { ExecutionMonitor } from '@/components/ExecutionMonitor';
import { ProgressiveFormPanel } from '@/components/ProgressiveFormPanel';
import { LangGraphFlow } from '@/components/LangGraphFlow';
import { StreamingChatInterface } from '@/components/StreamingChatInterface';
import { SystemStatusDashboard } from '@/components/SystemStatusDashboard';
import { ErrorBoundary } from '@/components/ErrorBoundary';
import { InteractiveGraphVisualization } from '@/components/InteractiveGraphVisualization';

export default function Home() {
    const [apiHealthy, setApiHealthy] = useState(false);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<'user' | 'developer'>('user');

    useEffect(() => {
        // Verificar si el API está disponible
        const checkHealth = async () => {
            try {
                const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/health`, {
                    method: 'GET',
                    signal: AbortSignal.timeout(3000) // Timeout de 3 segundos
                });

                if (response.ok) {
                    setApiHealthy(true);
                } else {
                    setApiHealthy(false);
                }
            } catch (error) {
                console.error('API no disponible:', error);
                setApiHealthy(false);
            } finally {
                setLoading(false);
            }
        };

        checkHealth();

        // Recheck cada 30 segundos
        const interval = setInterval(checkHealth, 30000);
        return () => clearInterval(interval);
    }, []);

    return (
        <main className="min-h-screen bg-gradient-calm">
            {/* Header Premium */}
            <header className="glass-effect sticky top-0 z-50 border-b border-white/20">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-4 animate-fade-in">
                            <div className="p-3 bg-gradient-to-br from-primary-500 to-primary-700 rounded-2xl shadow-luxury">
                                <Plane className="w-8 h-8 text-white" />
                            </div>
                            <div>
                                <h1 className="text-3xl font-display font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-accent-600">
                                    Travel Assistant
                                </h1>
                                <p className="text-sm text-neutral-600 font-medium flex items-center gap-2 mt-1">
                                    <Sparkles className="w-4 h-4 text-luxury-500" />
                                    Powered by AI & LangGraph
                                </p>
                            </div>
                        </div>
                        <div className="flex items-center gap-3 animate-fade-in">
                            {loading ? (
                                <div className="flex items-center gap-2 px-4 py-2 bg-white/50 rounded-full">
                                    <div className="w-2 h-2 bg-primary-500 rounded-full animate-pulse" />
                                    <span className="text-sm font-medium text-neutral-700">Conectando...</span>
                                </div>
                            ) : apiHealthy ? (
                                <div className="flex items-center gap-2 px-4 py-2 bg-green-50 border border-green-200 rounded-full shadow-soft">
                                    <CheckCircle2 className="w-4 h-4 text-green-600" />
                                    <span className="text-sm font-semibold text-green-700">API Activa</span>
                                </div>
                            ) : (
                                <div className="flex items-center gap-2 px-4 py-2 bg-red-50 border border-red-200 rounded-full shadow-soft">
                                    <AlertCircle className="w-4 h-4 text-red-600" />
                                    <span className="text-sm font-semibold text-red-700">Sin Conexión</span>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </header>

            {/* Hero Section */}
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                <div className="text-center mb-12 animate-slide-up">
                    <h2 className="title-luxury mb-4">
                        Planifica tu Viaje Perfecto
                    </h2>
                    <p className="text-xl text-neutral-600 max-w-2xl mx-auto font-light">
                        Descubre destinos increíbles, actividades únicas y experiencias personalizadas
                        con la ayuda de inteligencia artificial avanzada
                    </p>
                </div>

                {!apiHealthy && !loading && (
                    <div className="mb-8 p-6 glass-effect border-l-4 border-luxury-500 rounded-xl animate-slide-in">
                        <div className="flex items-start gap-3">
                            <AlertCircle className="w-6 h-6 text-luxury-600 flex-shrink-0 mt-0.5" />
                            <div>
                                <h4 className="font-semibold text-neutral-800 mb-1">Servicio Temporalmente No Disponible</h4>
                                <p className="text-sm text-neutral-600">
                                    No se puede conectar con la API en{' '}
                                    <code className="px-2 py-1 bg-neutral-100 rounded text-xs">
                                        {process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}
                                    </code>
                                    . Por favor, verifica que el backend esté ejecutándose.
                                </p>
                            </div>
                        </div>
                    </div>
                )}

                {/* Tab Navigation */}
                <div className="mb-8 flex items-center gap-4 border-b border-neutral-200 pb-2">
                    <button
                        onClick={() => setActiveTab('user')}
                        className={`px-6 py-3 font-semibold rounded-t-lg transition-all ${activeTab === 'user'
                            ? 'bg-gradient-to-r from-primary-500 to-primary-600 text-white shadow-lg'
                            : 'text-neutral-600 hover:text-neutral-800 hover:bg-neutral-100'
                            }`}
                    >
                        ✈️ Travel Planning
                    </button>
                    <button
                        onClick={() => setActiveTab('developer')}
                        className={`px-6 py-3 font-semibold rounded-t-lg transition-all ${activeTab === 'developer'
                            ? 'bg-gradient-to-r from-purple-500 to-blue-600 text-white shadow-lg'
                            : 'text-neutral-600 hover:text-neutral-800 hover:bg-neutral-100'
                            }`}
                    >
                        ⚙️ Developer View
                    </button>
                </div>

                {/* User Experience Tab */}
                {activeTab === 'user' && (
                    <div className="space-y-8">
                        {/* Section 1: AI Chat Interface */}
                        <ErrorBoundary>
                            <section className="animate-slide-up">
                                <StreamingChatInterface />
                            </section>
                        </ErrorBoundary>

                        {/* Section 2: Progressive Form */}
                        <section className="animate-slide-up" style={{ animationDelay: '0.1s' }}>
                            <ProgressiveFormPanel />
                        </section>

                        {/* Section 3: Search Destinations */}
                        <section className="animate-slide-up" style={{ animationDelay: '0.2s' }}>
                            <SearchDestinations />
                        </section>

                        {/* Section 4: Activities */}
                        <section className="animate-slide-up" style={{ animationDelay: '0.3s' }}>
                            <ActivitiesPanel />
                        </section>
                    </div>
                )}

                {/* Developer/Admin View Tab */}
                {activeTab === 'developer' && (
                    <div className="space-y-8">
                        {/* Section 1: System Status */}
                        <ErrorBoundary>
                            <section className="animate-slide-up">
                                <SystemStatusDashboard />
                            </section>
                        </ErrorBoundary>

                        {/* Section 2: Interactive Graph Visualization */}
                        <ErrorBoundary>
                            <section className="animate-slide-up" style={{ animationDelay: '0.1s' }}>
                                <InteractiveGraphVisualization />
                            </section>
                        </ErrorBoundary>

                        {/* Section 3: LangGraph Flow Animation */}
                        <ErrorBoundary>
                            <section className="animate-slide-up" style={{ animationDelay: '0.2s' }}>
                                <LangGraphFlow />
                            </section>
                        </ErrorBoundary>

                        {/* Section 4: Human Approval Panel */}
                        <section className="animate-slide-up" style={{ animationDelay: '0.3s' }}>
                            <HumanApprovalPanel />
                        </section>

                        {/* Section 5: Execution Monitor */}
                        <section className="animate-slide-up" style={{ animationDelay: '0.4s' }}>
                            <ExecutionMonitor />
                        </section>
                    </div>
                )}

                {/* Premium Footer Info */}
                <div className="mt-16 card-luxury p-8 animate-fade-in" style={{ animationDelay: '0.5s' }}>
                    <div className="flex items-start gap-4">
                        <div className="p-3 bg-gradient-to-br from-accent-500 to-accent-600 rounded-xl shadow-luxury">
                            <Sparkles className="w-6 h-6 text-white" />
                        </div>
                        <div className="flex-1">
                            <h3 className="text-2xl font-display font-semibold text-neutral-800 mb-4">
                                Tecnología de Última Generación
                            </h3>
                            <div className="grid md:grid-cols-2 gap-6">
                                <div>
                                    <h4 className="font-semibold text-neutral-700 mb-2 flex items-center gap-2">
                                        <div className="w-1.5 h-1.5 bg-primary-500 rounded-full"></div>
                                        Stack Tecnológico
                                    </h4>
                                    <ul className="space-y-1 text-sm text-neutral-600">
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-primary-500" />
                                            LangGraph para agentes AI
                                        </li>
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-primary-500" />
                                            OpenAI GPT-4 / Grok xAI
                                        </li>
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-primary-500" />
                                            FastAPI Backend
                                        </li>
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-primary-500" />
                                            Next.js 14 & React 18
                                        </li>
                                    </ul>
                                </div>
                                <div>
                                    <h4 className="font-semibold text-neutral-700 mb-2 flex items-center gap-2">
                                        <div className="w-1.5 h-1.5 bg-accent-500 rounded-full"></div>
                                        Características Destacadas
                                    </h4>
                                    <ul className="space-y-1 text-sm text-neutral-600">
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-accent-500" />
                                            Búsqueda inteligente de destinos
                                        </li>
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-accent-500" />
                                            Recomendaciones personalizadas
                                        </li>
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-accent-500" />
                                            Human-in-the-loop approval
                                        </li>
                                        <li className="flex items-center gap-2">
                                            <CheckCircle2 className="w-4 h-4 text-accent-500" />
                                            Monitoreo en tiempo real
                                        </li>
                                    </ul>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </main>
    );
}
