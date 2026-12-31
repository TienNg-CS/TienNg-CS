"""Sync README.md with the current time and weather in Ho Chi Minh City."""
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone

ICT = timezone(timedelta(hours=7))
WEATHER_URL = "https://wttr.in/Ho+Chi+Minh?format=j1"

# scene: (gif, typing color dark/light, 3D city dark/light, snake)
SCENES = {
    "storm": ("storm", "C084FC", "7E22CE", "night-view", "season", "night"),
    "rain": ("rain", "7DD3FC", "0369A1", "night-green", "gitblock", "rain"),
    "morning": ("morning", "38BDF8", "0369A1", "night-green", "south-season", "morning"),
    "cloudy": ("cloudy", "CBD5E1", "475569", "night-view", "south-season", "rain"),
    "sunset": ("sunset", "FB923C", "C2410C", "night-rainbow", "south-season", "sunset"),
    "night": ("night", "FBBF24", "B45309", "night-view", "season", "night"),
}


def fetch_weather():
    """Return (temperature, description), or None when the service is unavailable."""
    try:
        req = urllib.request.Request(WEATHER_URL, headers={"User-Agent": "curl/8.0"})
        with urllib.request.urlopen(req, timeout=10) as res:
            cur = json.load(res)["current_condition"][0]
        return cur["temp_C"], cur["weatherDesc"][0]["value"].strip()
    except Exception as err:
        print(f"::warning::Weather unavailable, using time of day only: {err}")
        return None


def pick_scene(hour, desc):
    """Return (scene, HUD label). desc is None when the weather is unknown."""
    d = (desc or "").lower()
    if any(k in d for k in ("thunder", "storm")):
        return "storm", "⛈ STORM"
    if any(k in d for k in ("rain", "shower", "drizzle")):
        return "rain", "🌧 RAINY"
    if 16 <= hour < 20:
        return "sunset", "🌆 SUNSET"
    if not 5 <= hour < 16:
        return "night", "🌙 NIGHT"
    grey = ("cloudy", "overcast", "mist", "fog", "haze", "smog", "smok")
    if "partly" not in d and any(k in d for k in grey):
        return "cloudy", "☁ CLOUDY"
    if hour < 12:
        return "morning", "☀ MORNING"
    return "morning", "☀ SUNNY" if desc else "☀ AFTERNOON"


def picture(dark, light, attrs):
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark}" />\n'
        f'  <img src="{light}" {attrs} />\n'
        "</picture>"
    )


def typing_url(color):
    return (
        "https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20"
        f"&duration=2800&pause=1000&color={color}&center=true&vCenter=true&width=580"
        "&lines=Hi%2C+I'm+Tien+Nguyen+-+CSE+-+AI%2FML;Welcome+to+my+cozy+corner+on+GitHub"
    )


def replace_section(readme, name, body):
    start, end = f"<!-- {name}-START -->", f"<!-- {name}-END -->"
    pattern = re.escape(start) + ".*?" + re.escape(end)
    new, count = re.subn(pattern, lambda _: f"{start}\n{body}\n{end}", readme, flags=re.S)
    if count != 1:
        raise SystemExit(f"Expected one {name} section in README.md, found {count}")
    return new


def render(readme, now, weather):
    temp, desc = weather or (None, None)
    scene, label = pick_scene(now.hour, desc)
    gif, type_dark, type_light, city_dark, city_light, snake = SCENES[scene]

    hud = [label]
    if weather:
        hud.append(f"{temp}°C · {desc}")
    hud += ["Ho Chi Minh City", f"Updated {now:%d/%m %H:%M} ICT"]

    typing = picture(typing_url(type_dark), typing_url(type_light), 'alt="Typing SVG"')
    city = "./profile-3d-contrib/profile-{}.svg"
    snakes = "./assets/snake/{}-{}.svg"
    sections = {
        "WINDOW-GIF": f'<img src="./assets/pixel-cozy-{gif}.gif" width="100%" alt="TienNg-CS Cozy Pixel Workspace" />',
        "TYPING-SVG": f'<a href="https://git.io/typing-svg">\n{typing}\n</a>',
        "WEATHER-HUD": f"`{'  |  '.join(hud)}`",
        "CITY-3D": picture(city.format(city_dark), city.format(city_light), 'width="100%" alt="3D Contribution City"'),
        "SNAKE-SVG": picture(snakes.format(snake, "dark"), snakes.format(snake, "light"), 'width="100%" alt="contribution snake"'),
    }
    for name, body in sections.items():
        readme = replace_section(readme, name, body)
    return readme


if __name__ == "__main__":
    with open("README.md", encoding="utf-8") as f:
        text = f.read()
    text = render(text, datetime.now(ICT), fetch_weather())
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(text)
