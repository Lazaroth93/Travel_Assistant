/**
 * Tipos compartidos de la aplicación.
 */

export interface UserContext {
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