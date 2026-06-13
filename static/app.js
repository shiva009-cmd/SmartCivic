// ============================================================
// SmartCivic AI X — Core Javascript Engine v4.0
// Neural Network Canvas | Three.js Twin | GIS Maps | Drones
// ============================================================

'use strict';

// ─── Global State ───────────────────────────────────────────
let mapInstance = null;
let markersGroup = null;
let droneLayer = null;
let heatLayer = null;
let floodLayer = null;
let currentLanguage = 'en';
let twinScene = null;
let twinCamera = null;
let twinRenderer = null;
let twinAnimId = null;
let selectedAsset = null;

// ─── Multilingual Translations ───────────────────────────────
const TRANSLATIONS = {
  en: {
    'hero-title-main': 'SmartCivic AI X',
    'hero-title-sub': 'The Operating System for Future Cities',
    'hero-tagline': 'Predict. Prevent. Resolve. Transform.',
    'hero-desc': 'Autonomous AI-powered Digital Governance managing cities, municipalities, states and nations through real-time intelligence, GIS, Digital Twin Technology, IoT and Predictive Analytics.',
    'btn-report': 'Report Issue',
    'btn-explore': 'Explore Smart City',
    'btn-command': 'Launch Command Center',
    'btn-signin': 'Sign In',
  },
  hi: {
    'hero-title-main': 'स्मार्टसिविक AI X',
    'hero-title-sub': 'भविष्य के शहरों का ऑपरेटिंग सिस्टम',
    'hero-tagline': 'पूर्वानुमान। रोकें। समाधान। परिवर्तन।',
    'hero-desc': 'एआई-संचालित डिजिटल गवर्नेंस जो वास्तविक समय की बुद्धिमत्ता, जीआईएस, डिजिटल ट्विन तकनीक, आईओटी और पूर्वानुमान विश्लेषण के माध्यम से शहरों का प्रबंधन करता है।',
    'btn-report': 'समस्या रिपोर्ट करें',
    'btn-explore': 'स्मार्ट सिटी देखें',
    'btn-command': 'कमांड सेंटर लॉन्च करें',
    'btn-signin': 'साइन इन करें',
  },
  te: {
    'hero-title-main': 'స్మార్ట్‌సివిక్ AI X',
    'hero-title-sub': 'భవిష్యత్ నగరాల ఆపరేటింగ్ సిస్టమ్',
    'hero-tagline': 'అంచనా. నివారించు. పరిష్కరించు. మార్చు.',
    'btn-report': 'సమస్య నివేదించండి',
    'btn-explore': 'స్మార్ట్ సిటీ అన్వేషించండి',
  },
  ta: {
    'hero-title-main': 'ஸ்மார்ட்சிவிக் AI X',
    'hero-title-sub': 'எதிர்கால நகரங்களின் இயக்க முறைமை',
    'hero-tagline': 'கணிக்கவும். தடுக்கவும். தீர்க்கவும். மாற்றவும்.',
    'btn-report': 'பிரச்சினையை புகாரளிக்கவும்',
  },
  kn: {
    'hero-title-main': 'ಸ್ಮಾರ್ಟ್‌ಸಿವಿಕ್ AI X',
    'hero-title-sub': 'ಭವಿಷ್ಯದ ನಗರಗಳ ಆಪರೇಟಿಂಗ್ ಸಿಸ್ಟಮ್',
    'btn-report': 'ಸಮಸ್ಯೆ ವರದಿ ಮಾಡಿ',
  },
  mr: {
    'hero-title-main': 'स्मार्टसिविक AI X',
    'hero-title-sub': 'भविष्यातील शहरांचे ऑपरेटिंग सिस्टम',
    'btn-report': 'समस्या अहवाल द्या',
  },
  bn: {
    'hero-title-main': 'স্মার্টসিভিক AI X',
    'hero-title-sub': 'ভবিষ্যতের শহরের অপারেটিং সিস্টেম',
    'btn-report': 'সমস্যা রিপোর্ট করুন',
  },
  ur: {
    'hero-title-main': 'سمارٹ سوک AI X',
    'hero-title-sub': 'مستقبل کے شہروں کا آپریٹنگ سسٹم',
    'btn-report': 'مسئلہ رپورٹ کریں',
  },
};

// ─── Neural Network Particle Canvas ─────────────────────────
function initCanvasParticles() {
  const canvas = document.getElementById('canvas-net');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let W = (canvas.width = window.innerWidth);
  let H = (canvas.height = window.innerHeight);
  const COUNT = 75;

  const pts = Array.from({ length: COUNT }, () => ({
    x: Math.random() * W,
    y: Math.random() * H,
    vx: (Math.random() - 0.5) * 0.5,
    vy: (Math.random() - 0.5) * 0.5,
    r: Math.random() * 1.8 + 0.8,
  }));

  function draw() {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(0,229,255,0.5)';
    ctx.strokeStyle = 'rgba(0,229,255,0.05)';
    pts.forEach(p => {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
    });
    for (let i = 0; i < COUNT; i++) {
      for (let j = i + 1; j < COUNT; j++) {
        const d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y);
        if (d < 130) {
          ctx.globalAlpha = 1 - d / 130;
          ctx.beginPath(); ctx.moveTo(pts[i].x, pts[i].y); ctx.lineTo(pts[j].x, pts[j].y); ctx.stroke();
        }
      }
    }
    ctx.globalAlpha = 1;
    requestAnimationFrame(draw);
  }
  window.addEventListener('resize', () => { W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; });
  draw();
}

