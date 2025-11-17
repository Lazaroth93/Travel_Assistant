'use client';

import { useState, useEffect } from 'react';
import { Send, MapPin, Cloud, Clock, Loader, AlertCircle, CheckCircle } from 'lucide-react';
import { locationApi } from '@/lib/api';

// Función para renderizar Markdown con formato rico
const renderMarkdown = (text: string) => {
    let formatted = text;

    // Escapar HTML para seguridad
    formatted = formatted.replace(/</g, '&lt;').replace(/>/g, '&gt;');

    // Convertir **bold** a <strong>
    formatted = formatted.replace(/\*\*(.+?)\*\*/g, '<strong class="font-bold text-amber-300">$1</strong>');

    // Convertir *italic* o _italic_ a <em>
    formatted = formatted.replace(/\*(.+?)\*/g, '<em class="italic text-amber-200">$1</em>');
    formatted = formatted.replace(/_(.+?)_/g, '<em class="italic text-amber-200">$1</em>');

    // Convertir ### Títulos
    formatted = formatted.replace(/^###\s+(.+)$/gm, '<h3 class="text-base font-bold text-amber-300 mt-3 mb-2">$1</h3>');
    formatted = formatted.replace(/^##\s+(.+)$/gm, '<h2 class="text-lg font-bold text-amber-300 mt-3 mb-2">$1</h2>');
    formatted = formatted.replace(/^#\s+(.+)$/gm, '<h1 class="text-xl font-bold text-amber-300 mt-3 mb-2">$1</h1>');

    // Convertir bullet points (•, -, *)
    formatted = formatted.replace(/^[•\-\*]\s+(.+)$/gm, '<div class="ml-4 my-1 flex gap-2"><span class="text-amber-400">•</span><span class="flex-1">$1</span></div>');

    // Convertir numbered lists
    formatted = formatted.replace(/^(\d+)\.\s+(.+)$/gm, '<div class="ml-4 my-1 flex gap-2"><span class="text-amber-400 font-semibold">$1.</span><span class="flex-1">$2</span></div>');

    // Separar por saltos de línea dobles (párrafos)
    const paragraphs = formatted.split('\n\n');
    formatted = paragraphs.map(p => {
        if (p.trim().startsWith('<div class="ml-4') || p.trim().startsWith('<h')) {
            return p; // Ya tiene formato
        }
        return p.trim() ? `<div class="my-2">${p}</div>` : '';
    }).join('');

    // Convertir saltos de línea simples a <br>
    formatted = formatted.replace(/\n/g, '<br>');

    // Limpiar múltiples <br> seguidos
    formatted = formatted.replace(/(<br>\s*){3,}/g, '<br><br>');

    return formatted;
};

interface UserContext {
    location: {
        latitude: number;
        longitude: number;
        city?: string;
        country?: string;
        timezone?: string;
    };
    weather: {
        temperature: number;
        description: string;
        humidity: number;
        wind_speed: number;
    };
    time: string;
    season: string;
}

interface FormData {
    travel_purpose: string;
    activity_preferences: string[];
    num_travelers: number;
    group_type: string;
    age_group: string;
    dietary_restrictions: string;
    mobility_restrictions: string;
}

interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
    timestamp: string;
}

export function ProgressiveFormPanel() {
    const [step, setStep] = useState<number | 'chat'>(0); // 0 = permiso ubicación, 1 = elegir flujo, 2-5 = formulario, 6 = resultados, 'chat' = modo chat directo
    const [loading, setLoading] = useState(false);
    const [userContext, setUserContext] = useState<UserContext | null>(null);
    const [recommendations, setRecommendations] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);
    const [locationDetected, setLocationDetected] = useState<string | null>(null);
    const [flowMode, setFlowMode] = useState<'form' | 'chat' | null>(null); // Nuevo: modo de flujo seleccionado

    // Chat integrado
    const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
    const [chatInput, setChatInput] = useState('');
    const [chatLoading, setChatLoading] = useState(false);

    // Human-in-the-Loop states
    const [messageCount, setMessageCount] = useState(0);
    const [showFeedbackModal, setShowFeedbackModal] = useState(false);
    const [feedbackRating, setFeedbackRating] = useState<number | null>(null);
    const [detectedDestination, setDetectedDestination] = useState<string | null>(null);
    const [showConfirmationModal, setShowConfirmationModal] = useState(false);
    const [conversationQuality, setConversationQuality] = useState<'good' | 'needs_improvement' | null>(null);

    // Formulario progresivo
    const [formData, setFormData] = useState<FormData>({
        travel_purpose: '',
        activity_preferences: [],
        num_travelers: 1,
        group_type: '',
        age_group: '',
        dietary_restrictions: '',
        mobility_restrictions: ''
    });

    // useEffect para saludo automático cuando llega al paso 5 (resultados con chat)
    useEffect(() => {
        if (step === 5 && chatMessages.length === 0 && userContext) {
            const city = userContext.location.city || 'tu ubicación';
            const welcomeMsg: ChatMessage = {
                role: 'assistant',
                content: `¡Hola! Soy tu asistente de viaje personal. ¿Qué te apetece hacer hoy? Estoy aquí para ayudarte en todo lo que puedas necesitar para tu próxima aventura.

¿Quieres explorar algún lugar en ${city} o estás pensando en un viaje más lejano?

Puedo ayudarte con:
• Recomendaciones de destinos
• Actividades según tus preferencias
• Planificación de presupuestos
• Mejor época para viajar`,
                timestamp: new Date().toISOString()
            };
            setChatMessages([welcomeMsg]);
        }
    }, [step, userContext, chatMessages.length]);

    // Función auxiliar para obtener clima de Open-Meteo (API gratuita)
    const getWeatherFromOpenMeteo = async (latitude: number, longitude: number) => {
        try {
            const weatherUrl = `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=auto`;
            const weatherResponse = await fetch(weatherUrl);

            if (weatherResponse.ok) {
                const weatherData = await weatherResponse.json();
                const current = weatherData.current || {};

                // Mapear códigos de clima a descripciones en español
                const weatherCodes: { [key: number]: string } = {
                    0: 'Despejado', 1: 'Mayormente despejado', 2: 'Parcialmente nublado',
                    3: 'Nublado', 45: 'Neblina', 48: 'Niebla',
                    51: 'Llovizna ligera', 53: 'Llovizna', 55: 'Llovizna fuerte',
                    61: 'Lluvia ligera', 63: 'Lluvia', 65: 'Lluvia fuerte',
                    71: 'Nevada ligera', 73: 'Nevada', 75: 'Nevada fuerte',
                    95: 'Tormenta'
                };

                const weatherCode = current.weather_code || 0;
                const description = weatherCodes[weatherCode] || 'Despejado';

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

    // Solicitar permiso de ubicación al montar el componente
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

                    // Mostrar mensaje temporal con precisión
                    setLocationDetected(`📍 Detectando tu ubicación... (precisión: ${Math.round(accuracy)}m)`);

                    // Intentar obtener contexto completo del backend
                    try {
                        const data = await locationApi.getUserContext(latitude, longitude);

                        if (data.success) {
                            setUserContext(data.context);
                            const city = data.context?.location?.city;
                            const country = data.context?.location?.country;
                            if (city && country) {
                                setLocationDetected(`📍 Ubicación detectada: ${city}, ${country}`);
                            } else if (city) {
                                setLocationDetected(`📍 Ubicación detectada: ${city}`);
                            } else {
                                setLocationDetected(`📍 Ubicación detectada correctamente`);
                            }
                            setTimeout(() => {
                                setStep(1);
                            }, 1500);
                        }
                    } catch (err) {
                        console.error('Backend no disponible, usando geocodificación directa:', err);

                        // Modo degradado: usar OpenStreetMap Nominatim para obtener ciudad/país
                        try {
                            // Usar zoom 18 para máxima precisión en la geocodificación inversa
                            const geocodeUrl = `https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}&zoom=18&addressdetails=1&accept-language=es`;
                            const geocodeResponse = await fetch(geocodeUrl, {
                                headers: { 'User-Agent': 'TravelAssistant/1.0' }
                            });

                            if (geocodeResponse.ok) {
                                const geocodeData = await geocodeResponse.json();
                                const address = geocodeData.address || {};

                                console.log('🗺️ Geocodificación completa:', address);

                                // Priorizar barrio/suburb para ubicaciones urbanas precisas
                                const city = address.city ||
                                    address.town ||
                                    address.village ||
                                    address.municipality ||
                                    address.suburb ||
                                    address.neighbourhood ||
                                    address.hamlet ||
                                    'Tu ubicación';

                                const country = address.country || 'Tu país';

                                // Información adicional para depuración
                                const displayName = geocodeData.display_name || 'Ubicación desconocida';
                                console.log('📍 Ubicación detectada:', displayName);

                                // Obtener clima de Open-Meteo
                                const weather = await getWeatherFromOpenMeteo(latitude, longitude);

                                // Determinar estación del año
                                const month = new Date().getMonth() + 1;
                                let season = 'Primavera';
                                if (latitude >= 0) { // Hemisferio Norte
                                    if (month >= 3 && month <= 5) season = 'Primavera';
                                    else if (month >= 6 && month <= 8) season = 'Verano';
                                    else if (month >= 9 && month <= 11) season = 'Otoño';
                                    else season = 'Invierno';
                                } else { // Hemisferio Sur
                                    if (month >= 3 && month <= 5) season = 'Otoño';
                                    else if (month >= 6 && month <= 8) season = 'Invierno';
                                    else if (month >= 9 && month <= 11) season = 'Primavera';
                                    else season = 'Verano';
                                }

                                setUserContext({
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
                                });

                                setLocationDetected(`📍 Ubicación detectada: ${city}, ${country}`);
                            } else {
                                throw new Error('Geocodificación falló');
                            }
                        } catch (geocodeErr) {
                            console.error('Error en geocodificación:', geocodeErr);

                            // Obtener al menos el clima aunque falle la geocodificación
                            const weather = await getWeatherFromOpenMeteo(latitude, longitude);

                            // Determinar estación del año
                            const month = new Date().getMonth() + 1;
                            let season = 'Primavera';
                            if (latitude >= 0) { // Hemisferio Norte
                                if (month >= 3 && month <= 5) season = 'Primavera';
                                else if (month >= 6 && month <= 8) season = 'Verano';
                                else if (month >= 9 && month <= 11) season = 'Otoño';
                                else season = 'Invierno';
                            } else { // Hemisferio Sur
                                if (month >= 3 && month <= 5) season = 'Otoño';
                                else if (month >= 6 && month <= 8) season = 'Invierno';
                                else if (month >= 9 && month <= 11) season = 'Primavera';
                                else season = 'Verano';
                            }

                            // Último fallback: solo coordenadas pero con clima real
                            setUserContext({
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
                            });
                            setLocationDetected(`📍 Ubicación detectada correctamente`);
                        }

                        setTimeout(() => {
                            setStep(1);
                        }, 1500);
                    }

                    setLoading(false);
                },
                (error) => {
                    console.error('Error de geolocalización:', error);
                    setError('Permiso de ubicación denegado. Usando ubicación predeterminada.');

                    // Intentar obtener ubicación por IP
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

    const fetchUserContextByIP = async () => {
        setLoading(true);

        // Primero intentar con el backend
        try {
            const data = await locationApi.getUserContext();

            if (data.success) {
                setUserContext(data.context);
                setStep(1);
                setLoading(false);
                return;
            }
        } catch (backendError) {
            console.log('Backend no disponible, intentando geolocalización por IP...');
        }

        // Si el backend no está disponible, intentar con API pública de geolocalización por IP
        try {
            const ipApiResponse = await fetch('https://ipapi.co/json/');

            if (ipApiResponse.ok) {
                const ipData = await ipApiResponse.json();
                const latitude = ipData.latitude || 40.4168;
                const longitude = ipData.longitude || -3.7038;

                // Obtener clima real de Open-Meteo
                const weather = await getWeatherFromOpenMeteo(latitude, longitude);

                // Determinar estación del año
                const month = new Date().getMonth() + 1;
                let season = 'Primavera';
                if (latitude >= 0) { // Hemisferio Norte
                    if (month >= 3 && month <= 5) season = 'Primavera';
                    else if (month >= 6 && month <= 8) season = 'Verano';
                    else if (month >= 9 && month <= 11) season = 'Otoño';
                    else season = 'Invierno';
                } else { // Hemisferio Sur
                    if (month >= 3 && month <= 5) season = 'Otoño';
                    else if (month >= 6 && month <= 8) season = 'Invierno';
                    else if (month >= 9 && month <= 11) season = 'Primavera';
                    else season = 'Verano';
                }

                setUserContext({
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
                });

                setLocationDetected(`📍 Ubicación detectada por IP: ${ipData.city}, ${ipData.country_name}`);
                setTimeout(() => {
                    setStep(1);
                }, 1500);
            } else {
                throw new Error('IP API falló');
            }
        } catch (ipError) {
            console.error('Error obteniendo ubicación por IP:', ipError);

            // Último fallback: ubicación por defecto (Madrid) con clima real
            const weather = await getWeatherFromOpenMeteo(40.4168, -3.7038);

            setUserContext({
                location: {
                    latitude: 40.4168,
                    longitude: -3.7038,
                    city: 'Madrid',
                    country: 'España',
                    timezone: 'Europe/Madrid'
                },
                weather,
                time: new Date().toISOString(),
                season: 'Otoño' // Noviembre en hemisferio norte
            });

            setError('Usando ubicación por defecto: Madrid, España');
            setTimeout(() => {
                setError(null);
                setStep(1);
            }, 2000);
        } finally {
            setLoading(false);
        }
    };

    const handleNext = () => {
        if (typeof step === 'number' && step < 4) setStep(step + 1);
    };

    const handlePrevious = () => {
        if (typeof step === 'number' && step > 2) setStep(step - 1);
    };

    const handleActivityToggle = (activity: string) => {
        setFormData(prev => ({
            ...prev,
            activity_preferences: prev.activity_preferences.includes(activity)
                ? prev.activity_preferences.filter(a => a !== activity)
                : [...prev.activity_preferences, activity]
        }));
    };

    const handleSubmit = async () => {
        setLoading(true);
        setError(null);

        try {
            // Construir contexto completo
            const context = {
                city: userContext?.location.city,
                country: userContext?.location.country,
                latitude: userContext?.location.latitude,
                longitude: userContext?.location.longitude,
                timezone: userContext?.location.timezone,
                weather: userContext?.weather,
                season: userContext?.season,
                travel_purpose: formData.travel_purpose,
                activity_preferences: formData.activity_preferences,
                num_travelers: formData.num_travelers,
                group_type: formData.group_type,
                age_group: formData.age_group,
                dietary_restrictions: formData.dietary_restrictions,
                mobility_restrictions: formData.mobility_restrictions
            };

            // Pedir información contextual + recomendaciones breves
            const response = await fetch('http://localhost:8000/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: `Dame información contextual sobre mi ubicación actual (${userContext?.location.city}, ${userContext?.location.country}) considerando el clima actual (${userContext?.weather.temperature}°C, ${userContext?.weather.description}) y la temporada (${userContext?.season}).

Luego, basándote en mis preferencias de viaje, dame exactamente 4 recomendaciones breves en formato de lista:
- Propósito: ${formData.travel_purpose}
- Actividades: ${formData.activity_preferences.join(', ')}
- Viajeros: ${formData.num_travelers} (${formData.group_type}, ${formData.age_group})

Formato de cada recomendación:
**[Nombre breve]**: [Frase descriptiva de máximo 15 palabras]

Haz las recomendaciones muy específicas y accionables.`,
                    location: {
                        city: userContext?.location.city,
                        country: userContext?.location.country,
                        latitude: userContext?.location.latitude,
                        longitude: userContext?.location.longitude
                    },
                    user_context: context
                })
            });

            const data = await response.json();

            if (data.success) {
                setRecommendations(data.response);
                setStep(5); // Avanzar al paso 5 con recomendaciones
            } else {
                throw new Error('Error al obtener recomendaciones');
            }
        } catch (error) {
            console.error('Error:', error);
            setError('Error al obtener recomendaciones. Intenta de nuevo.');
        } finally {
            setLoading(false);
        }
    };

    // Función auxiliar para detectar intención del usuario
    const detectUserIntention = (message: string): 'simple_query' | 'complex_planning' | 'destination_focus' => {
        const lowerMessage = message.toLowerCase();

        // Palabras clave para planificación compleja
        const complexKeywords = [
            'planifica', 'planear', 'itinerario completo', 'viaje completo',
            'recomendación detallada', 'plan de viaje', 'organizar viaje',
            'presupuesto detallado', 'todo incluido'
        ];

        // Palabras clave que indican enfoque en un destino específico
        const destinationKeywords = [
            'en', 'sobre', 'acerca de', 'más sobre', 'cuéntame de',
            'información de', 'detalles de', 'quiero ir a', 'voy a'
        ];

        if (complexKeywords.some(keyword => lowerMessage.includes(keyword))) {
            return 'complex_planning';
        }

        // Detectar si menciona repetidamente un lugar específico
        const cityMentions = (lowerMessage.match(/\b[A-Z][a-zá-ú]+(?:\s+[A-Z][a-zá-ú]+)*\b/g) || []).length;
        if (cityMentions > 0 && destinationKeywords.some(keyword => lowerMessage.includes(keyword))) {
            return 'destination_focus';
        }

        return 'simple_query';
    };

    // Función auxiliar para detectar destino mencionado
    const extractDestinationFromMessage = (message: string): string | null => {
        const lowerMessage = message.toLowerCase();

        // Lista de destinos comunes (puedes expandir esto)
        const commonDestinations = [
            'París', 'Londres', 'Roma', 'Barcelona', 'Madrid', 'Berlín', 'Amsterdam',
            'Tokyo', 'Nueva York', 'México', 'Cancún', 'Miami', 'Los Angeles',
            'Maldivas', 'Bali', 'Dubai', 'Tailandia', 'Japón', 'Italia', 'Francia'
        ];

        for (const destination of commonDestinations) {
            if (lowerMessage.includes(destination.toLowerCase())) {
                return destination;
            }
        }

        return null;
    };

    const handleChatSubmit = async () => {
        if (!chatInput.trim()) return;

        const userMessage: ChatMessage = {
            role: 'user',
            content: chatInput,
            timestamp: new Date().toISOString()
        };

        setChatMessages(prev => [...prev, userMessage]);
        const currentInput = chatInput;
        setChatInput('');
        setChatLoading(true);

        // Incrementar contador de mensajes
        const newMessageCount = messageCount + 1;
        setMessageCount(newMessageCount);

        // Detectar intención del usuario
        const intention = detectUserIntention(currentInput);

        // Detectar destino específico mencionado
        const mentionedDestination = extractDestinationFromMessage(currentInput);
        if (mentionedDestination) {
            setDetectedDestination(mentionedDestination);
        }

        try {
            // Construir contexto con toda la información del formulario
            const context = {
                city: userContext?.location.city,
                country: userContext?.location.country,
                latitude: userContext?.location.latitude,
                longitude: userContext?.location.longitude,
                timezone: userContext?.location.timezone,
                travel_purpose: formData.travel_purpose,
                activity_preferences: formData.activity_preferences,
                num_travelers: formData.num_travelers,
                group_type: formData.group_type,
                age_group: formData.age_group,
                dietary_restrictions: formData.dietary_restrictions,
                mobility_restrictions: formData.mobility_restrictions
            };

            // Decidir qué tipo de respuesta usar según la intención
            let enhancedMessage = currentInput;
            let useMultiAgent = false;

            if (intention === 'complex_planning') {
                // Usar sistema multi-agente para planificación compleja
                useMultiAgent = true;
                enhancedMessage = `${currentInput}

SOLICITUD ESPECIAL: El usuario requiere planificación detallada. Por favor usa el sistema multi-agente completo.`;
            } else {
                // Respuesta conversacional corta
                enhancedMessage = `${currentInput}

INSTRUCCIONES IMPORTANTES:
- Mantén tu respuesta CORTA y CONCISA (máximo 3-4 párrafos)
- Si das opciones o recomendaciones, lista MÁXIMO 4
- Ve directo al grano, sin introducciones largas
- Solo amplía si el usuario pide específicamente "más información" o "detalles"`;
            }

            const response = await fetch('http://localhost:8000/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: enhancedMessage,
                    location: {
                        city: userContext?.location.city,
                        country: userContext?.location.country,
                        latitude: userContext?.location.latitude,
                        longitude: userContext?.location.longitude
                    },
                    conversation_history: chatMessages.slice(-10).map(msg => ({
                        type: msg.role,
                        content: msg.content,
                        timestamp: msg.timestamp
                    })),
                    user_context: context,
                    use_multi_agent: useMultiAgent // Nuevo parámetro
                })
            });

            const data = await response.json();

            if (data.success) {
                const assistantMessage: ChatMessage = {
                    role: 'assistant',
                    content: data.response,
                    timestamp: new Date().toISOString()
                };
                setChatMessages(prev => [...prev, assistantMessage]);

                // ========== HUMAN-IN-THE-LOOP LOGIC ==========

                // 1. Solicitar feedback cada 6 mensajes del usuario
                if (newMessageCount % 6 === 0 && newMessageCount > 0) {
                    setTimeout(() => {
                        setShowFeedbackModal(true);
                    }, 2000); // Esperar 2 segundos después de la respuesta
                }

                // 2. Si se detectó un destino y el usuario sigue preguntando sobre él,
                //    ofrecer confirmación para generar plan completo
                if (detectedDestination && intention === 'destination_focus') {
                    // Contar cuántas veces ha mencionado ese destino
                    const destinationMentions = chatMessages.filter(msg =>
                        msg.content.toLowerCase().includes(detectedDestination.toLowerCase())
                    ).length;

                    if (destinationMentions >= 2) {
                        setTimeout(() => {
                            setShowConfirmationModal(true);
                        }, 3000); // Esperar 3 segundos
                    }
                }

                // 3. Si usamos multi-agente, siempre pedir feedback
                if (useMultiAgent) {
                    setTimeout(() => {
                        setShowFeedbackModal(true);
                    }, 2000);
                }

            } else {
                throw new Error('Error en la respuesta');
            }
        } catch (error) {
            console.error('Error:', error);
            const errorMessage: ChatMessage = {
                role: 'assistant',
                content: 'Lo siento, hubo un error al procesar tu mensaje. Por favor, intenta de nuevo.',
                timestamp: new Date().toISOString()
            };
            setChatMessages(prev => [...prev, errorMessage]);
        } finally {
            setChatLoading(false);
        }
    };

    const handleRecommendationSelect = async (recommendationText: string) => {
        // Inicializar el chat con el mensaje de selección
        const userMessage: ChatMessage = {
            role: 'user',
            content: `Cuéntame más sobre: ${recommendationText}`,
            timestamp: new Date().toISOString()
        };

        setChatMessages([userMessage]);
        setChatLoading(true);
        setRecommendations(null); // Ocultar recomendaciones

        try {
            const context = {
                city: userContext?.location.city,
                country: userContext?.location.country,
                latitude: userContext?.location.latitude,
                longitude: userContext?.location.longitude,
                timezone: userContext?.location.timezone,
                travel_purpose: formData.travel_purpose,
                activity_preferences: formData.activity_preferences,
                num_travelers: formData.num_travelers,
                group_type: formData.group_type,
                age_group: formData.age_group,
                dietary_restrictions: formData.dietary_restrictions,
                mobility_restrictions: formData.mobility_restrictions
            };

            const response = await fetch('http://localhost:8000/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: `Dame información detallada, actividades específicas, lugares imperdibles y consejos prácticos sobre: ${recommendationText}. Incluye información sobre alojamiento, gastronomía y presupuesto aproximado.`,
                    location: {
                        city: userContext?.location.city,
                        country: userContext?.location.country,
                        latitude: userContext?.location.latitude,
                        longitude: userContext?.location.longitude
                    },
                    user_context: context
                })
            });

            const data = await response.json();

            if (data.success) {
                const assistantMessage: ChatMessage = {
                    role: 'assistant',
                    content: data.response,
                    timestamp: new Date().toISOString()
                };
                setChatMessages(prev => [...prev, assistantMessage]);
            }
        } catch (error) {
            console.error('Error:', error);
        } finally {
            setChatLoading(false);
        }
    };

    // Pantalla de solicitud de permisos
    if (step === 0) {
        return (
            <div className="w-full max-w-2xl mx-auto p-8 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 rounded-2xl shadow-2xl border border-amber-500/20">
                <div className="text-center">
                    <div className="mb-6">
                        <MapPin className="w-16 h-16 text-amber-400 mx-auto mb-4" />
                        <h2 className="text-3xl font-playfair font-bold text-amber-50 mb-2">
                            Personaliza tu Experiencia
                        </h2>
                        <p className="text-slate-300 text-lg">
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

                    <div className="bg-slate-700/50 rounded-lg p-6 mb-6 text-left">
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
                        className="w-full py-4 bg-amber-500 text-slate-900 rounded-lg font-bold text-lg hover:bg-amber-400 transition flex items-center justify-center gap-3 disabled:opacity-50 disabled:cursor-not-allowed"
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

    // Mostrar recomendaciones si existen
    if (recommendations) {
        return (
            <div className="w-full max-w-4xl mx-auto p-8 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 rounded-2xl shadow-2xl border border-amber-500/20">
                <h2 className="text-3xl font-playfair font-bold text-amber-50 mb-6">
                    🎯 Tus Recomendaciones Personalizadas
                </h2>

                <div className="prose prose-invert prose-amber max-w-none">
                    <div className="bg-slate-700/50 rounded-lg p-6 whitespace-pre-wrap text-slate-200">
                        {recommendations}
                    </div>
                </div>

                <div className="flex gap-4 mt-6">
                    <button
                        onClick={() => {
                            setStep(5);
                            // Inicializar el chat con el contexto del formulario si no hay mensajes
                            if (chatMessages.length === 0 && userContext) {
                                const city = userContext.location.city || 'tu ubicación';
                                const welcomeMsg: ChatMessage = {
                                    role: 'assistant',
                                    content: `¡Hola! Soy tu asistente de viaje personal. ¿Qué te apetece hacer hoy? Estoy aquí para ayudarte en todo lo que puedas necesitar para tu próxima aventura.

¿Quieres explorar algún lugar en ${city} o estás pensando en un viaje más lejano?

Puedo ayudarte con:
• Recomendaciones de destinos
• Actividades según tus preferencias
• Planificación de presupuestos
• Mejor época para viajar`,
                                    timestamp: new Date().toISOString()
                                };
                                setChatMessages([welcomeMsg]);
                            }
                        }}
                        className="flex-1 px-6 py-3 bg-blue-500 text-white rounded-lg font-semibold hover:bg-blue-400 transition flex items-center justify-center gap-2"
                    >
                        💬 Ir al chat
                    </button>

                    <button
                        onClick={() => {
                            setRecommendations(null);
                            setStep(1);
                            setChatMessages([]);
                            setFormData({
                                travel_purpose: '',
                                activity_preferences: [],
                                num_travelers: 1,
                                group_type: '',
                                age_group: '',
                                dietary_restrictions: '',
                                mobility_restrictions: ''
                            });
                        }}
                        className="flex-1 px-6 py-3 bg-amber-500 text-slate-900 rounded-lg font-semibold hover:bg-amber-400 transition"
                    >
                        Nueva Búsqueda
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="w-full max-w-2xl mx-auto p-6 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 rounded-2xl shadow-2xl border border-amber-500/20">

            {/* Header con contexto */}
            <div className="mb-8 pb-6 border-b border-amber-500/20">
                <h2 className="text-3xl font-playfair font-bold text-amber-50 mb-4">
                    Planificador de Viaje Inteligente
                </h2>

                {userContext && (
                    <div className="grid grid-cols-4 gap-3 text-sm">
                        <div className="bg-slate-700/50 rounded-lg p-3 flex items-center gap-2">
                            <MapPin className="w-4 h-4 text-amber-400 flex-shrink-0" />
                            <div className="flex-1 min-w-0">
                                <p className="text-slate-400 text-xs">Ubicación</p>
                                <p className="text-amber-50 font-semibold text-xs truncate">
                                    {userContext.location.city && userContext.location.country
                                        ? `${userContext.location.city}, ${userContext.location.country}`
                                        : userContext.location.latitude.toFixed(2) + '°'}
                                </p>
                            </div>
                        </div>

                        <div className="bg-slate-700/50 rounded-lg p-3 flex items-center gap-2">
                            <Cloud className="w-4 h-4 text-amber-400 flex-shrink-0" />
                            <div>
                                <p className="text-slate-400 text-xs">Clima</p>
                                <p className="text-amber-50 font-semibold text-xs">{userContext.weather.temperature}°C</p>
                            </div>
                        </div>

                        <div className="bg-slate-700/50 rounded-lg p-3 flex items-center gap-2">
                            <Clock className="w-4 h-4 text-amber-400 flex-shrink-0" />
                            <div>
                                <p className="text-slate-400 text-xs">Hora</p>
                                <p className="text-amber-50 font-semibold text-xs">
                                    {new Date(userContext.time).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })}
                                </p>
                            </div>
                        </div>

                        <div className="bg-slate-700/50 rounded-lg p-3">
                            <p className="text-slate-400 text-xs">Estación</p>
                            <p className="text-amber-50 font-semibold text-xs">{userContext.season}</p>
                        </div>
                    </div>
                )}
            </div>

            {/* Flujo de opciones */}
            <div className="min-h-[400px]">
                {/* Paso 1: Elegir flujo (Chat o Formulario) */}
                {step === 1 && (
                    <div className="space-y-6">
                        <div className="text-center mb-8">
                            <h3 className="text-2xl font-playfair text-amber-300 mb-3">✨ Personaliza tu Experiencia</h3>
                            <p className="text-slate-300 text-sm">Elige cómo quieres planificar tu viaje</p>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            {/* Opción 1: Chat Directo */}
                            <button
                                onClick={() => {
                                    setFlowMode('chat');
                                    setStep('chat' as any);
                                    // Mensaje de bienvenida inicial completo
                                    if (userContext) {
                                        const city = userContext.location.city || 'tu ubicación';
                                        const welcomeMsg: ChatMessage = {
                                            role: 'assistant',
                                            content: `¡Hola! Soy tu asistente de viaje personal. ¿Qué te apetece hacer hoy? Estoy aquí para ayudarte en todo lo que puedas necesitar para tu próxima aventura.

¿Quieres explorar algún lugar en ${city} o estás pensando en un viaje más lejano?

Puedo ayudarte con:
• Recomendaciones de destinos
• Actividades según tus preferencias
• Planificación de presupuestos
• Mejor época para viajar`,
                                            timestamp: new Date().toISOString()
                                        };
                                        setChatMessages([welcomeMsg]);
                                    }
                                }}
                                className="group relative bg-gradient-to-br from-purple-500/10 to-blue-500/10 hover:from-purple-500/20 hover:to-blue-500/20 border-2 border-purple-500/30 hover:border-purple-400 rounded-2xl p-8 transition-all duration-300 text-left overflow-hidden"
                            >
                                <div className="absolute top-0 right-0 text-9xl opacity-5 group-hover:opacity-10 transition">💬</div>
                                <div className="relative z-10">
                                    <div className="text-5xl mb-4">💬</div>
                                    <h4 className="text-2xl font-bold text-purple-300 mb-3 group-hover:text-purple-200 transition">
                                        Chat Directo
                                    </h4>
                                    <p className="text-slate-300 text-sm mb-4 leading-relaxed">
                                        Habla libremente con el asistente. Pregunta lo que necesites y obtén respuestas rápidas y personalizadas.
                                    </p>
                                    <div className="flex items-center gap-2 text-purple-400 text-xs font-semibold">
                                        <span>Comenzar conversación</span>
                                        <span className="group-hover:translate-x-1 transition">→</span>
                                    </div>
                                    <div className="mt-4 pt-4 border-t border-purple-500/20">
                                        <div className="flex items-center gap-2 text-slate-400 text-xs">
                                            <CheckCircle className="w-3 h-3" />
                                            <span>Respuestas inmediatas</span>
                                        </div>
                                        <div className="flex items-center gap-2 text-slate-400 text-xs mt-1">
                                            <CheckCircle className="w-3 h-3" />
                                            <span>Conversación natural</span>
                                        </div>
                                    </div>
                                </div>
                            </button>

                            {/* Opción 2: Formulario Guiado */}
                            <button
                                onClick={() => {
                                    setFlowMode('form');
                                    setStep(2);
                                }}
                                className="group relative bg-gradient-to-br from-amber-500/10 to-orange-500/10 hover:from-amber-500/20 hover:to-orange-500/20 border-2 border-amber-500/30 hover:border-amber-400 rounded-2xl p-8 transition-all duration-300 text-left overflow-hidden"
                            >
                                <div className="absolute top-0 right-0 text-9xl opacity-5 group-hover:opacity-10 transition">📋</div>
                                <div className="relative z-10">
                                    <div className="text-5xl mb-4">📋</div>
                                    <h4 className="text-2xl font-bold text-amber-300 mb-3 group-hover:text-amber-200 transition">
                                        Formulario Guiado
                                    </h4>
                                    <p className="text-slate-300 text-sm mb-4 leading-relaxed">
                                        Completa un formulario paso a paso y recibe recomendaciones personalizadas basadas en tus preferencias.
                                    </p>
                                    <div className="flex items-center gap-2 text-amber-400 text-xs font-semibold">
                                        <span>Iniciar formulario</span>
                                        <span className="group-hover:translate-x-1 transition">→</span>
                                    </div>
                                    <div className="mt-4 pt-4 border-t border-amber-500/20">
                                        <div className="flex items-center gap-2 text-slate-400 text-xs">
                                            <CheckCircle className="w-3 h-3" />
                                            <span>4 pasos simples</span>
                                        </div>
                                        <div className="flex items-center gap-2 text-slate-400 text-xs mt-1">
                                            <CheckCircle className="w-3 h-3" />
                                            <span>Recomendaciones detalladas</span>
                                        </div>
                                    </div>
                                </div>
                            </button>
                        </div>

                        <div className="mt-8 p-4 bg-slate-700/30 rounded-lg border border-slate-600/50">
                            <p className="text-slate-400 text-xs text-center">
                                💡 <span className="text-amber-300">Tip:</span> Elige chat para preguntas rápidas, o formulario para recomendaciones completas
                            </p>
                        </div>
                    </div>
                )}

                {/* Modo Chat Directo */}
                {step === 'chat' && (
                    <div className="space-y-4">
                        <div className="flex items-center justify-between mb-4">
                            <h3 className="text-xl font-playfair text-purple-300 flex items-center gap-2">
                                <span>💬</span>
                                <span>Chat con tu Asistente</span>
                            </h3>
                            <button
                                onClick={() => {
                                    setStep(1);
                                    setChatMessages([]);
                                    setFlowMode(null);
                                }}
                                className="text-sm text-slate-400 hover:text-amber-300 transition"
                            >
                                ← Volver
                            </button>
                        </div>

                        {/* Área de chat */}
                        <div className="bg-slate-800/50 rounded-lg p-4 h-[500px] overflow-y-auto space-y-4 border border-purple-500/20">
                            {chatMessages.map((msg, idx) => (
                                <div
                                    key={idx}
                                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                                >
                                    <div
                                        className={`max-w-[80%] rounded-lg p-4 ${msg.role === 'user'
                                            ? 'bg-purple-500 text-white'
                                            : 'bg-slate-700 text-amber-50'
                                            }`}
                                    >
                                        {msg.role === 'assistant' ? (
                                            <div
                                                className="text-sm leading-relaxed"
                                                dangerouslySetInnerHTML={{ __html: renderMarkdown(msg.content) }}
                                            />
                                        ) : (
                                            <div className="text-sm whitespace-pre-wrap">{msg.content}</div>
                                        )}
                                        <div className="text-xs opacity-60 mt-2">
                                            {new Date(msg.timestamp).toLocaleTimeString('es-ES', {
                                                hour: '2-digit',
                                                minute: '2-digit'
                                            })}
                                        </div>
                                    </div>
                                </div>
                            ))}

                            {chatLoading && (
                                <div className="flex justify-start">
                                    <div className="bg-slate-700 text-amber-50 rounded-lg p-4">
                                        <Loader className="w-5 h-5 animate-spin" />
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Input de chat */}
                        <div className="flex gap-3">
                            <input
                                type="text"
                                value={chatInput}
                                onChange={(e) => setChatInput(e.target.value)}
                                onKeyPress={(e) => {
                                    if (e.key === 'Enter' && !chatLoading) {
                                        handleChatSubmit();
                                    }
                                }}
                                placeholder="Escribe tu pregunta aquí..."
                                disabled={chatLoading}
                                className="flex-1 bg-slate-700 border border-purple-500/30 rounded-lg px-4 py-3 text-amber-50 placeholder-slate-500 focus:outline-none focus:border-purple-400 disabled:opacity-50"
                            />
                            <button
                                onClick={handleChatSubmit}
                                disabled={chatLoading || !chatInput.trim()}
                                className="px-6 py-3 bg-purple-500 text-white rounded-lg font-semibold hover:bg-purple-400 transition flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                                <Send className="w-5 h-5" />
                            </button>
                        </div>

                        <div className="mt-4 p-3 bg-purple-500/10 border border-purple-500/20 rounded-lg">
                            <p className="text-purple-300 text-xs text-center">
                                💡 <span className="font-semibold">Consejo:</span> Las respuestas son breves. Pide "más información" o "detalles" si necesitas ampliar.
                            </p>
                        </div>

                        {/* Modal de Feedback (Human-in-the-Loop) */}
                        {showFeedbackModal && (
                            <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                                <div className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-2xl p-8 max-w-md w-full border-2 border-purple-500/30 shadow-2xl">
                                    <div className="text-center mb-6">
                                        <div className="text-5xl mb-4">⭐</div>
                                        <h3 className="text-2xl font-bold text-purple-300 mb-2">¿Cómo va la conversación?</h3>
                                        <p className="text-slate-300 text-sm">Tu opinión nos ayuda a mejorar</p>
                                    </div>

                                    <div className="flex justify-center gap-3 mb-6">
                                        {[1, 2, 3, 4, 5].map(rating => (
                                            <button
                                                key={rating}
                                                onClick={() => setFeedbackRating(rating)}
                                                className={`w-12 h-12 rounded-full transition-all ${feedbackRating === rating
                                                    ? 'bg-amber-500 text-slate-900 scale-110'
                                                    : 'bg-slate-700 text-amber-300 hover:bg-slate-600'
                                                    }`}
                                            >
                                                <span className="text-xl">⭐</span>
                                            </button>
                                        ))}
                                    </div>

                                    {feedbackRating && (
                                        <div className="mb-6 p-4 bg-purple-500/10 border border-purple-500/20 rounded-lg">
                                            <p className="text-purple-300 text-sm text-center">
                                                {feedbackRating >= 4
                                                    ? "¡Genial! 🎉 Seguiremos así"
                                                    : feedbackRating === 3
                                                        ? "Entendido, intentaremos mejorar"
                                                        : "Vamos a ajustar nuestras respuestas"}
                                            </p>
                                        </div>
                                    )}

                                    <div className="flex gap-3">
                                        <button
                                            onClick={() => {
                                                setShowFeedbackModal(false);
                                                if (feedbackRating) {
                                                    setConversationQuality(feedbackRating >= 3 ? 'good' : 'needs_improvement');
                                                }
                                            }}
                                            className="flex-1 px-4 py-3 bg-slate-700 text-amber-50 rounded-lg hover:bg-slate-600 transition"
                                        >
                                            Omitir
                                        </button>
                                        <button
                                            onClick={async () => {
                                                setShowFeedbackModal(false);
                                                if (feedbackRating) {
                                                    setConversationQuality(feedbackRating >= 3 ? 'good' : 'needs_improvement');

                                                    // Enviar feedback al backend
                                                    try {
                                                        await fetch('http://localhost:8000/api/feedback', {
                                                            method: 'POST',
                                                            headers: { 'Content-Type': 'application/json' },
                                                            body: JSON.stringify({
                                                                rating: feedbackRating,
                                                                message_count: messageCount,
                                                                conversation_id: `conv_${Date.now()}`,
                                                                location: {
                                                                    city: userContext?.location.city,
                                                                    country: userContext?.location.country
                                                                }
                                                            })
                                                        });
                                                        console.log('✅ Feedback enviado exitosamente');
                                                    } catch (error) {
                                                        console.error('Error enviando feedback:', error);
                                                    }
                                                }
                                            }}
                                            disabled={!feedbackRating}
                                            className="flex-1 px-4 py-3 bg-purple-500 text-white rounded-lg hover:bg-purple-400 transition disabled:opacity-50 disabled:cursor-not-allowed font-semibold"
                                        >
                                            Enviar Feedback
                                        </button>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Modal de Confirmación de Destino (Human-in-the-Loop) */}
                        {showConfirmationModal && detectedDestination && (
                            <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                                <div className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-2xl p-8 max-w-md w-full border-2 border-amber-500/30 shadow-2xl">
                                    <div className="text-center mb-6">
                                        <div className="text-5xl mb-4">🎯</div>
                                        <h3 className="text-2xl font-bold text-amber-300 mb-2">¿Ya decidiste tu destino?</h3>
                                        <p className="text-slate-300 text-sm mb-4">
                                            Veo que te interesa mucho <span className="text-amber-400 font-semibold">{detectedDestination}</span>
                                        </p>
                                    </div>

                                    <div className="bg-amber-500/10 border border-amber-500/20 rounded-lg p-4 mb-6">
                                        <p className="text-amber-300 text-sm text-center">
                                            💡 ¿Quieres que genere un <span className="font-bold">plan completo y detallado</span> para {detectedDestination}?
                                        </p>
                                        <p className="text-slate-400 text-xs text-center mt-2">
                                            Incluirá: itinerario, actividades, presupuesto y recomendaciones
                                        </p>
                                    </div>

                                    <div className="flex gap-3">
                                        <button
                                            onClick={() => {
                                                setShowConfirmationModal(false);
                                            }}
                                            className="flex-1 px-4 py-3 bg-slate-700 text-amber-50 rounded-lg hover:bg-slate-600 transition"
                                        >
                                            Seguir explorando
                                        </button>
                                        <button
                                            onClick={() => {
                                                setShowConfirmationModal(false);
                                                // Generar plan completo usando Multi-Agent System
                                                const planMessage = `Genera un plan completo y detallado de viaje para ${detectedDestination} considerando mi contexto y preferencias. Incluye itinerario día a día, actividades recomendadas, presupuesto estimado y consejos prácticos.`;
                                                setChatInput(planMessage);
                                                setTimeout(() => handleChatSubmit(), 100);
                                            }}
                                            className="flex-1 px-4 py-3 bg-gradient-to-r from-amber-500 to-orange-500 text-slate-900 rounded-lg hover:from-amber-400 hover:to-orange-400 transition font-semibold"
                                        >
                                            ¡Sí, generar plan!
                                        </button>
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                )}

                {/* Paso 2: Propósito y Actividades */}
                {step === 2 && (
                    <div className="space-y-4">
                        <h3 className="text-xl font-playfair text-amber-300 mb-4">Paso 1 de 3: Propósito y Actividades</h3>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-2">
                                ¿Cuál es el propósito de tu viaje?
                            </label>
                            <select
                                value={formData.travel_purpose}
                                onChange={(e) => setFormData({ ...formData, travel_purpose: e.target.value })}
                                className="w-full bg-slate-700 border border-amber-500/30 rounded-lg px-4 py-3 text-amber-50 focus:outline-none focus:border-amber-400"
                            >
                                <option value="">Selecciona...</option>
                                <option value="relax">Relajación</option>
                                <option value="adventure">Aventura</option>
                                <option value="culture">Cultura</option>
                                <option value="business">Negocios</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-3">
                                Actividades preferidas (selecciona varias)
                            </label>
                            <div className="grid grid-cols-2 gap-2">
                                {['playas', 'montañas', 'cultura', 'gastronomía', 'deportes', 'naturaleza'].map(activity => (
                                    <button
                                        key={activity}
                                        onClick={() => handleActivityToggle(activity)}
                                        className={`py-2 px-4 rounded-lg transition text-sm ${formData.activity_preferences.includes(activity)
                                            ? 'bg-amber-500 text-slate-900 font-semibold'
                                            : 'bg-slate-700 text-amber-50 border border-amber-500/30 hover:border-amber-400'
                                            }`}
                                    >
                                        {activity}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                {/* Paso 3: Información Personal */}
                {step === 3 && (
                    <div className="space-y-4">
                        <h3 className="text-xl font-playfair text-amber-300 mb-4">Paso 2 de 3: Información Personal</h3>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-2">
                                Número de viajeros
                            </label>
                            <input
                                type="number"
                                min="1"
                                max="50"
                                value={formData.num_travelers}
                                onChange={(e) => setFormData({ ...formData, num_travelers: parseInt(e.target.value) || 1 })}
                                className="w-full bg-slate-700 border border-amber-500/30 rounded-lg px-4 py-3 text-amber-50 focus:outline-none focus:border-amber-400"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-2">
                                Tipo de grupo
                            </label>
                            <select
                                value={formData.group_type}
                                onChange={(e) => setFormData({ ...formData, group_type: e.target.value })}
                                className="w-full bg-slate-700 border border-amber-500/30 rounded-lg px-4 py-3 text-amber-50 focus:outline-none focus:border-amber-400"
                            >
                                <option value="">Selecciona...</option>
                                <option value="solo">Solo</option>
                                <option value="pareja">Pareja</option>
                                <option value="familia">Familia</option>
                                <option value="grupo">Grupo de amigos</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-2">
                                Rango de edad
                            </label>
                            <select
                                value={formData.age_group}
                                onChange={(e) => setFormData({ ...formData, age_group: e.target.value })}
                                className="w-full bg-slate-700 border border-amber-500/30 rounded-lg px-4 py-3 text-amber-50 focus:outline-none focus:border-amber-400"
                            >
                                <option value="">Selecciona...</option>
                                <option value="18-25">18-25</option>
                                <option value="26-35">26-35</option>
                                <option value="36-50">36-50</option>
                                <option value="50+">50+</option>
                            </select>
                        </div>
                    </div>
                )}

                {/* Paso 4: Restricciones */}
                {step === 4 && (
                    <div className="space-y-4">
                        <h3 className="text-xl font-playfair text-amber-300 mb-4">Paso 3 de 3: Restricciones y Detalles</h3>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-2">
                                Restricciones dietéticas (opcional)
                            </label>
                            <input
                                type="text"
                                placeholder="ej: vegetariano, sin gluten..."
                                value={formData.dietary_restrictions}
                                onChange={(e) => setFormData({ ...formData, dietary_restrictions: e.target.value })}
                                className="w-full bg-slate-700 border border-amber-500/30 rounded-lg px-4 py-3 text-amber-50 placeholder-slate-500 focus:outline-none focus:border-amber-400"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-amber-50 mb-2">
                                Restricciones de movilidad (opcional)
                            </label>
                            <input
                                type="text"
                                placeholder="ej: silla de ruedas, problemas de rodillas..."
                                value={formData.mobility_restrictions}
                                onChange={(e) => setFormData({ ...formData, mobility_restrictions: e.target.value })}
                                className="w-full bg-slate-700 border border-amber-500/30 rounded-lg px-4 py-3 text-amber-50 placeholder-slate-500 focus:outline-none focus:border-amber-400"
                            />
                        </div>
                    </div>
                )}
            </div>

            {error && (
                <div className="mt-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg flex items-center gap-2 text-red-400 text-sm">
                    <AlertCircle className="w-4 h-4" />
                    <p>{error}</p>
                </div>
            )}

            {/* Botones de navegación */}
            <div className="flex justify-between items-center mt-8 pt-6 border-t border-amber-500/20">
                <button
                    onClick={handlePrevious}
                    disabled={step === 1}
                    className="px-6 py-2 bg-slate-700 text-amber-50 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-slate-600 transition"
                >
                    Anterior
                </button>

                {typeof step === 'number' && step >= 2 && (
                    <div className="text-sm text-slate-400">
                        Paso {step - 1} de 3
                    </div>
                )}

                {step === 4 ? (
                    <button
                        onClick={handleSubmit}
                        disabled={loading || !formData.travel_purpose}
                        className="px-6 py-2 bg-amber-500 text-slate-900 rounded-lg font-semibold hover:bg-amber-400 transition flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        {loading ? (
                            <>
                                <Loader className="w-4 h-4 animate-spin" />
                                Generando...
                            </>
                        ) : (
                            <>
                                <Send className="w-4 h-4" />
                                Obtener Recomendaciones
                            </>
                        )}
                    </button>
                ) : (
                    <button
                        onClick={handleNext}
                        disabled={
                            (step === 2 && (!formData.travel_purpose || formData.activity_preferences.length === 0)) ||
                            (step === 3 && (!formData.group_type || !formData.age_group))
                        }
                        className="px-6 py-2 bg-amber-500 text-slate-900 rounded-lg font-semibold hover:bg-amber-400 transition disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        Siguiente
                    </button>
                )}
            </div>

            {/* Indicador de progreso */}
            {typeof step === 'number' && step >= 2 && step <= 4 && (
                <div className="flex gap-2 mt-6">
                    {[2, 3, 4].map(i => (
                        <div
                            key={i}
                            className={`h-1 flex-1 rounded-full transition ${i <= step ? 'bg-amber-500' : 'bg-slate-700'
                                }`}
                        />
                    ))}
                </div>
            )}
        </div>
    );

    // Paso 6: Recomendaciones y Chat integrado
    if (step === 5) {
        return (
            <div className="w-full max-w-6xl mx-auto p-6 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 rounded-2xl shadow-2xl border border-amber-500/20">
                {/* Header */}
                <div className="mb-6 pb-4 border-b border-amber-500/20">
                    <h2 className="text-2xl font-playfair font-bold text-amber-50 mb-2 flex items-center gap-2">
                        <span>📍</span>
                        <span>Tu Ubicación y Recomendaciones</span>
                    </h2>
                    {userContext && (
                        <div className="flex items-center gap-2 text-amber-300 text-sm">
                            <span>{userContext?.location.city}, {userContext?.location.country}</span>
                            <span>•</span>
                            <span>{userContext?.weather.temperature}°C</span>
                            <span>•</span>
                            <span>{userContext?.season}</span>
                        </div>
                    )}
                </div>

                {/* Layout de dos columnas: Recomendaciones (izq) + Chat (der) */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                    {/* COLUMNA IZQUIERDA: Panel de recomendaciones */}
                    {recommendations && (
                        <div className="space-y-5">
                            {/* Información contextual */}
                            <div className="bg-gradient-to-r from-blue-500/10 to-purple-500/10 border border-blue-500/20 rounded-lg p-5">
                                <h3 className="text-blue-300 font-semibold mb-3 flex items-center gap-2">
                                    <span>ℹ️</span>
                                    <span>Contexto de tu Ubicación</span>
                                </h3>
                                <div className="text-slate-200 text-sm leading-relaxed">
                                    {recommendations?.split(/(?=🎯)/)[0].trim()}
                                </div>
                            </div>

                            {/* Recomendaciones como botones grandes */}
                            <div className="bg-slate-700/30 rounded-lg p-5 border border-amber-500/20">
                                <h3 className="text-amber-300 font-semibold mb-4 flex items-center gap-2">
                                    <span>🎯</span>
                                    <span>Recomendaciones para Ti</span>
                                </h3>

                                <div className="grid grid-cols-1 gap-3">
                                    {recommendations?.split('\n').filter(line =>
                                        line.trim().startsWith('🎯') ||
                                        (line.includes('**') && line.trim().length > 10)
                                    ).slice(0, 4).map((rec, idx) => {
                                        const cleanRec = rec.replace(/^🎯\s*/, '').replace(/\*\*/g, '').trim();
                                        if (!cleanRec || cleanRec.length < 5) return null;

                                        const parts = cleanRec.split(':');
                                        const title = parts[0]?.trim() || cleanRec;
                                        const description = parts[1]?.trim() || '';

                                        return (
                                            <button
                                                key={idx}
                                                onClick={() => handleRecommendationSelect(cleanRec)}
                                                className="w-full text-left p-4 bg-gradient-to-r from-amber-500/10 to-orange-500/10 hover:from-amber-500/20 hover:to-orange-500/20 border border-amber-500/30 hover:border-amber-400 rounded-xl transition-all duration-200 group"
                                            >
                                                <div className="flex items-start gap-4">
                                                    <div className="text-3xl">🎯</div>
                                                    <div className="flex-1">
                                                        <div className="text-amber-50 font-semibold text-base mb-1 group-hover:text-amber-300 transition">
                                                            {title}
                                                        </div>
                                                        {description && (
                                                            <div className="text-slate-300 text-sm line-clamp-2">
                                                                {description}
                                                            </div>
                                                        )}
                                                    </div>
                                                    <div className="text-amber-400 text-sm opacity-0 group-hover:opacity-100 transition self-center">
                                                        Explorar →
                                                    </div>
                                                </div>
                                            </button>
                                        );
                                    })}
                                </div>

                                {/* Nota informativa */}
                                <div className="mt-4 p-3 bg-amber-500/10 border border-amber-500/20 rounded-lg">
                                    <p className="text-amber-300 text-xs text-center">
                                        👉 Selecciona una recomendación o usa el chat para preguntar libremente
                                    </p>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* COLUMNA DERECHA: Chat integrado (SIEMPRE VISIBLE) */}
                    <div className="space-y-4">
                        <div className="bg-slate-700/30 rounded-lg p-5 border border-purple-500/20">
                            <h3 className="text-purple-300 font-semibold mb-4 flex items-center gap-2">
                                <span>💬</span>
                                <span>Chat con tu Asistente</span>
                            </h3>

                            {/* Área de mensajes del chat */}
                            <div className="bg-slate-800/50 rounded-lg p-4 mb-4 h-[500px] overflow-y-auto space-y-4">
                                {chatMessages.length === 0 ? (
                                    <div className="flex items-center justify-center h-full text-slate-400 text-sm text-center p-4">
                                        <div>
                                            <div className="text-5xl mb-3">💬</div>
                                            <p className="mb-2 font-semibold">¿Listo para empezar?</p>
                                            <p className="text-xs">Selecciona una recomendación de la izquierda<br />o escribe tu pregunta aquí abajo</p>
                                        </div>
                                    </div>
                                ) : (
                                    chatMessages.map((msg, idx) => (
                                        <div
                                            key={idx}
                                            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                                        >
                                            <div
                                                className={`max-w-[80%] rounded-lg p-4 ${msg.role === 'user'
                                                    ? 'bg-amber-500 text-slate-900'
                                                    : 'bg-slate-700 text-amber-50'
                                                    }`}
                                            >
                                                {msg.role === 'assistant' ? (
                                                    <div
                                                        className="text-sm leading-relaxed"
                                                        dangerouslySetInnerHTML={{ __html: renderMarkdown(msg.content) }}
                                                    />
                                                ) : (
                                                    <div className="text-sm whitespace-pre-wrap">{msg.content}</div>
                                                )}
                                                <div className="text-xs opacity-60 mt-2">
                                                    {new Date(msg.timestamp).toLocaleTimeString('es-ES', {
                                                        hour: '2-digit',
                                                        minute: '2-digit'
                                                    })}
                                                </div>
                                            </div>
                                        </div>
                                    ))
                                )}

                                {chatLoading && (
                                    <div className="flex justify-start">
                                        <div className="bg-slate-700 text-amber-50 rounded-lg p-4">
                                            <Loader className="w-5 h-5 animate-spin" />
                                        </div>
                                    </div>
                                )}
                            </div>

                            {/* Input de chat */}
                            <div className="flex gap-3">
                                <input
                                    type="text"
                                    value={chatInput}
                                    onChange={(e) => setChatInput(e.target.value)}
                                    onKeyPress={(e) => {
                                        if (e.key === 'Enter' && !chatLoading) {
                                            handleChatSubmit();
                                        }
                                    }}
                                    placeholder="Escribe tu pregunta aquí..."
                                    disabled={chatLoading}
                                    className="flex-1 bg-slate-700 border border-purple-500/30 rounded-lg px-4 py-3 text-amber-50 placeholder-slate-500 focus:outline-none focus:border-purple-400 disabled:opacity-50"
                                />
                                <button
                                    onClick={handleChatSubmit}
                                    disabled={chatLoading || !chatInput.trim()}
                                    className="px-6 py-3 bg-purple-500 text-white rounded-lg font-semibold hover:bg-purple-400 transition flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                                >
                                    <Send className="w-5 h-5" />
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Botones de navegación */}
                <div className="mt-6 pt-4 border-t border-amber-500/20 flex justify-between items-center">
                    <button
                        onClick={() => {
                            setStep(4);
                            setRecommendations(null);
                            setChatMessages([]);
                        }}
                        className="px-4 py-2 bg-slate-700 text-amber-50 rounded-lg hover:bg-slate-600 transition text-sm"
                    >
                        ← Volver al formulario
                    </button>

                    <button
                        onClick={() => {
                            setStep(5);
                            // Inicializar el chat con el contexto del formulario si no hay mensajes
                            if (chatMessages.length === 0 && userContext) {
                                const city = userContext.location.city || 'tu ubicación';
                                const welcomeMsg: ChatMessage = {
                                    role: 'assistant',
                                    content: `¡Hola! Soy tu asistente de viaje personal. ¿Qué te apetece hacer hoy? Estoy aquí para ayudarte en todo lo que puedas necesitar para tu próxima aventura.

¿Quieres explorar algún lugar en ${city} o estás pensando en un viaje más lejano?

Puedo ayudarte con:
• Recomendaciones de destinos
• Actividades según tus preferencias
• Planificación de presupuestos
• Mejor época para viajar`,
                                    timestamp: new Date().toISOString()
                                };
                                setChatMessages([welcomeMsg]);
                            }
                        }}
                        className="px-4 py-2 bg-blue-500/10 text-blue-400 border border-blue-500/30 rounded-lg hover:bg-blue-500/20 transition text-sm"
                    >
                        💬 Ir al chat
                    </button>

                    <button
                        onClick={() => {
                            setStep(1);
                            setChatMessages([]);
                            setRecommendations(null);
                            setFormData({
                                travel_purpose: '',
                                activity_preferences: [],
                                num_travelers: 1,
                                group_type: '',
                                age_group: '',
                                dietary_restrictions: '',
                                mobility_restrictions: ''
                            });
                        }}
                        className="px-4 py-2 bg-amber-500/10 text-amber-400 border border-amber-500/30 rounded-lg hover:bg-amber-500/20 transition text-sm"
                    >
                        Nueva búsqueda
                    </button>
                </div>
            </div>
        );
    }
}