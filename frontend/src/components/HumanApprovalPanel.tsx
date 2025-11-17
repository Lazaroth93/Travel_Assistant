'use client';

import React, { useState } from 'react';
import { CheckCircle, XCircle } from 'lucide-react';
import { travelApi } from '@/lib/api';
import { useAppStore } from '@/lib/store';

export const HumanApprovalPanel: React.FC = () => {
    const [actionId, setActionId] = useState('');
    const [feedback, setFeedback] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const { addExecutionLog } = useAppStore();

    const handleApproval = async (approved: boolean) => {
        if (!actionId.trim()) {
            alert('Por favor ingresa un ID de acción');
            return;
        }

        setIsLoading(true);
        try {
            await travelApi.requestApproval(actionId, approved, feedback || undefined);

            addExecutionLog({
                action: 'human_approval',
                action_id: actionId,
                approved,
                feedback,
                timestamp: new Date().toISOString(),
            });

            // Limpiar formulario
            setActionId('');
            setFeedback('');
            alert(approved ? 'Acción aprobada' : 'Acción rechazada');
        } catch (error) {
            alert('Error al procesar la aprobación');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="w-full">
            <div className="p-6 bg-gradient-to-r from-orange-50 to-yellow-50 rounded-lg space-y-4">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">
                    🤝 Intervención Humana (Human-in-the-Loop)
                </h2>

                <div className="space-y-4">
                    <div>
                        <label className="block text-sm font-semibold text-gray-700 mb-2">
                            ID de Acción a Aprobar
                        </label>
                        <input
                            type="text"
                            placeholder="Ej: action_123, request_456..."
                            value={actionId}
                            onChange={(e) => setActionId(e.target.value)}
                            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-orange-500"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-semibold text-gray-700 mb-2">
                            Retroalimentación (Opcional)
                        </label>
                        <textarea
                            placeholder="Ingresa comentarios o razones de tu decisión..."
                            value={feedback}
                            onChange={(e) => setFeedback(e.target.value)}
                            rows={3}
                            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-orange-500"
                        />
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <button
                            onClick={() => handleApproval(true)}
                            disabled={isLoading}
                            className="flex items-center justify-center gap-2 px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400 transition-colors font-semibold"
                        >
                            <CheckCircle className="w-5 h-5" />
                            Aprobar
                        </button>
                        <button
                            onClick={() => handleApproval(false)}
                            disabled={isLoading}
                            className="flex items-center justify-center gap-2 px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-400 transition-colors font-semibold"
                        >
                            <XCircle className="w-5 h-5" />
                            Rechazar
                        </button>
                    </div>
                </div>

                <div className="p-3 bg-blue-100 border border-blue-400 text-blue-700 rounded-lg text-sm">
                    <strong>ℹ️ Nota:</strong> Este panel simula la intervención humana del agente. En un caso real,
                    el agente enviaría notificaciones y esperaría tu aprobación antes de ejecutar acciones críticas.
                </div>
            </div>
        </div>
    );
};