// ─── Count-up Odometer ───────────────────────────────────────
function animateOdometer(id, target) {
  const el = document.getElementById(id);
  if (!el) return;
  const t = parseInt(target, 10) || 0;
  let cur = 0;
  const step = Math.max(Math.ceil(t / 60), 1);
  const timer = setInterval(() => {
    cur = Math.min(cur + step, t);
    el.textContent = cur.toLocaleString();
    if (cur >= t) clearInterval(timer);
  }, 20);
}

function initLandingOdoms() {
  document.querySelectorAll('[data-target]').forEach(el => animateOdometer(el.id, el.dataset.target));
}

// ─── Leaflet GIS Map ─────────────────────────────────────────
function initInteractiveMap() {
  const el = document.getElementById('leaflet-map');
  if (!el || typeof L === 'undefined') return;

  mapInstance = L.map('leaflet-map', { zoomControl: false }).setView([28.6139, 77.2090], 12);
  L.control.zoom({ position: 'bottomright' }).addTo(mapInstance);

  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '© OpenStreetMap contributors © CARTO',
    subdomains: 'abcd', maxZoom: 20
  }).addTo(mapInstance);

  markersGroup = L.layerGroup().addTo(mapInstance);
  droneLayer   = L.layerGroup().addTo(mapInstance);

  mapInstance.on('move', () => {
    const c = mapInstance.getCenter();
    const latEl = document.getElementById('map-lat');
    const lngEl = document.getElementById('map-lng');
    if (latEl) latEl.textContent = c.lat.toFixed(4);
    if (lngEl) lngEl.textContent = c.lng.toFixed(4);
  });

  mapInstance.on('dblclick', e => setReportingLocation(e.latlng.lat, e.latlng.lng));

  refreshMapMarkers();
  drawDroneOrbits();
  pollDrones();

  // Layer toggle buttons
  document.querySelectorAll('.map-layer-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const layer = btn.dataset.layer;
      btn.classList.toggle('active');
      handleLayerToggle(layer, btn.classList.contains('active'));
    });
  });
}

function refreshMapMarkers() {
  if (!mapInstance || !markersGroup) return;
  markersGroup.clearLayers();
  fetch('/complaints')
    .then(r => r.json())
    .then(data => {
      (data.complaints || []).forEach(comp => {
        if (!comp.location) return;
        let color = '#4f8ef7';
        if (comp.priority_level === 'Critical') color = '#ff1744';
        else if (comp.priority_level === 'High') color = '#ffa726';
        else if (comp.status === 'Resolved') color = '#00e676';

        const icon = L.divIcon({
          html: `<div style="width:14px;height:14px;border-radius:50%;background:${color};border:2px solid #fff;box-shadow:0 0 12px ${color};"></div>`,
          className: '', iconSize: [14, 14]
        });
        L.marker([comp.location.latitude, comp.location.longitude], { icon })
          .bindPopup(`
            <div style="font-family:sans-serif;font-size:0.82rem;min-width:180px;">
              <strong style="color:#030712;font-size:0.9rem;">${comp.issue_type}</strong><br>
              <span>Status: <strong>${comp.status}</strong></span><br>
              <span>Priority: <strong>${comp.priority_level} (${comp.priority_score})</strong></span><br>
              <span>AI Confidence: ${comp.confidence}</span><br>
              <p style="margin-top:6px;font-style:italic;color:#555;">"${(comp.description || '').slice(0, 60)}..."</p>
            </div>`)
          .addTo(markersGroup);
      });
    });
}

function drawDroneOrbits() {
  if (!mapInstance) return;
  const centers = [[28.6304, 77.2177, 0.025], [28.6139, 77.2090, 0.015]];
  centers.forEach(([lat, lng, r]) => {
    const coords = [];
    for (let i = 0; i <= 360; i += 8) {
      const a = (i * Math.PI) / 180;
      coords.push([lat + r * Math.sin(a), lng + r * Math.cos(a)]);
    }
    L.polyline(coords, { color: '#00e5ff', weight: 1.5, dashArray: '6,10', opacity: 0.5 }).addTo(droneLayer);
  });
}

function pollDrones() {
  const updateDrones = () => {
    fetch('/api/drones').then(r => r.json()).then(data => {
      (data.drones || []).forEach(d => {
        const lat = d.current_lat || d.base_lat;
        const lng = d.current_lng || d.base_lng;
        const icon = L.divIcon({
          html: `<div title="${d.name}" style="font-size:18px;filter:drop-shadow(0 0 6px #00e5ff);">🛸</div>`,
          className: '', iconSize: [20, 20]
        });
        L.marker([lat, lng], { icon })
          .bindTooltip(`${d.name} — ${d.status} | 🔋${d.battery}%`, { permanent: false })
          .addTo(droneLayer);
      });
    }).catch(() => {});
  };
  updateDrones();
  setInterval(() => {
    droneLayer && droneLayer.clearLayers();
    drawDroneOrbits();
    updateDrones();
  }, 6000);
}

function handleLayerToggle(layer, active) {
  if (!mapInstance) return;
  if (layer === 'heat') {
    if (active) {
      fetch('/complaints').then(r => r.json()).then(data => {
        const latLngs = (data.complaints || []).map(c => [c.location.latitude, c.location.longitude, 0.6]);
        if (typeof L.heatLayer === 'function') {
          heatLayer = L.heatLayer(latLngs, { radius: 35, blur: 25, maxZoom: 15 }).addTo(mapInstance);
        }
      });
    } else {
      heatLayer && mapInstance.removeLayer(heatLayer);
    }
  }
  if (layer === 'flood') {
    if (active) {
      const floodZones = [[28.64, 77.22, 0.025], [28.70, 77.25, 0.04]];
      floodZones.forEach(([lat, lng, r]) => {
        const coords = [];
        for (let i = 0; i <= 360; i += 10) {
          const a = i * Math.PI / 180;
          coords.push([lat + r * Math.sin(a), lng + r * Math.cos(a)]);
        }
        if (!floodLayer) floodLayer = L.layerGroup().addTo(mapInstance);
        L.polygon(coords, { color: '#00e5ff', fillColor: '#00e5ff', fillOpacity: 0.08, weight: 1, dashArray: '4,8' }).addTo(floodLayer);
      });
    } else {
      floodLayer && mapInstance.removeLayer(floodLayer);
      floodLayer = null;
    }
  }
}

