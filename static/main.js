let map;
let markersLayer;
let markersData = [];
let activeMarker = null;
let activeCard = null;

const COLORS = window.__DEFAULT_COLORS__ || {
    library: '#4a90e2',
    cafe: '#e2a64a',
    dorm: '#8e44ad',
    other: '#27ae60'
};

function initMap() {
    map = L.map('map', {
        center: [40.7295, -73.996],
        zoom: 15,
        zoomControl: true
    });
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://openstreetmap.org/copyright">OpenStreetMap</a>',
        maxZoom: 19
    }).addTo(map);
    markersLayer = L.layerGroup().addTo(map);
    fetchAndRender();
}

function fetchAndRender() {
    const params = new URLSearchParams();
    const cat = document.getElementById('filter-category').value;
    if (cat && cat !== 'all') params.set('category', cat);
    const noise = document.getElementById('filter-noise').value;
    if (noise) params.set('max_noise', noise);
    const wifi = document.getElementById('filter-wifi').value;
    if (wifi) params.set('min_wifi', wifi);
    const outlets = document.getElementById('filter-outlets').value;
    if (outlets) params.set('min_outlets', outlets);
    const url = '/api/points?' + params.toString();
    fetch(url)
        .then(r => r.json())
        .then(data => {
            markersData = data;
            renderMarkers();
            renderList();
        })
        .catch(console.error);
}

function renderMarkers() {
    markersLayer.clearLayers();
    markersData.forEach(p => {
        const color = COLORS[p.category] || '#666';
        const icon = L.divIcon({
            className: 'custom-marker',
            html: `<div style="background:${color};color:white;width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;border:2px solid white;box-shadow:0 1px 4px rgba(0,0,0,0.3)">${p.name[0]}</div>`,
            iconSize: [28, 28],
            iconAnchor: [14, 14],
            popupAnchor: [0, -16]
        });
        const marker = L.marker([p.lat, p.lng], { icon }).addTo(markersLayer);
        const stars = (n) => '★'.repeat(n) + '☆'.repeat(5-n);
        marker.bindPopup(`
            <strong>${p.name}</strong><br>
            Noise: ${stars(p.noise_level)}<br>
            WiFi: ${stars(p.wifi_speed)}<br>
            Outlets: ${stars(p.outlets)}<br>
            Occupancy: ${stars(p.occupancy)}<br>
            ${p.description ? '<em>'+p.description+'</em>' : ''}
        `);
        marker._spotId = p.id;
        marker.on('click', () => {
            setActiveMarker(p.id);
            highlightCard(p.id);
        });
    });
}

function renderList() {
    const listEl = document.getElementById('list');
    listEl.innerHTML = '';
    markersData.forEach(p => {
        const card = document.createElement('div');
        card.className = 'spot-card';
        card.dataset.id = p.id;
        const stars = (n) => '★'.repeat(n) + '☆'.repeat(5-n);
        card.innerHTML = `
            <h3>
                <span>${p.name}</span>
                <span class="badge" style="background:${COLORS[p.category] || '#666'}">${p.category}</span>
            </h3>
            <div class="meta">
                <span>🔊 ${p.noise_level}</span>
                <span>📶 ${p.wifi_speed}</span>
                <span>🔌 ${p.outlets}</span>
                <span>👥 ${p.occupancy}</span>
            </div>
        `;
        card.addEventListener('click', () => {
            setActiveMarker(p.id);
            map.setView([p.lat, p.lng], 17, { animate: true });
            highlightCard(p.id);
            // open popup
            markersLayer.eachLayer(m => {
                if (m._spotId === p.id) {
                    m.openPopup();
                }
            });
        });
        listEl.appendChild(card);
    });
}

function setActiveMarker(id) {
    // reset previous active marker style
    // since we use divIcon, we can't easily change icon; we rely on card highlight
    activeMarker = id;
}

function highlightCard(id) {
    document.querySelectorAll('.spot-card').forEach(c => c.classList.remove('active'));
    const card = document.querySelector(`.spot-card[data-id="${id}"]`);
    if (card) card.classList.add('active');
}

// Filters
['filter-category', 'filter-noise', 'filter-wifi', 'filter-outlets'].forEach(id => {
    document.getElementById(id).addEventListener('change', fetchAndRender);
    document.getElementById(id).addEventListener('input', fetchAndRender);
});

// Form
const form = document.getElementById('add-form');
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('new-name').value.trim();
    const lat = parseFloat(document.getElementById('new-lat').value);
    const lng = parseFloat(document.getElementById('new-lng').value);
    const category = document.getElementById('new-category').value;
    const description = document.getElementById('new-desc').value.trim();
    if (!name || isNaN(lat) || isNaN(lng)) return;
    const payload = { name, lat, lng, category, description, noise_level: 3, wifi_speed: 3, outlets: 3, occupancy: 1 };
    try {
        const res = await fetch('/api/points', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (res.ok) {
            form.reset();
            fetchAndRender();
        } else {
            const err = await res.json();
            alert('Error: ' + (err.error || 'unknown'));
        }
    } catch(err) {
        alert('Failed to add spot');
    }
});

// Start
document.addEventListener('DOMContentLoaded', initMap);
