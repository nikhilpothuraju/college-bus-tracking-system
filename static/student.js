const $ = id => document.getElementById(id);
const map = L.map("map").setView([16.506, 80.648], 13);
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

async function refresh() {
  const number = $("bus").value;
  if (!number) return;
  try {
    const res = await fetch(`/api/buses/${number}`);
    if (!res.ok) throw new Error();
    const d = await res.json();
    if (number !== $("bus").value) return;
    $("status").textContent = d.online ? `Bus ${number} is live (updated ${d.age} s ago)`
      : d.lat === null ? `Bus ${number} has not shared its location yet`
      : `Bus ${number} is offline. The map shows its last known position.`;
    $("stops").replaceChildren(...d.stops.map(s => {
      const li = document.createElement("li");
      li.textContent = s.eta === null ? s.name : `${s.name}: about ${s.eta} min`;
      return li;
    }));
    draw(number, d);
  } catch {
    $("status").textContent = "Cannot reach the server. Retrying…";
  }
}

(async () => {
  const numbers = await (await fetch("/api/buses")).json();
  numbers.forEach(n => $("bus").add(new Option(`Bus ${n}`, n)));
  const saved = localStorage.getItem("bus");
  if (numbers.includes(Number(saved))) $("bus").value = saved;
  $("bus").onchange = () => { localStorage.setItem("bus", $("bus").value); refresh(); };
  refresh();
  setInterval(refresh, 5000);
})();