function setReportingLocation(lat, lng) {
  document.getElementById('latitude') && (document.getElementById('latitude').value = lat);
  document.getElementById('longitude') && (document.getElementById('longitude').value = lng);
  const latEl = document.getElementById('coordinate-lat');
  const lngEl = document.getElementById('coordinate-lng');
  if (latEl) latEl.textContent = lat.toFixed(5);
  if (lngEl) lngEl.textContent = lng.toFixed(5);
  const msg = document.getElementById('location-message');
  if (msg) msg.textContent = `GPS pinned: ${lat.toFixed(4)}, ${lng.toFixed(4)}`;
  runAiDuplicateCheck(lat, lng);
}

function captureUserGPS() {
  const msg = document.getElementById('location-message');
  if (!navigator.geolocation) { if (msg) msg.textContent = 'GPS unavailable.'; return; }
  if (msg) msg.textContent = 'Acquiring satellite lock...';
  navigator.geolocation.getCurrentPosition(
    pos => {
      setReportingLocation(pos.coords.latitude, pos.coords.longitude);
      mapInstance && mapInstance.setView([pos.coords.latitude, pos.coords.longitude], 15);
    },
    () => {
      const mockLat = 28.6139 + (Math.random() - 0.5) * 0.05;
      const mockLng = 77.2090 + (Math.random() - 0.5) * 0.05;
      setReportingLocation(mockLat, mockLng);
      if (msg) msg.textContent = 'GPS permission denied. Using mock coordinates.';
    },
    { enableHighAccuracy: true, timeout: 8000 }
  );
}

// ─── AI Live Diagnostics ─────────────────────────────────────
function attachAiDiagnostics() {
  const descField = document.getElementById('description');
  const feedbackBox = document.getElementById('ai-feedback-box');
  if (!descField || !feedbackBox) return;

  const map = {
    road:     { cl: 'Road Works',       conf: '96.4%', sev: 'High',   pri: 'High' },
    pothole:  { cl: 'Road Works',       conf: '97.8%', sev: 'High',   pri: 'Critical' },
    garbage:  { cl: 'Waste Management', conf: '98.1%', sev: 'High',   pri: 'High' },
    trash:    { cl: 'Waste Management', conf: '95.2%', sev: 'High',   pri: 'High' },
    water:    { cl: 'Water Services',   conf: '94.7%', sev: 'Medium', pri: 'Medium' },
    leak:     { cl: 'Water Services',   conf: '96.9%', sev: 'High',   pri: 'Critical' },
    burst:    { cl: 'Water Services',   conf: '99.1%', sev: 'High',   pri: 'Critical' },
    drain:    { cl: 'Drainage',         conf: '92.5%', sev: 'High',   pri: 'Critical' },
    flood:    { cl: 'Drainage',         conf: '98.4%', sev: 'High',   pri: 'Critical' },
    sewer:    { cl: 'Drainage',         conf: '93.8%', sev: 'High',   pri: 'High' },
    light:    { cl: 'Lighting',         conf: '97.0%', sev: 'Medium', pri: 'Medium' },
    dark:     { cl: 'Lighting',         conf: '91.5%', sev: 'Medium', pri: 'Medium' },
    signal:   { cl: 'Traffic',          conf: '94.2%', sev: 'High',   pri: 'High' },
    traffic:  { cl: 'Traffic',          conf: '88.9%', sev: 'Medium', pri: 'Medium' },
    dump:     { cl: 'Environment',      conf: '90.7%', sev: 'High',   pri: 'High' },
    tree:     { cl: 'Parks',            conf: '89.3%', sev: 'Medium', pri: 'Medium' },
  };

  descField.addEventListener('input', () => {
    const text = descField.value.trim().toLowerCase();
    if (text.length < 8) { feedbackBox.style.display = 'none'; return; }
    feedbackBox.style.display = 'block';
    let cl = 'General Services', conf = '87.2%', sev = 'Medium', pri = 'Medium';
    for (const [kw, vals] of Object.entries(map)) {
      if (text.includes(kw)) { ({ cl, conf, sev, pri } = vals); break; }
    }
    const risk = sev === 'High' ? `${Math.floor(Math.random() * 20 + 75)}%` : `${Math.floor(Math.random() * 30 + 40)}%`;
    const eta  = pri === 'Critical' ? '12-24 hrs' : pri === 'High' ? '24-48 hrs' : '48-72 hrs';
    document.getElementById('ai-class')     && (document.getElementById('ai-class').textContent = cl);
    document.getElementById('ai-conf')      && (document.getElementById('ai-conf').textContent = conf);
    document.getElementById('ai-sev')       && (document.getElementById('ai-sev').textContent = sev);
    document.getElementById('ai-priority')  && (document.getElementById('ai-priority').textContent = pri);
    document.getElementById('ai-risk')      && (document.getElementById('ai-risk').textContent = risk);
    document.getElementById('ai-eta')       && (document.getElementById('ai-eta').textContent = eta);
  });
}

