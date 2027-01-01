// Shared helpers: current time, weather and scene for Ho Chi Minh City.
const WEATHER_URL =
  "https://api.open-meteo.com/v1/forecast?latitude=10.82&longitude=106.63&current=temperature_2m,weather_code";
const FRESH_MS = 10 * 60_000; // reuse a reading for 10 minutes
const STALE_MS = 60 * 60_000; // when the service is down, trust the last one for an hour

// WMO weather codes used by Open-Meteo
const DESCRIPTIONS = {
  0: "Clear", 1: "Mostly Clear", 2: "Partly Cloudy", 3: "Overcast", 45: "Fog", 48: "Fog",
  51: "Light Drizzle", 53: "Drizzle", 55: "Heavy Drizzle", 56: "Drizzle", 57: "Drizzle",
  61: "Light Rain", 63: "Rain", 65: "Heavy Rain", 66: "Rain", 67: "Heavy Rain",
  80: "Light Showers", 81: "Showers", 82: "Heavy Showers",
  95: "Thunderstorm", 96: "Thunderstorm", 99: "Thunderstorm",
};

let cached; // only saves calls while an instance is warm

export async function getWeather(now = Date.now()) {
  if (cached && now - cached.at < FRESH_MS) return cached;
  try {
    const res = await fetch(WEATHER_URL, { signal: AbortSignal.timeout(2000) });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const { current } = await res.json();
    if (!Number.isFinite(current?.temperature_2m) || !Number.isInteger(current?.weather_code)) {
      throw new Error("Unexpected response");
    }
    cached = { at: now, temp: Math.round(current.temperature_2m), code: current.weather_code };
  } catch (err) {
    console.warn("Weather unavailable:", err.message);
    if (!cached || now - cached.at > STALE_MS) return null;
  }
  return cached;
}

export const describe = (code) => DESCRIPTIONS[code] ?? "";

// Seconds since midnight in Vietnam (UTC+7, no daylight saving)
export const secondsToday = (now = Date.now()) => Math.floor(now / 1000 + 7 * 3600) % 86400;

// code is undefined when the weather is unknown
export function pickScene(hour, code) {
  if (code >= 95) return { gif: "storm", icon: "⛈", label: "STORM" };
  if ((code >= 51 && code <= 67) || (code >= 80 && code <= 82)) return { gif: "rain", icon: "🌧", label: "RAINY" };
  if (hour >= 16 && hour < 20) return { gif: "sunset", icon: "🌆", label: "SUNSET" };
  if (hour < 5 || hour >= 20) return { gif: "night", icon: "🌙", label: "NIGHT" };
  if (code === 3 || code === 45 || code === 48) return { gif: "cloudy", icon: "☁", label: "CLOUDY" };
  if (hour < 12) return { gif: "morning", icon: "☀", label: "MORNING" };
  return { gif: "morning", icon: "☀", label: code === undefined ? "AFTERNOON" : "SUNNY" };
}

// Ask GitHub's image proxy and browsers to come back on every visit
export const NO_CACHE = "no-cache, no-store, must-revalidate, max-age=0";
