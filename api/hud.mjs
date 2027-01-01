// GET /api/hud?theme=dark|light -> SVG status line whose clock keeps ticking
import { describe, getWeather, NO_CACHE, pickScene, secondsToday } from "./_scene.mjs";

const CHAR = 8; // width of one character; textLength keeps it the same in every font
const PAD = 12;
const THEMES = {
  dark: { bg: "#656c7633", fg: "#f0f6fc" },
  light: { bg: "#818b981f", fg: "#1f2328" },
};

// One clock digit. Every value is stacked in place and CSS shows one at a time,
// because scripts do not run inside images.
function digit(x, name, values, unit, now) {
  const period = values.length * unit;
  return values
    .map((value, i) => {
      const elapsed = (((now - i * unit) % period) + period) % period;
      return `<text x="${x}" y="19" class="d" style="animation:${name} ${period}s -${elapsed}s infinite">${value}</text>`;
    })
    .join("");
}

// Round down so the old value is always gone when the next one appears
const keyframes = (name, n) =>
  `@keyframes ${name}{0%{opacity:1;animation-timing-function:step-end}${Math.floor(1e7 / n) / 1e5}%,to{opacity:0}}`;

export function renderHud(now, weather, theme) {
  const { bg, fg } = THEMES[theme];
  const { icon, label } = pickScene(Math.floor(now / 3600), weather?.code);
  const body = [];
  let x = PAD;
  const text = (value) => {
    const width = value.length * CHAR;
    body.push(`<text x="${x}" y="19" textLength="${width}">${value}</text>`);
    x += width;
  };
  const separator = () => {
    x += CHAR * 2;
    text("|");
    x += CHAR * 2;
  };

  body.push(`<text x="${x}" y="19">${icon}</text>`);
  x += CHAR * 3;
  text(label);
  separator();
  if (weather) {
    const desc = describe(weather.code);
    text(`${weather.temp}°C${desc && ` · ${desc}`}`);
    separator();
  }
  text("Ho Chi Minh City");
  separator();

  const range = (n) => Array.from({ length: n }, (_, i) => i);
  body.push(digit(x, "h", range(24).map((h) => String(h).padStart(2, "0")), 3600, now));
  body.push(`<text x="${x + CHAR * 2}" y="19">:</text>`);
  body.push(digit(x + CHAR * 3, "t", range(6), 600, now));
  body.push(digit(x + CHAR * 4, "m", range(10), 60, now));
  x += CHAR * 6;
  text("ICT");

  const width = x + PAD;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="28" viewBox="0 0 ${width} 28" role="img" aria-label="Live time and weather in Ho Chi Minh City">
<style>text{font:13px ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;fill:${fg};white-space:pre}.d{opacity:0}${keyframes("h", 24)}${keyframes("t", 6)}${keyframes("m", 10)}</style>
<rect width="${width}" height="28" rx="6" fill="${bg}"/>
${body.join("\n")}
</svg>`;
}

export async function GET(request) {
  const theme = new URL(request.url).searchParams.get("theme") === "light" ? "light" : "dark";
  const weather = await getWeather();
  return new Response(renderHud(secondsToday(), weather, theme), {
    headers: { "Content-Type": "image/svg+xml; charset=utf-8", "Cache-Control": NO_CACHE },
  });
}
