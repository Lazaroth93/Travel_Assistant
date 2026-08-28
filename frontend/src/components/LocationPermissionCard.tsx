'use client';

import { useState } from 'react';
import { AlertCircle, CheckCircle, Loader, MapPin } from 'lucide-react';
import { locationApi } from '@/lib/api';
import type { UserContext } from '@/lib/types';

// Mapeo de códigos de clima (Open-Meteo) a descripciones en español
const WEATHER_CODES: Record<number, string> = {
    0: 'Despejado', 1: 'Mayormente despejado', 2: 'Parcialmente nublado',
    3: 'Nublado', 45: 'Neblina', 48: 'Niebla',
    51: 'Llovizna ligera', 53: 'Llovizna', 55: 'Llovizna fuerte',
    61: 'Lluvia ligera', 63: 'Lluvia', 65: 'Lluvia fuerte',
    71: 'Nevada ligera', 73: 'Nevada', 75: 'Nevada fuerte',
    95: 'Tormenta'
};

// Determina la estación del año según el mes y el hemisferio
const getSeason = (month: number, latitude: number): string => {
    if (latitude >= 0) { // Hemisferio Norte
        if (month >= 3 && month <= 5) return 'Primavera';
        if (month >= 6 && month <= 8) return 'Verano';
        if (month >= 9 && month <= 11) return 'Otoño';
        return 'Invierno';
    } else { // Hemisferio Sur
        if (month >= 3 && month <= 5) return 'Otoño';
        if (month >= 6 && month <= 8) return 'Invierno';
        if (month >= 9 && month <= 11) return 'Primavera';
        return 'Verano';
    }
};

// Obtiene el clima real de Open-Meteo (API gratuita, sin key)
const getWeatherFromOpenMeteo = async (latitude: number, longitude: number) => {
    try {
        const weatherUrl = `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=auto`;
        const weatherResponse = await fetch(weatherUrl);

        if (weatherResponse.ok) {
            const weatherData = await weatherResponse.json();
            const current = weatherData.current || {};
            const weatherCode = current.weather_code || 0;
            const description = WEATHER_CODES[weatherCode] || 'Despejado';

            return {
                temperature: Math.round(current.temperature_2m || 20),
                description,
                humidity: current.relative_humidity_2m || 0,
                wind_speed: current.wind_speed_10m || 0
            };
        }
    } catch (error) {
        console.error('Error obteniendo clima de Open-Meteo:', error);
    }

    // Fallback si falla
    return {
        temperature: 20,
        description: 'Despejado',
        humidity: 50,
        wind_speed: 0
    };
};

interface LocationPermissionCardProps {
    onComplete: (context: UserContext) => void;
    className?: string;
}