function runAiDuplicateCheck(lat, lng) {
  const box = document.getElementById('ai-duplicate-alert');
  if (!box) return;
  fetch('/complaints').then(r => r.json()).then(data => {
    let found = false, type = '';
    for (const c of (data.complaints || [])) {
      if (!c.location) continue;
      const d = Math.hypot(c.location.latitude - lat, c.location.longitude - lng);
      if (d < 0.009) { found = true; type = c.issue_type; break; }
    }
    box.innerHTML = found
      ? `⚠️ <span style="color:var(--warning);font-weight:700;">Duplicate Warning:</span> Similar <em>${type}</em> issue reported nearby. AI recommends merging tickets.`
      : `✅ <span style="color:var(--success);">No duplicates detected.</span> Safe to submit new report.`;
  });
}

// ─── Voice Recognition ───────────────────────────────────────
function initSpeechRecognition() {
  const micBtn = document.getElementById('voice-mic-btn');
  const desc = document.getElementById('description');
  const status = document.getElementById('voice-status');
  if (!micBtn || !desc) return;
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { if (status) status.textContent = 'Voice unsupported'; micBtn.style.opacity = '0.4'; return; }
  const rec = new SR();
  rec.continuous = false; rec.interimResults = false; rec.lang = 'en-IN';
  micBtn.addEventListener('click', () => micBtn.classList.contains('active') ? rec.stop() : rec.start());
  rec.onstart = () => { micBtn.classList.add('active'); if (status) status.textContent = 'Listening…'; };
  rec.onend   = () => { micBtn.classList.remove('active'); if (status) status.textContent = 'Click to speak'; };
  rec.onerror = () => { micBtn.classList.remove('active'); if (status) status.textContent = 'Speech error'; };
  rec.onresult = e => {
    const t = e.results[0][0].transcript;
    desc.value = (desc.value + ' ' + t).trim();
    desc.dispatchEvent(new Event('input'));
  };
}

// ─── IoT Telemetry Polling ───────────────────────────────────
function pollIoTTelemetry() {
  const boxes = ['sensor-feed', 'admin-sensor-feed'].map(id => document.getElementById(id)).filter(Boolean);
  if (!boxes.length) return;

  const statusIcon = s => s === 'Critical' ? '🔴' : s === 'Warning' ? '🟡' : '🟢';
  const statusClass = s => s === 'Critical' ? 'critical' : s === 'Warning' ? 'warning' : 'active';

  const update = () => {
    fetch('/api/iot').then(r => r.json()).then(data => {
      const html = (data.sensors || []).map(s => `
        <div class="sensor-item ${statusClass(s.status)}" onclick="toggleSensor('${s.id}', this)" title="Click to toggle">
          <div class="sensor-info">
            <strong>${statusIcon(s.status)} ${s.id}</strong>
            <small>${s.type}</small>
          </div>
          <div>
            <span class="sensor-badge ${statusClass(s.status)}">${s.level}${s.unit || ''}</span>
          </div>
        </div>`).join('');
      boxes.forEach(b => b.innerHTML = html || '<div class="empty-state">No sensors found.</div>');
    }).catch(() => {});
  };
  update();
  setInterval(update, 7000);
}

function toggleSensor(id, el) {
  fetch(`/api/iot/toggle/${id}`, { method: 'POST' })
    .then(r => r.json())
    .then(data => {
      if (data.success) {
        const s = data.sensor;
        const cls = s.status === 'Critical' ? 'critical' : s.status === 'Warning' ? 'warning' : 'active';
        el.className = `sensor-item ${cls}`;
        const badge = el.querySelector('.sensor-badge');
        if (badge) { badge.className = `sensor-badge ${cls}`; badge.textContent = `${s.level}${s.unit || ''}`; }
      }
    }).catch(() => {});
}

// ─── Blockchain Audit Log Polling ────────────────────────────
function pollBlockchainLogs() {
  const box = document.getElementById('blockchain-feed');
  if (!box) return;
  const refresh = () => {
    fetch('/api/blockchain-logs').then(r => r.json()).then(data => {
      box.innerHTML = (data.logs || []).map(l => `
        <div class="blockchain-block">
          <div class="blockchain-block-header">
            <span>BLOCK #${l.block_index}</span>
            <span class="pill pill-${l.status.toLowerCase().replace(' ', '-')}">${l.status}</span>
          </div>
          <div class="blockchain-block-hash">${l.full_hash}</div>
          <div style="display:flex;justify-content:space-between;margin-top:4px;font-size:0.68rem;color:var(--text-dim);">
            <span>Nodes: ${l.consensus_nodes}</span>
            <span>${l.proof_type}</span>
          </div>
        </div>`).join('') || '<div class="empty-state">No blocks yet.</div>';
    }).catch(() => {});
  };
  refresh();
  setInterval(refresh, 12000);
}

// ─── Predictive Engine ────────────────────────────────────────
function loadPredictiveEngine() {
  if (!document.getElementById('predict-d7')) return;
  fetch('/api/predict').then(r => r.json()).then(data => {
    const render = (id, items) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.innerHTML = items.map(f => {
        const pct = Math.round(f.probability * 100);
        const cls = pct >= 85 ? 'critical' : pct >= 65 ? 'high' : 'medium';
        return `
          <div class="predictive-card">
            <div class="risk-row">
              <span class="risk-badge ${cls}">${cls.toUpperCase()} — ${pct}% Risk</span>
              <span style="font-family:var(--mono);font-size:0.68rem;color:var(--text-dim);">${f.id}</span>
            </div>
            <strong style="font-size:0.85rem;">${f.category}</strong>
            <span style="font-size:0.75rem;color:var(--text-dim);">📍 ${f.location}</span>
            <span style="font-size:0.72rem;color:var(--warning);">Impact: ${f.impact}</span>
            <div class="prob-bar"><div class="prob-fill" style="width:${pct}%;"></div></div>
          </div>`;
      }).join('') || '<div class="empty-state">No predictions.</div>';
    };
    render('predict-d7',  data.d7  || []);
    render('predict-d30', data.d30 || []);
    render('predict-d90', [...(data.d90 || []), ...(data.y1 || [])]);
  }).catch(() => {});
}

