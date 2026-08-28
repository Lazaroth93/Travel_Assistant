'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { Plane, Sparkles, CheckCircle2, AlertCircle, Code2 } from 'lucide-react';
import { ProgressiveFormPanel } from '@/components/ProgressiveFormPanel';
import { ErrorBoundary } from '@/components/ErrorBoundary';

export default function Home() {
    const [apiHealthy, setApiHealthy] = useState(false);
    const [loading, setLoading] = useState(true);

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
            {/* Header */}
            <header className="glass-effect sticky top-0 z-50 border-b border-white/20">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-4 animate-fade-in">
                            <div className="p-3 bg-gradient-to-br from-primary-500 to-primary-700 rounded-2xl shadow-luxury">
                                <Plane className="w-8 h-8 text-white" />
                            </div>
                            <div>
                                <h1 className="text-2xl sm:text-3xl font-display font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-accent-600">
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

            <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
                {/* Hero del producto */}
                <div className="text-center mb-8 sm:mb-12 animate-slide-up">
                    <h2 className="text-3xl sm:text-4xl font-playfair font-bold text-neutral-800 mb-3">
                        Tu Planificador de Viajes
                    </h2>
                    <p className="text-base sm:text-xl text-neutral-600 max-w-2xl mx-auto font-light">
                        Comparte tu ubicación y preferencias para que la IA diseñe tu próxima aventura.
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

                {/* Planificador (vista única de usuario) */}
                <ErrorBoundary>
                    <ProgressiveFormPanel />
                </ErrorBoundary>

                {/* Footer del producto */}
                <div className="mt-16 flex flex-col sm:flex-row items-center justify-between gap-4 pt-6 border-t border-neutral-200 animate-fade-in">
                    <p className="text-sm text-neutral-500">
                        © {new Date().getFullYear()} Travel Assistant · Tu viaje, planificado con IA
                    </p>
                    <Link
                        href="/demo"
                        className="inline-flex items-center gap-2 text-sm font-medium text-neutral-600 hover:text-primary-600 transition-colors group"
                    >
                        <Code2 className="w-4 h-4 group-hover:rotate-12 transition-transform" />
                        Poder tecnológico → ver demo técnica
                    </Link>
                </div>
            </div>
        </main>
    );
}
