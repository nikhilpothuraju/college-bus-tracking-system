from pathlib import Path

def read(p): return Path(p).read_text(encoding="utf-8")
def write(p, s): Path(p).write_text(s, encoding="utf-8")

button = '<a href="/logout"><button type="button">Log out</button></a>'
for page in ("templates/student.html", "templates/driver.html"):
    s = read(page)
    if "/logout" not in s:
        write(page, s.replace("<main>", "<main>\n" + button, 1))

s = read("templates/student.html")
s = "\n".join(l for l in s.splitlines() if "maps.googleapis" not in l)
if "leaflet" not in s:
    cdn = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min"
    tags = f'<link rel="stylesheet" href="{cdn}.css">\n<script src="{cdn}.js"></script>\n'
    s = s.replace('<script src="/static/student.js">', tags + '<script src="/static/student.js">')
write("templates/student.html", s)

new_map = """const map = L.map("map").setView([16.506, 80.648], 13);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",
  {attribution: "&copy; OpenStreetMap contributors"}).addTo(map);
const layer = L.layerGroup().addTo(map);
let drawn = null;
function draw(number, d) {
  layer.clearLayers();
  d.stops.forEach(s => L.circleMarker([s.lat, s.lng]).bindTooltip(s.name).addTo(layer));
  L.polyline(d.stops.map(s => [s.lat, s.lng])).addTo(layer);
  if (d.lat === null) return;
  L.marker([d.lat, d.lng]).bindTooltip("Bus " + number).addTo(layer);
  if (drawn !== number) map.panTo([d.lat, d.lng]);
  drawn = number;
}

"""
js = read("static/student.js")
if "let map" in js:
    a, b = js.index("let map"), js.index("async function refresh")
    write("static/student.js", js[:a] + new_map + js[b:])
print("Updated")