// ─── Emergency War Room ───────────────────────────────────────
function loadEmergencies() {
  const grid = document.getElementById('emergency-grid');
  if (!grid) return;
  fetch('/api/emergencies').then(r => r.json()).then(data => {
    grid.innerHTML = (data.emergencies || []).map(e => `
      <div class="emergency-card ${e.severity === 'High' ? 'high' : ''}">
        <div class="emg-header">
          <span class="emg-title">${e.title}</span>
          <span class="pill pill-${e.severity === 'Critical' ? 'critical' : 'high'}">${e.severity}</span>
        </div>
        <p class="emg-desc">${e.description}</p>
        <div class="emg-location">📍 ${e.location}</div>
        <div class="emg-teams">
          ${e.teams.length ? e.teams.map(t => `<span class="team-tag">${t}</span>`).join('') : '<span style="font-size:0.72rem;color:var(--text-dim);">No teams assigned</span>'}
        </div>
        <div style="display:flex;gap:8px;margin-top:6px;">
          <form method="post" action="/api/emergencies/dispatch/${e.id}" style="display:inline;">
            <input type="hidden" name="team" value="Rapid Response Squad">
            <button type="submit" class="btn btn-danger btn-xs">🚨 Dispatch Team</button>
          </form>
          <span style="font-size:0.68rem;color:${e.dispatch_status==='Dispatched'?'var(--success)':'var(--warning)'};">
            ${e.dispatch_status === 'Dispatched' ? '✅ Dispatched' : '⏳ Pending'}
          </span>
        </div>
      </div>`).join('') || '<div class="empty-state">No active emergencies.</div>';
  }).catch(() => {});
}

// ─── Drone Status Panel ───────────────────────────────────────
function loadDronePanel() {
  const box = document.getElementById('drone-panel');
  if (!box) return;
  fetch('/api/drones').then(r => r.json()).then(data => {
    box.innerHTML = (data.drones || []).map(d => `
      <div class="drone-card">
        <div class="drone-icon">🛸</div>
        <div class="drone-info">
          <div class="drone-name">${d.name}</div>
          <div class="drone-status">${d.id} | ${d.mission}</div>
        </div>
        <div style="text-align:right;">
          <div class="drone-battery">🔋 ${d.battery}%</div>
          <div class="pill ${d.status==='Scanning'?'pill-in-progress':d.status==='Standby'?'pill-resolved':'pill-assigned'}" style="font-size:0.65rem;margin-top:4px;">${d.status}</div>
        </div>
      </div>`).join('');
  }).catch(() => {});
}

// ─── Recent Reports Feed ─────────────────────────────────────
function loadRecentReportsFeed() {
  const feed = document.getElementById('complaint-feed');
  if (!feed) return;
  fetch('/complaints').then(r => r.json()).then(data => {
    const comps = (data.complaints || []).slice(0, 12);
    if (!comps.length) { feed.innerHTML = '<div class="empty-state">No reports yet. Be the first to report!</div>'; return; }
    feed.innerHTML = comps.map(c => {
      const priorityClass = c.priority_level ? c.priority_level.toLowerCase() : 'medium';
      const statusClass   = (c.status || '').toLowerCase().replace(' ', '-');
      return `
        <div class="complaint-card" id="card-${c.id}">
          <div class="cc-header">
            <span class="cc-type">⚡ ${c.issue_type}</span>
            <span class="pill pill-${statusClass}">${c.status}</span>
          </div>
          <p class="cc-desc">${(c.description || '').slice(0, 90)}…</p>
          <div class="cc-footer">
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
              <span class="pill pill-${priorityClass}">${c.priority_level}</span>
              <span style="font-size:0.7rem;color:var(--text-dim);font-family:var(--mono);">AI: ${c.confidence}</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="cc-meta">${c.region}</span>
              <button class="cc-vote-btn" onclick="upvoteIssue('${c.id}', this)" id="vote-${c.id}">▲ ${c.votes || 0}</button>
            </div>
          </div>
        </div>`;
    }).join('');
  }).catch(() => { feed.innerHTML = '<div class="empty-state">Could not load reports.</div>'; });
}

function upvoteIssue(id, btn) {
  fetch(`/api/vote/${id}`, { method: 'POST' }).then(r => r.json()).then(d => {
    if (d.success) btn.textContent = `▲ ${d.votes}`;
  }).catch(() => {});
}

// ─── CityGPT Chat ─────────────────────────────────────────────
function initChatAssistant() {
  const sendBtn = document.getElementById('chat-send-btn');
  const input   = document.getElementById('chat-input');
  const stream  = document.getElementById('chat-stream');
  if (!sendBtn || !input || !stream) return;

  const sendMessage = () => {
    const text = input.value.trim();
    if (!text) return;
    stream.innerHTML += `<div class="chat-bubble user">${text}</div>`;
    const thinking = document.createElement('div');
    thinking.className = 'chat-bubble bot';
    thinking.textContent = '◌ Processing query through CityGPT…';
    stream.appendChild(thinking);
    stream.scrollTop = stream.scrollHeight;
    input.value = '';
    fetch('/api/chat', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, lang: currentLanguage })
    }).then(r => r.json()).then(d => {
      thinking.textContent = d.response;
      stream.scrollTop = stream.scrollHeight;
    }).catch(() => { thinking.textContent = 'Network error. CityGPT temporarily offline.'; });
  };
  sendBtn.addEventListener('click', sendMessage);
  input.addEventListener('keypress', e => e.key === 'Enter' && sendMessage());
}

