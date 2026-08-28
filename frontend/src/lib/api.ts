const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ChatRequest {
  message: string;
  sessionId?: string;
  preferences?: Record<string, any>;
}

export interface ChatResponse {
  response: string;
  agentType?: string;
  metadata?: Record<string, any>;
}

export interface ApprovalRequest {
  approvalId: string;
  approved: boolean;
  feedback?: string;
}

export const chatAPI = {
  sendMessage: async (request: ChatRequest): Promise<ChatResponse> => {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  },

  streamMessage: async (
    request: ChatRequest,
    onChunk: (chunk: string) => void,
    onComplete: () => void,
    onError: (error: Error) => void
  ) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('Response body is not readable');
      }

      while (true) {
        const { done, value } = await reader.read();
        
        if (done) {
          onComplete();
          break;
        }

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            if (data === '[DONE]') {
              continue;
            }
            try {
              const parsed = JSON.parse(data);
              if (parsed.content) {
                onChunk(parsed.content);
              }
            } catch (e) {
              console.warn('Failed to parse SSE data:', data);
            }
          }
        }
      }
    } catch (error) {
      onError(error as Error);
    }
  },

  submitApproval: async (request: ApprovalRequest): Promise<void> => {
    const response = await fetch(`${API_BASE_URL}/approval`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }
  },

  checkHealth: async (): Promise<{ status: string; timestamp: string }> => {
    const response = await fetch(`${API_BASE_URL}/health`);
    
    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  },
};

// Location/Travel data types
export interface LocationData {
  name: string;
  city?: string;
  country: string;
  coordinates?: {
    lat: number;
    lng: number;
  };
  description?: string;
  imageUrl?: string;
  attractions?: string[];
}

export interface TravelItinerary {
  destination: string;
  startDate: string;
  endDate: string;
  activities: Array<{
    name: string;
    date: string;
    description: string;
    cost?: number;
  }>;
  totalBudget?: number;
}