export function LocationPermissionCard({ onComplete, className }: LocationPermissionCardProps) {
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [locationDetected, setLocationDetected] = useState<string | null>(null);

    // Solicitar permiso de ubicación
    const requestLocationPermission = async () => {
        setLoading(true);
        setError(null);

        try {
            if (!navigator.geolocation) {
                throw new Error('Geolocalización no soportada por el navegador');
            }

            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    const { latitude, longitude, accuracy } = position.coords;

                    console.log('📍 Coordenadas obtenidas:', { latitude, longitude, accuracy: `${accuracy}m` });
                    setLocationDetected(`📍 Detectando tu ubicación... (precisión: ${Math.round(accuracy)}m)`);

                    // Intentar obtener contexto completo del backend
                    try {
                        const data = await locationApi.getUserContext(latitude, longitude);

                        if (data.success) {
                            const city = data.context?.location?.city;
                            const country = data.context?.location?.country;
                            if (city && country) {
                                setLocationDetected(`📍 Ubicación detectada: ${city}, ${country}`);
                            } else if (city) {
                                setLocationDetected(`📍 Ubicación detectada: ${city}`);
                            } else {
                                setLocationDetected('📍 Ubicación detectada correctamente');
                            }
                            setTimeout(() => onComplete(data.context as UserContext), 1500);
                        }
                    } catch (err) {
                        console.error('Backend no disponible, usando geocodificación directa:', err);

                        // Modo degradado: OpenStreetMap Nominatim para ciudad/país
                        try {
                            const geocodeUrl = `https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}&zoom=18&addressdetails=1&accept-language=es`;
                            const geocodeResponse = await fetch(geocodeUrl, {
                                headers: { 'User-Agent': 'TravelAssistant/1.0' }
                            });

                            if (geocodeResponse.ok) {
                                const geocodeData = await geocodeResponse.json();
                                const address = geocodeData.address || {};

                                console.log('🗺️ Geocodificación completa:', address);

                                const city = address.city ||
                                    address.town ||
                                    address.village ||
                                    address.municipality ||
                                    address.suburb ||
                                    address.neighbourhood ||
                                    address.hamlet ||
                                    'Tu ubicación';

                                const country = address.country || 'Tu país';
                                const displayName = geocodeData.display_name || 'Ubicación desconocida';
                                console.log('📍 Ubicación detectada:', displayName);

                                const weather = await getWeatherFromOpenMeteo(latitude, longitude);
                                const season = getSeason(new Date().getMonth() + 1, latitude);

                                setLocationDetected(`📍 Ubicación detectada: ${city}, ${country}`);

                                setTimeout(() => onComplete({
                                    location: {
                                        latitude,
                                        longitude,
                                        city,
                                        country,
                                        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone
                                    },
                                    weather,
                                    time: new Date().toISOString(),
                                    season
                                }), 1500);
                            } else {
                                throw new Error('Geocodificación falló');
                            }
                        } catch (geocodeErr) {
                            console.error('Error en geocodificación:', geocodeErr);

                            const weather = await getWeatherFromOpenMeteo(latitude, longitude);
                            const season = getSeason(new Date().getMonth() + 1, latitude);

                            setLocationDetected('📍 Ubicación detectada correctamente');

                            setTimeout(() => onComplete({
                                location: {
                                    latitude,
                                    longitude,
                                    city: 'Tu ubicación',
                                    country: 'Tu país',
                                    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone
                                },
                                weather,
                                time: new Date().toISOString(),
                                season
                            }), 1500);
                        }
                    }

                    setLoading(false);
                },
                (geolocationError) => {
                    console.error('Error de geolocalización:', geolocationError);
                    setError('Permiso de ubicación denegado. Usando ubicación predeterminada.');
                    fetchUserContextByIP();
                },
                {
                    enableHighAccuracy: true,
                    timeout: 60000,
                    maximumAge: 0
                }
            );
        } catch (err) {
            setError('Error al solicitar ubicación');
            fetchUserContextByIP();
        }
    };

    // Obtener ubicación por IP (backup)
    const fetchUserContextByIP = async () => {
        setLoading(true);

        // Primero intentar con el backend
        try {
            const data = await locationApi.getUserContext();

            if (data.success) {
                setLoading(false);
                onComplete(data.context as UserContext);
                return;
            }
        } catch (backendError) {
            console.log('Backend no disponible, intentando geolocalización por IP...');
        }

        // Si el backend no está disponible, usar API pública de geolocalización por IP
        try {
            const ipApiResponse = await fetch('https://ipapi.co/json/');

            if (ipApiResponse.ok) {
                const ipData = await ipApiResponse.json();
                const latitude = ipData.latitude || 40.4168;
                const longitude = ipData.longitude || -3.7038;

                const weather = await getWeatherFromOpenMeteo(latitude, longitude);
                const season = getSeason(new Date().getMonth() + 1, latitude);

                setLocationDetected(`📍 Ubicación detectada por IP: ${ipData.city}, ${ipData.country_name}`);

                setTimeout(() => onComplete({
                    location: {
                        latitude,
                        longitude,
                        city: ipData.city || 'Madrid',
                        country: ipData.country_name || 'España',
                        timezone: ipData.timezone || 'Europe/Madrid'
                    },
                    weather,
                    time: new Date().toISOString(),
                    season
                }), 1500);
            } else {
                throw new Error('IP API falló');
            }
        } catch (ipError) {
            console.error('Error obteniendo ubicación por IP:', ipError);

            // Último fallback: ubicación por defecto (Madrid) con clima real
            const weather = await getWeatherFromOpenMeteo(40.4168, -3.7038);

            setError('Usando ubicación por defecto: Madrid, España');
            setTimeout(() => {
                setError(null);
                onComplete({
                    location: {
                        latitude: 40.4168,
                        longitude: -3.7038,
                        city: 'Madrid',
                        country: 'España',
                        timezone: 'Europe/Madrid'
                    },
                    weather,
                    time: new Date().toISOString(),
                    season: getSeason(new Date().getMonth() + 1, 40.4168)
                });
            }, 2000);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className={`w-full max-w-2xl mx-auto p-5 sm:p-8 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 rounded-2xl shadow-2xl border border-amber-500/20 ${className || ''}`}>
            <div className="text-center">
                <div className="mb-6">
                    <MapPin className="w-12 h-12 sm:w-16 sm:h-16 text-amber-400 mx-auto mb-4" />
                    <h2 className="text-2xl sm:text-3xl font-playfair font-bold text-amber-50 mb-2">
                        Personaliza tu Experiencia
                    </h2>
                    <p className="text-slate-300 text-base sm:text-lg">
                        Para ofrecerte las mejores recomendaciones, necesitamos conocer tu ubicación y clima actual
                    </p>
                </div>

                {locationDetected && !error && (
                    <div className="mb-6 p-4 bg-green-500/10 border border-green-500/30 rounded-lg flex items-center gap-2 text-green-400 animate-fade-in">
                        <CheckCircle className="w-5 h-5" />
                        <p className="text-sm font-semibold">{locationDetected}</p>
                    </div>
                )}

                {error && (
                    <div className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-lg flex items-center gap-2 text-red-400">
                        <AlertCircle className="w-5 h-5" />
                        <p className="text-sm">{error}</p>
                    </div>
                )}

                <div className="bg-slate-700/50 rounded-lg p-5 sm:p-6 mb-6 text-left">
                    <h3 className="text-amber-300 font-semibold mb-3">¿Por qué necesitamos tu ubicación?</h3>
                    <ul className="space-y-2 text-slate-300 text-sm">
                        <li className="flex items-start gap-2">
                            <CheckCircle className="w-4 h-4 text-green-400 mt-0.5 flex-shrink-0" />
                            <span>Recomendaciones basadas en tu clima actual</span>
                        </li>
                        <li className="flex items-start gap-2">
                            <CheckCircle className="w-4 h-4 text-green-400 mt-0.5 flex-shrink-0" />
                            <span>Destinos con mejor época de visita según tu temporada</span>
                        </li>
                        <li className="flex items-start gap-2">
                            <CheckCircle className="w-4 h-4 text-green-400 mt-0.5 flex-shrink-0" />
                            <span>Información relevante sobre diferencias horarias</span>
                        </li>
                        <li className="flex items-start gap-2">
                            <CheckCircle className="w-4 h-4 text-green-400 mt-0.5 flex-shrink-0" />
                            <span>Contexto enriquecido para el asistente de IA</span>
                        </li>
                    </ul>
                </div>

                <button
                    onClick={requestLocationPermission}
                    disabled={loading}
                    className="w-full py-4 bg-amber-500 text-slate-900 rounded-lg font-bold text-base sm:text-lg hover:bg-amber-400 transition flex items-center justify-center gap-3 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    {loading ? (
                        <>
                            <Loader className="w-5 h-5 animate-spin" />
                            Obteniendo ubicación...
                        </>
                    ) : (
                        <>
                            <MapPin className="w-5 h-5" />
                            Permitir Acceso a Ubicación
                        </>
                    )}
                </button>

                <button
                    onClick={fetchUserContextByIP}
                    disabled={loading}
                    className="w-full mt-3 py-3 bg-slate-700 text-amber-50 rounded-lg font-medium hover:bg-slate-600 transition disabled:opacity-50"
                >
                    Usar ubicación aproximada (por IP)
                </button>
            </div>
        </div>
    );
}