// ─── Host/Admin Charts ────────────────────────────────────────
function initHostCharts() {
  const ctx = document.getElementById('hostChart');
  if (!ctx || typeof Chart === 'undefined') return;
  fetch('/complaints').then(r => r.json()).then(data => {
    const comps = data.complaints || [];
    const counts = {};
    comps.forEach(c => { counts[c.issue_type] = (counts[c.issue_type] || 0) + 1; });
    new Chart(ctx, {
      type: 'bar',
      data: {
        labels: Object.keys(counts),
        datasets: [{
          label: 'Incidents',
          data: Object.values(counts),
          backgroundColor: 'rgba(0,229,255,0.35)',
          borderColor: '#00e5ff',
          borderWidth: 2, borderRadius: 8,
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#94a3b8' } } },
        scales: {
          x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.04)' } },
          y: { ticks: { color: '#94a3b8', stepSize: 1 }, grid: { color: 'rgba(255,255,255,0.04)' } }
        }
      }
    });
    animateOdometer('admin-stat-total',    comps.length);
    animateOdometer('admin-stat-received', comps.filter(c => c.status === 'Received').length);
    animateOdometer('admin-stat-progress', comps.filter(c => c.status === 'In Progress' || c.status === 'Assigned').length);
    animateOdometer('admin-stat-resolved', comps.filter(c => c.status === 'Resolved').length);
  }).catch(() => {});
}

// ─── Language Selector ────────────────────────────────────────
function initLanguageSelector() {
  const sel = document.getElementById('lang-selector');
  if (!sel) return;
  sel.addEventListener('change', () => {
    currentLanguage = sel.value;
    const dict = TRANSLATIONS[currentLanguage] || TRANSLATIONS.en;
    Object.entries(dict).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (!el) return;
      if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') el.placeholder = val;
      else el.textContent = val;
    });
  });
}

// ─── Accessibility Toggles ────────────────────────────────────
function initAccessibilityToggles() {
  const contrast = document.getElementById('contrast-toggle');
  const size     = document.getElementById('size-toggle');
  contrast && contrast.addEventListener('click', () => {
    const on = document.documentElement.getAttribute('data-contrast') === 'high';
    document.documentElement.setAttribute('data-contrast', on ? 'normal' : 'high');
    contrast.classList.toggle('active', !on);
  });
  size && size.addEventListener('click', () => {
    const lg = document.documentElement.getAttribute('data-size') === 'large';
    document.documentElement.setAttribute('data-size', lg ? 'normal' : 'large');
    size.classList.toggle('active', !lg);
  });
}

// ─── Tab Console ─────────────────────────────────────────────
function initTabs() {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const group = btn.closest('.console-tabs') || document.body;
      group.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      group.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      const target = document.getElementById('tab-' + btn.dataset.tab);
      if (target) {
        target.classList.add('active');
        // Lazy-init tab contents
        if (btn.dataset.tab === 'map') { setTimeout(() => mapInstance && mapInstance.invalidateSize(), 100); }
        if (btn.dataset.tab === 'twin') initTwinCity();
        if (btn.dataset.tab === 'emergency') { loadEmergencies(); loadDronePanel(); }
        if (btn.dataset.tab === 'predict') loadPredictiveEngine();
        if (btn.dataset.tab === 'analytics') initHostCharts();
      }
    });
  });
}