// Location API (for StreamingChatInterface)
export const locationApi = {
  searchLocations: async (query: string): Promise<LocationData[]> => {
    // This could be integrated with the chat API or a separate endpoint
    const response = await fetch(`${API_BASE_URL}/locations/search?q=${encodeURIComponent(query)}`);
    
    if (!response.ok) {
      // Return mock data if endpoint doesn't exist yet
      return [];
    }
    
    return response.json();
  },
  
  getLocationDetails: async (locationName: string): Promise<LocationData | null> => {
    try {
      const response = await fetch(`${API_BASE_URL}/locations/${encodeURIComponent(locationName)}`);
      
      if (!response.ok) {
        return null;
      }
      
      return response.json();
    } catch (error) {
      console.error('Error fetching location details:', error);
      return null;
    }
  },
  
  getFullLocation: async (): Promise<LocationData> => {
    try {
      // Try to get location from browser geolocation
      const position = await new Promise<GeolocationPosition>((resolve, reject) => {
        if (!navigator.geolocation) {
          reject(new Error('Geolocation not supported'));
        } else {
          navigator.geolocation.getCurrentPosition(resolve, reject, {
            timeout: 5000,
            maximumAge: 60000,
          });
        }
      });
      
      // Try to get location info from coordinates using reverse geocoding
      try {
        const response = await fetch(
          `https://nominatim.openstreetmap.org/reverse?format=json&lat=${position.coords.latitude}&lon=${position.coords.longitude}&zoom=10&addressdetails=1`,
          {
            headers: {
              'User-Agent': 'TravelAssistant/1.0'
            }
          }
        );
        
        if (response.ok) {
          const data = await response.json();
          return {
            name: data.display_name || 'Current Location',
            city: data.address?.city || data.address?.town || data.address?.village || 'Your City',
            country: data.address?.country || 'Your Country',
            coordinates: {
              lat: position.coords.latitude,
              lng: position.coords.longitude,
            },
          };
        }
      } catch (geoError) {
        console.warn('Reverse geocoding failed:', geoError);
      }
      
      // Fallback with coordinates but generic names
      return {
        name: 'Current Location',
        city: 'Your City',
        country: 'Your Country',
        coordinates: {
          lat: position.coords.latitude,
          lng: position.coords.longitude,
        },
      };
    } catch (error) {
      console.warn('Could not get precise location:', error);
    }
    
    // Final fallback to default location
    return {
      name: 'World',
      city: 'Global',
      country: 'Earth',
      coordinates: {
        lat: 0,
        lng: 0,
      },
    };
  },
  
  getUserContext: async (latitude?: number, longitude?: number): Promise<any> => {
    try {
      const url = latitude && longitude
        ? `${API_BASE_URL}/api/get-user-context?latitude=${latitude}&longitude=${longitude}`
        : `${API_BASE_URL}/api/get-user-context`;
      
      const response = await fetch(url, {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }
      
      return response.json();
    } catch (error) {
      console.error('Error fetching user context:', error);
      throw error;
    }
  },
};

// Travel API (for InteractiveGraphVisualization and StreamingChatInterface)
export const travelApi = {
  getItinerary: async (sessionId?: string): Promise<TravelItinerary | null> => {
    try {
      const url = sessionId 
        ? `${API_BASE_URL}/itinerary?sessionId=${sessionId}`
        : `${API_BASE_URL}/itinerary`;
      
      const response = await fetch(url);
      
      if (!response.ok) {
        return null;
      }
      
      return response.json();
    } catch (error) {
      console.error('Error fetching itinerary:', error);
      return null;
    }
  },
  
  updateItinerary: async (itinerary: Partial<TravelItinerary>): Promise<boolean> => {
    try {
      const response = await fetch(`${API_BASE_URL}/itinerary`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(itinerary),
      });
      
      return response.ok;
    } catch (error) {
      console.error('Error updating itinerary:', error);
      return false;
    }
  },
  
  sendChatMessage: async (
    message: string, 
    location: LocationData | null, 
    conversationHistory: any[]
  ): Promise<any> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message,
          location,
          conversationHistory,
        }),
      });
      
      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      // Wrap response in expected format
      return {
        data: {
          success: true,
          response: data.response || data.message || 'No response from server',
          agents_used: data.agents_used || [],
        }
      };
    } catch (error) {
      console.error('Error sending chat message:', error);
      return {
        data: {
          success: false,
          error: error instanceof Error ? error.message : 'Unknown error',
          response: 'Lo siento, hubo un error al procesar tu mensaje. Por favor, intenta de nuevo.',
        }
      };
    }
  },
  
  getGraphVisualization: async (): Promise<any> => {
    try {
      const response = await fetch(`${API_BASE_URL}/graph`);
      
      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      // Wrap response in expected format
      return {
        data: {
          success: true,
          graph: data,
        }
      };
    } catch (error) {
      console.error('Error fetching graph visualization:', error);
      // Return mock data for development
      return {
        data: {
          success: true,
          graph: {
            nodes: [
              {
                id: 'conversational',
                name: 'Conversational Agent',
                icon: '💬',
                type: 'agent',
                tools: ['language_detection', 'intent_classification'],
                next: ['destination_finder', 'activity_planner'],
                isHumanInLoop: false,
              },
              {
                id: 'destination_finder',
                name: 'Destination Finder',
                icon: '🗺️',
                type: 'agent',
                tools: ['search_destinations', 'get_weather', 'compare_destinations'],
                next: ['activity_planner'],
                isHumanInLoop: false,
              },
              {
                id: 'activity_planner',
                name: 'Activity Planner',
                icon: '🎯',
                type: 'agent',
                tools: ['find_activities', 'optimize_itinerary'],
                next: ['budget_optimizer'],
                isHumanInLoop: false,
              },
              {
                id: 'budget_optimizer',
                name: 'Budget Optimizer',
                icon: '💰',
                type: 'agent',
                tools: ['calculate_budget', 'get_hotel_recommendations', 'get_transport_options'],
                next: ['approval_manager'],
                isHumanInLoop: false,
              },
              {
                id: 'approval_manager',
                name: 'Approval Manager',
                icon: '✅',
                type: 'agent',
                tools: ['request_human_approval'],
                next: ['travel_optimizer'],
                isHumanInLoop: true,
              },
              {
                id: 'travel_optimizer',
                name: 'Travel Optimizer',
                icon: '📊',
                type: 'agent',
                tools: ['plan_multi_city_route', 'estimate_carbon_footprint'],
                next: [],
                isHumanInLoop: false,
              },
            ],
            edges: [],
            metadata: {
              type: 'LangGraph Multi-Agent System',
              total_agents: 6,
              total_tools: 11,
              has_human_in_loop: true,
              langsmith_enabled: true,
            },
          },
        }
      };
    }
  },
  
  searchDestinations: async (query: string, budget?: string): Promise<any> => {
    try {
      const response = await fetch(`${API_BASE_URL}/search/destinations`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query,
          budget,
        }),
      });
      
      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      return {
        data: {
          data: {
            results: data.results || data.message || 'Resultados de búsqueda',
            count: data.count || 0,
          }
        }
      };
    } catch (error) {
      console.error('Error searching destinations:', error);
      throw error;
    }
  },
  
  getActivities: async (destination: string, activityType?: string): Promise<any> => {
    try {
      const response = await fetch(`${API_BASE_URL}/activities`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          destination,
          activity_type: activityType,
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }

      const data = await response.json();

      return {
        data: {
          data: {
            activities: data.activities || [],
            total: data.total || (data.activities ? data.activities.length : 0),
          }
        }
      };
    } catch (error) {
      console.error('Error fetching activities:', error);
      return {
        data: {
          data: {
            activities: [],
            total: 0,
          }
        }
      };
    }
  },

  requestApproval: async (actionId: string, approved: boolean, feedback?: string): Promise<boolean> => {
    try {
      const response = await fetch(`${API_BASE_URL}/approvals`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          action_id: actionId,
          approved,
          feedback,
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }

      return true;
    } catch (error) {
      console.error('Error requesting approval:', error);
      throw error;
    }
  },

  getMultiAgentStatus: async (): Promise<any> => {
    try {
      const response = await fetch(`${API_BASE_URL}/system/status`);

      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }

      const data = await response.json();

      return {
        data: {
          data: {
            system: data.system || 'Travel Assistant',
            status: data.status || 'ok',
            version: data.version || '1.0.0',
            total_agents: data.total_agents || 0,
            total_tools: data.total_tools || 0,
            agents: data.agents || [],
            features: data.features || [],
          }
        }
      };
    } catch (error) {
      console.error('Error fetching multi-agent status:', error);
      // Return mock data for development
      return {
        data: {
          data: {
            system: 'Travel Assistant',
            status: 'ok',
            version: '1.0.0',
            total_agents: 6,
            total_tools: 11,
            agents: [
              {
                name: 'Conversational Agent',
                status: 'running',
                description: 'Maneja el lenguaje natural y la detección de intención',
              },
              {
                name: 'Destination Finder',
                status: 'running',
                description: 'Busca y compara destinos según tu perfil',
              },
              {
                name: 'Activity Planner',
                status: 'running',
                description: 'Planifica actividades y optimiza itinerarios',
              },
              {
                name: 'Budget Optimizer',
                status: 'running',
                description: 'Calcula presupuestos y recomienda alojamiento',
              },
              {
                name: 'Approval Manager',
                status: 'running',
                description: 'Gestiona aprobaciones humanas (human-in-the-loop)',
              },
              {
                name: 'Travel Optimizer',
                status: 'running',
                description: 'Optimiza rutas multi-ciudad y huella de carbono',
              },
            ],
            features: ['human-in-the-loop', 'langsmith', 'multi-agent', 'streaming'],
          }
        }
      };
    }
  },
};
