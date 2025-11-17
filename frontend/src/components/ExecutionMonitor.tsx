'use client';

import { useState } from 'react';
import { Zap } from 'lucide-react';
import { useAppStore } from '@/lib/store';

export const ExecutionMonitor: React.FC = () => {
    const { executionLog, clearExecutionLog } = useAppStore();
    const [showDetails, setShowDetails] = useState<number | null>(null);

    return (
        <div className="w-full">
            <div className="p-6 bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg">
                <div className="flex items-center justify-between mb-4">
                    <h2 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
                        <Zap className="w-6 h-6" />
                        Monitor de Ejecución
                    </h2>
                    {executionLog.length > 0 && (
                        <button
                            onClick={clearExecutionLog}
                            className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors text-sm"
                        >
                            Limpiar Log
                        </button>
                    )}
                </div>

                {executionLog.length === 0 ? (
                    <div className="p-4 text-center text-gray-500">
                        <p>No hay ejecuciones registradas. Comienza a interactuar con el asistente.</p>
                    </div>
                ) : (
                    <div className="space-y-2">
                        {executionLog.map((log, index) => (
                            <div
                                key={index}
                                className="p-3 bg-white border border-gray-200 rounded-lg"
                            >
                                <button
                                    onClick={() => setShowDetails(showDetails === index ? null : index)}
                                    className="w-full text-left flex items-center justify-between hover:bg-gray-50 p-2 rounded"
                                >
                                    <div>
                                        <span className="font-semibold text-gray-800">{log.action}</span>
                                        <span className="text-xs text-gray-500 ml-2">
                                            {new Date(log.timestamp).toLocaleTimeString()}
                                        </span>
                                    </div>
                                    <span className="text-gray-500">
                                        {showDetails === index ? '▼' : '▶'}
                                    </span>
                                </button>

                                {showDetails === index && (
                                    <div className="mt-2 p-3 bg-gray-50 rounded text-sm">
                                        <pre className="text-xs text-gray-700 overflow-auto">
                                            {JSON.stringify(
                                                { ...log, timestamp: undefined },
                                                null,
                                                2
                                            )}
                                        </pre>
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
};