// ─── Three.js Digital Twin City ──────────────────────────────
function initTwinCity() {
  const canvas = document.getElementById('twin-canvas');
  if (!canvas || twinScene) return;
  if (typeof THREE === 'undefined') {
    canvas.parentElement.innerHTML += '<p style="text-align:center;color:var(--text-dim);padding:40px;">Three.js loading… Refresh if not visible.</p>';
    return;
  }

  // Scene setup
  twinScene = new THREE.Scene();
  twinScene.fog = new THREE.Fog(0x020810, 30, 120);
  twinCamera = new THREE.PerspectiveCamera(50, canvas.clientWidth / canvas.clientHeight, 0.1, 200);
  twinCamera.position.set(25, 22, 35);
  twinCamera.lookAt(0, 0, 0);

  twinRenderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  twinRenderer.setSize(canvas.clientWidth, canvas.clientHeight);
  twinRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  twinRenderer.shadowMap.enabled = true;

  // Lights
  const ambient = new THREE.AmbientLight(0x112244, 0.8);
  twinScene.add(ambient);
  const dirLight = new THREE.DirectionalLight(0x00e5ff, 1.5);
  dirLight.position.set(20, 40, 20);
  dirLight.castShadow = true;
  twinScene.add(dirLight);
  const pointRed = new THREE.PointLight(0xff1744, 2, 30);
  pointRed.position.set(-10, 8, -10);
  twinScene.add(pointRed);

  // Grid ground
  const grid = new THREE.GridHelper(80, 40, 0x00e5ff, 0x0a1a3c);
  grid.material.opacity = 0.3; grid.material.transparent = true;
  twinScene.add(grid);

  // Ground plane
  const groundGeo = new THREE.PlaneGeometry(80, 80);
  const groundMat = new THREE.MeshLambertMaterial({ color: 0x020810 });
  const ground = new THREE.Mesh(groundGeo, groundMat);
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.05;
  twinScene.add(ground);

  // Buildings
  const buildings = [
    { x: -12, z: -8,  w: 3, h: 18, d: 3, color: 0x0a2040 },
    { x: -7,  z: -6,  w: 4, h: 12, d: 4, color: 0x0d2850 },
    { x: -2,  z: -10, w: 3, h: 22, d: 3, color: 0x0a2040 },
    { x: 4,   z: -7,  w: 5, h: 8,  d: 5, color: 0x0f3060 },
    { x: 10,  z: -9,  w: 3, h: 16, d: 3, color: 0x0a2040 },
    { x: 14,  z: -5,  w: 4, h: 10, d: 4, color: 0x0d2850 },
    { x: -15, z: 5,   w: 4, h: 14, d: 4, color: 0x0a2040 },
    { x: -9,  z: 8,   w: 3, h: 20, d: 3, color: 0x0f3060 },
    { x: -3,  z: 6,   w: 5, h: 6,  d: 5, color: 0x0d2850 },
    { x: 5,   z: 9,   w: 3, h: 14, d: 3, color: 0x0a2040 },
    { x: 11,  z: 7,   w: 4, h: 9,  d: 4, color: 0x0d2850 },
    { x: 16,  z: 6,   w: 3, h: 18, d: 3, color: 0x0a2040 },
    { x: 0,   z: 0,   w: 6, h: 24, d: 6, color: 0x102060 }, // Central tower
  ];

  buildings.forEach((b, i) => {
    const geo = new THREE.BoxGeometry(b.w, b.h, b.d);
    const mat = new THREE.MeshLambertMaterial({ color: b.color });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(b.x, b.h / 2, b.z);
    mesh.castShadow = true; mesh.receiveShadow = true;
    mesh.userData = { type: 'Building', id: `BLD-${i+1}`, health: Math.floor(Math.random() * 40 + 60), name: i === 12 ? 'Municipal HQ' : `Block ${i+1}` };
    twinScene.add(mesh);

    // Glowing top edge
    const edges = new THREE.EdgesGeometry(geo);
    const lineMat = new THREE.LineBasicMaterial({ color: 0x00e5ff, transparent: true, opacity: 0.15 });
    const lines = new THREE.LineSegments(edges, lineMat);
    lines.position.copy(mesh.position);
    twinScene.add(lines);
  });

  // Roads
  const roadMat = new THREE.MeshLambertMaterial({ color: 0x081830 });
  [
    [0, 0, 70, 4],  // Horizontal main road
    [4, 0, 4, 70],  // Vertical main road
  ].forEach(([x, z, w, d]) => {
    const r = new THREE.Mesh(new THREE.BoxGeometry(w, 0.05, d), roadMat);
    r.position.set(x, 0, z);
    twinScene.add(r);
  });

  // Street lights
  for (let i = -15; i <= 15; i += 6) {
    [5, -5].forEach(side => {
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 4, 6), new THREE.MeshLambertMaterial({ color: 0x1a3060 }));
      post.position.set(i, 2, side);
      twinScene.add(post);
      const light = new THREE.PointLight(0xffd54f, 0.8, 10);
      light.position.set(i, 4.2, side);
      twinScene.add(light);
      const globe = new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 8), new THREE.MeshBasicMaterial({ color: 0xffd54f }));
      globe.position.set(i, 4.2, side);
      twinScene.add(globe);
    });
  }

  // Water tower
  const tower = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.2, 5, 12), new THREE.MeshLambertMaterial({ color: 0x0a3060 }));
  tower.position.set(-18, 2.5, -2);
  tower.userData = { type: 'Water Tower', id: 'WTR-01', health: 68, name: 'North Water Tower' };
  twinScene.add(tower);

  // Drone visual
  const droneMesh = new THREE.Mesh(new THREE.OctahedronGeometry(0.6), new THREE.MeshBasicMaterial({ color: 0x00e5ff, wireframe: true }));
  droneMesh.position.set(8, 12, 4);
  twinScene.add(droneMesh);

  // Raycasting for asset selection
  const raycaster = new THREE.Raycaster();
  const mouse = new THREE.Vector2();
  canvas.addEventListener('click', e => {
    const rect = canvas.getBoundingClientRect();
    mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(mouse, twinCamera);
    const hits = raycaster.intersectObjects(twinScene.children, false);
    const hit = hits.find(h => h.object.userData && h.object.userData.type);
    if (hit) showAssetInfo(hit.object.userData);
  });

  // Orbit controls simulation
  let isDragging = false, prevX = 0, prevY = 0, rotY = 0, rotX = 0.4;
  canvas.addEventListener('mousedown', e => { isDragging = true; prevX = e.clientX; prevY = e.clientY; });
  canvas.addEventListener('mousemove', e => {
    if (!isDragging) return;
    rotY += (e.clientX - prevX) * 0.008;
    rotX  = Math.max(0.1, Math.min(1.2, rotX + (e.clientY - prevY) * 0.005));
    prevX = e.clientX; prevY = e.clientY;
    const R = 48;
    twinCamera.position.set(Math.sin(rotY) * R * Math.cos(rotX), Math.sin(rotX) * R, Math.cos(rotY) * R * Math.cos(rotX));
    twinCamera.lookAt(0, 5, 0);
  });
  canvas.addEventListener('mouseup', () => isDragging = false);
  canvas.addEventListener('mouseleave', () => isDragging = false);

  // Animation loop
  const clock = new THREE.Clock();
  const animate = () => {
    twinAnimId = requestAnimationFrame(animate);
    const t = clock.getElapsedTime();
    droneMesh.position.x = 8 + Math.sin(t * 0.6) * 6;
    droneMesh.position.z = 4 + Math.cos(t * 0.6) * 6;
    droneMesh.rotation.y += 0.05;
    pointRed.intensity = 1.5 + Math.sin(t * 2) * 0.8;
    twinRenderer.render(twinScene, twinCamera);
  };
  animate();
  window.addEventListener('resize', () => {
    if (!twinCamera || !twinRenderer || !canvas) return;
    twinCamera.aspect = canvas.clientWidth / canvas.clientHeight;
    twinCamera.updateProjectionMatrix();
    twinRenderer.setSize(canvas.clientWidth, canvas.clientHeight);
  });
}

