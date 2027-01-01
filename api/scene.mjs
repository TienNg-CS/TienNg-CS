// GET /api/scene -> redirects to the pixel art that matches the current time and weather
import { getWeather, NO_CACHE, pickScene, secondsToday } from "./_scene.mjs";

export async function GET() {
  const weather = await getWeather();
  const { gif } = pickScene(Math.floor(secondsToday() / 3600), weather?.code);
  return new Response(null, {
    status: 302,
    headers: { Location: `/assets/pixel-cozy-${gif}.gif`, "Cache-Control": NO_CACHE },
  });
}
