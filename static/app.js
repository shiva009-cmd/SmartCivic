function updateLocationMessage(message) {
  const locationMessage = document.getElementById('location-message');
  if (locationMessage) {
    locationMessage.textContent = message;
  }
}

function setCoordinates(lat, lng) {
  const latField = document.getElementById('latitude');
  const lngField = document.getElementById('longitude');
  const latLabel = document.getElementById('coordinate-lat');
  const lngLabel = document.getElementById('coordinate-lng');
  if (latField) latField.value = lat;
  if (lngField) lngField.value = lng;
  if (latLabel) latLabel.textContent = lat.toFixed(5);
  if (lngLabel) lngLabel.textContent = lng.toFixed(5);
}

function captureLocation() {
  if (!navigator.geolocation) {
    updateLocationMessage('Geolocation is not supported by this browser.');
    return;
  }
  updateLocationMessage('Capturing location...');
  navigator.geolocation.getCurrentPosition(
    (position) => {
      const lat = position.coords.latitude;
      const lng = position.coords.longitude;
      setCoordinates(lat, lng);
      updateLocationMessage(`Captured live coordinates: ${lat.toFixed(5)}, ${lng.toFixed(5)}`);
    },
    () => {
      updateLocationMessage('Unable to retrieve your location. Please allow GPS access.');
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
  );
}

function previewPhoto(file) {
  const preview = document.getElementById('photo-preview');
  if (!preview) return;
  preview.innerHTML = '';
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const img = document.createElement('img');
    img.src = reader.result;
    img.alt = 'Photo preview';
    preview.appendChild(img);
  };
  reader.readAsDataURL(file);
}

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  const toggle = document.getElementById('theme-toggle');
  if (toggle) {
    toggle.textContent = theme === 'dark' ? '☀️ Day' : '🌙 Night';
  }
  localStorage.setItem('smartcivic-theme', theme);
}

function loadTheme() {
  const saved = localStorage.getItem('smartcivic-theme');
  applyTheme(saved === 'dark' ? 'dark' : 'light');
}

function attachTemplateSelection() {
  const templateCards = document.querySelectorAll('.template-card');
  templateCards.forEach((card) => {
    card.addEventListener('click', () => {
      const type = card.dataset.type;
      const description = card.dataset.description;
      const issueType = document.getElementById('issue_type');
      const descField = document.getElementById('description');
      if (issueType) issueType.value = type;
      if (descField && description) descField.value = description;
      templateCards.forEach((item) => item.classList.remove('selected'));
      card.classList.add('selected');
    });
  });
}

function updateComplaintFeed() {
  const feed = document.getElementById('complaint-feed');
  if (!feed) return;
  fetch('/complaints')
    .then((response) => response.json())
    .then((data) => {
      feed.innerHTML = '';
      if (!data.complaints || data.complaints.length === 0) {
        feed.innerHTML = '<p class="empty-state">No complaints submitted yet.</p>';
        return;
      }
      data.complaints.slice(0, 6).forEach((complaint) => {
        const card = document.createElement('article');
        card.className = 'complaint-card';
        card.innerHTML = `
          <div class="card-header">
            <strong>${complaint.issue_type}</strong>
            <span>${new Date(complaint.submitted_at).toLocaleString()}</span>
          </div>
          <p>${complaint.description || 'No description provided.'}</p>
          <div class="card-meta">
            <span>${complaint.department}</span>
            <span>${complaint.region}</span>
            <span>${complaint.status}</span>
          </div>
        `;
        feed.appendChild(card);
      });
    });
}

function initThemeToggle() {
  const toggle = document.getElementById('theme-toggle');
  if (!toggle) return;
  toggle.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme');
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });
}

function initPage() {
  loadTheme();
  initThemeToggle();
  attachTemplateSelection();
  updateComplaintFeed();

  const captureButton = document.getElementById('capture-location');
  if (captureButton) captureButton.addEventListener('click', captureLocation);

  const photoInput = document.getElementById('photo');
  if (photoInput) photoInput.addEventListener('change', (event) => previewPhoto(event.target.files[0]));

  captureLocation();
}

document.addEventListener('DOMContentLoaded', initPage);