function showAssetInfo(data) {
  const panel = document.getElementById('twin-asset-info');
  if (!panel) return;
  const health = data.health || 75;
  const hcolor = health >= 75 ? '#00e676' : health >= 50 ? '#ffa726' : '#ff1744';
  panel.innerHTML = `
    <div style="margin-bottom:10px;">
      <span style="font-size:0.68rem;color:var(--text-dim);text-transform:uppercase;letter-spacing:0.08em;">${data.type}</span>
      <div style="font-weight:700;font-size:0.95rem;margin-top:2px;">${data.name || data.id}</div>
    </div>
    <div class="asset-info">
      <div class="asset-row"><span>Asset ID</span><span>${data.id}</span></div>
      <div class="asset-row"><span>Health Score</span><span style="color:${hcolor};">${health}%</span></div>
      <div class="asset-row"><span>Status</span><span>${health >= 75 ? 'Operational' : health >= 50 ? 'Needs Attention' : 'Critical'}</span></div>
    </div>
    <div class="health-bar-wrap">
      <div class="health-bar-label"><span>Asset Health</span><span style="color:${hcolor};">${health}%</span></div>
      <div class="health-bar"><div class="health-bar-fill" style="width:${health}%;background:${hcolor};"></div></div>
    </div>`;
}

// ─── Template Cards ───────────────────────────────────────────
function initTemplateCards() {
  document.querySelectorAll('.template-card').forEach(card => {
    card.addEventListener('click', () => {
      document.querySelectorAll('.template-card').forEach(c => c.classList.remove('selected'));
      card.classList.add('selected');
      const desc = document.getElementById('description');
      const type = document.getElementById('issue_type');
      if (desc && card.dataset.description) desc.value = card.dataset.description;
      if (type && card.dataset.type) type.value = card.dataset.type;
      desc && desc.dispatchEvent(new Event('input'));
    });
  });
}

// ─── Photo Preview ────────────────────────────────────────────
function initPhotoPreview() {
  const input = document.getElementById('photo');
  const preview = document.getElementById('photo-preview');
  if (!input || !preview) return;
  input.addEventListener('change', () => {
    preview.innerHTML = '';
    const f = input.files[0];
    if (!f) return;
    const img = document.createElement('img');
    img.src = URL.createObjectURL(f);
    img.onload = () => URL.revokeObjectURL(img.src);
    preview.appendChild(img);
  });
}

// ─── Credentials copy helper (login page) ────────────────────
function copyText(text) {
  navigator.clipboard.writeText(text).catch(() => {});
}

// ─── CityGPT Budget Analysis ──────────────────────────────────
function runBudgetAnalysis() {
  const box = document.getElementById('budget-output');
  if (!box) return;
  box.innerHTML = '<div class="empty-state">Analyzing city budget allocations…</div>';
  fetch('/api/citygpt/analyze', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action: 'budget' })
  }).then(r => r.json()).then(data => {
    box.innerHTML = `
      <div style="margin-bottom:12px;font-size:0.84rem;color:var(--text-dim);font-style:italic;">${data.reasoning}</div>
      ${(data.budget || []).map(b => `
        <div style="display:flex;justify-content:space-between;align-items:center;padding:10px;border-bottom:1px solid var(--border);font-size:0.84rem;">
          <span style="font-weight:600;">${b.dept}</span>
          <div style="display:flex;gap:16px;font-family:var(--mono);font-size:0.78rem;">
            <span style="color:var(--text-dim);">Current: <strong>$${b.allocated}</strong></span>
            <span style="color:var(--primary);">AI Rec: <strong>$${b.recommended}</strong></span>
            <span class="risk-badge ${b.risk === 'Critical' ? 'critical' : b.risk === 'High' ? 'high' : 'medium'}">${b.risk}</span>
          </div>
        </div>`).join('')}`;
  }).catch(() => { box.innerHTML = '<div class="empty-state">Could not fetch budget data.</div>'; });
}

// ─── Init Entry Point ─────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initCanvasParticles();
  initLandingOdoms();
  initTabs();
  initTemplateCards();
  initPhotoPreview();
  initLanguageSelector();
  initAccessibilityToggles();
  initSpeechRecognition();
  attachAiDiagnostics();
  initChatAssistant();
  loadRecentReportsFeed();
  pollIoTTelemetry();
  pollBlockchainLogs();
  initHostCharts();

  // Initialize GIS map (default first visible tab or direct map page)
  if (document.getElementById('leaflet-map')) {
    initInteractiveMap();
    loadPredictiveEngine();
  }

  // Location capture button
  const locBtn = document.getElementById('capture-location');
  locBtn && locBtn.addEventListener('click', captureUserGPS);

  // Credential tab switching (login page)
  document.querySelectorAll('.cred-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.cred-tab').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.cred-entry').forEach(e => e.classList.remove('active'));
      btn.classList.add('active');
      const target = document.getElementById('cred-' + btn.dataset.cred);
      target && target.classList.add('active');
    });
  });

  // Auto-dismiss flash messages
  setTimeout(() => {
    document.querySelectorAll('.flash-message').forEach(m => {
      m.style.transition = 'opacity 0.6s'; m.style.opacity = '0';
      setTimeout(() => m.remove(), 600);
    });
  }, 5000);
});
