import L from "leaflet";
import "leaflet/dist/leaflet.css";

/**
 * Create an interactive OpenStreetMap map for a SYNA scene or web preview.
 * The OSM standard tile server is intended for normal interactive viewing,
 * not bulk rendering, scraping, or offline tile downloads.
 */
export function createOSMMap(container, {
  center = [-7.5666, 110.8167],
  zoom = 12,
  tileUrl = "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
  maxZoom = 19,
} = {}) {
  const map = L.map(container, { scrollWheelZoom: false }).setView(center, zoom);

  L.tileLayer(tileUrl, {
    maxZoom,
    attribution:
      '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);

  return map;
}

export function addOSMMarker(map, coordinates, options = {}) {
  return L.marker(coordinates, options).addTo(map);
}

export function addOSMRoute(map, coordinates, options = {}) {
  return L.polyline(coordinates, {
    color: "#2563eb",
    weight: 5,
    opacity: 0.9,
    ...options,
  }).addTo(map);
}
