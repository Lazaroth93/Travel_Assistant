'use client';



import React, { useState } from 'react';
import { Search } from 'lucide-react';
import { travelApi } from '@/lib/api';
import { useAppStore } from '@/lib/store';


export const SearchDestinations: React.FC = () => {
    const [query, setQuery] = useState('');
    const [budget, setBudget] = useState('');
    const [resultText, setResultText] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    const { addExecutionLog } = useAppStore();

    const handleSearch = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setError('');
        setResultText('');

        try {
            const response = await travelApi.searchDestinations(query, budget || undefined);
            const data = response.data.data;
            // Mostrar el string generado por el LLM
            setResultText(data.results || 'No se encontraron resultados.');
            addExecutionLog({
                action: 'search_destinations',
                query,
                budget,
                results_found: typeof data.results === 'string' ? undefined : data.count,
                timestamp: new Date().toISOString(),
            });
        } catch (err: any) {
            setError(err.message || 'Error al buscar destinos');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="w-full">
            <form onSubmit={handleSearch} className="space-y-4 p-6 card-gradient">
                <h2 className="subtitle-luxury flex items-center gap-2">
                    <Search className="w-6 h-6 text-primary-600" />
                    Buscar Destinos
                </h2>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <input
                        type="text"
                        placeholder="Ej: playa, montaña, cultural..."
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        className="input-luxury"
                        required
                    />

                    <select
                        value={budget}
                        onChange={(e) => setBudget(e.target.value)}
                        className="input-luxury"
                    >
                        <option value="">Seleccionar presupuesto...</option>
                        <option value="bajo">Bajo</option>
                        <option value="medio">Medio</option>
                        <option value="alto">Alto</option>
                    </select>

                    <button
                        type="submit"
                        disabled={isLoading}
                        className="btn-luxury"
                    >
                        {isLoading ? 'Buscando...' : 'Buscar'}
                    </button>
                </div>

                {error && (
                    <div className="p-3 bg-red-100 border border-red-400 text-red-700 rounded-lg">
                        {error}
                    </div>
                )}
            </form>

            {resultText && (
                <div className="mt-6 card-luxury p-6 animate-fade-in whitespace-pre-line text-neutral-800 text-base">
                    {resultText}
                </div>
            )}
        </div>
    );
};
