'use client';

import React, { useState, useEffect } from 'react';
import { Activity } from 'lucide-react';
import { travelApi } from '@/lib/api';
import { useAppStore } from '@/lib/store';

interface Activity {
    activity: string;
    duration: string;
    cost: string;
    type: string;
}

export const ActivitiesPanel: React.FC = () => {
    const [destination, setDestination] = useState('');
    const [activityType, setActivityType] = useState('');
    const [activities, setActivities] = useState<Activity[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    const { currentDestination, addExecutionLog } = useAppStore();

    useEffect(() => {
        if (currentDestination) {
            setDestination(currentDestination);
        }
    }, [currentDestination]);

    const handleGetActivities = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setError('');

        try {
            const response = await travelApi.getActivities(destination, activityType || undefined);
            const data = response.data.data;

            setActivities(data.activities || []);
            addExecutionLog({
                action: 'get_activities',
                destination,
                activity_type: activityType,
                results_found: data.total,
                timestamp: new Date().toISOString(),
            });
        } catch (err: any) {
            setError(err.message || 'Error al obtener actividades');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="w-full">
            <form onSubmit={handleGetActivities} className="space-y-4 p-6 bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg">
                <h2 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
                    <Activity className="w-6 h-6" />
                    Actividades en el Destino
                </h2>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <input
                        type="text"
                        placeholder="Nombre del destino..."
                        value={destination}
                        onChange={(e) => setDestination(e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                        required
                    />

                    <select
                        value={activityType}
                        onChange={(e) => setActivityType(e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                    >
                        <option value="">Todos los tipos</option>
                        <option value="cultural">Cultural</option>
                        <option value="leisure">Ocio</option>
                        <option value="dining">Gastronomía</option>
                        <option value="entertainment">Entretenimiento</option>
                        <option value="sightseeing">Turismo</option>
                        <option value="walking">Caminatas</option>
                        <option value="shopping">Compras</option>
                    </select>

                    <button
                        type="submit"
                        disabled={isLoading}
                        className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400 transition-colors font-semibold"
                    >
                        {isLoading ? 'Cargando...' : 'Obtener Actividades'}
                    </button>
                </div>

                {error && (
                    <div className="p-3 bg-red-100 border border-red-400 text-red-700 rounded-lg">
                        {error}
                    </div>
                )}
            </form>

            {activities.length > 0 && (
                <div className="mt-6 space-y-3">
                    <h3 className="text-lg font-bold text-gray-800">
                        Actividades encontradas: {activities.length}
                    </h3>
                    {activities.map((activity, index) => (
                        <div
                            key={index}
                            className="p-4 border border-gray-200 rounded-lg bg-white hover:shadow-md transition-shadow"
                        >
                            <h4 className="font-bold text-gray-800 mb-2">{activity.activity}</h4>
                            <div className="grid grid-cols-3 gap-4 text-sm text-gray-600">
                                <div>
                                    <strong>Duración:</strong> {activity.duration}
                                </div>
                                <div>
                                    <strong>Costo:</strong> {activity.cost}
                                </div>
                                <div>
                                    <strong>Tipo:</strong> <span className="capitalize">{activity.type}</span>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};
