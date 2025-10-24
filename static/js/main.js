// Main JavaScript file for AgriTech website
class AgriTechApp {
    constructor() {
        this.map = null;
        this.satelliteLayer = null;
        this.currentLocation = null;
        this.predictionHistory = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        // Restore auth UI if token present
        const savedToken = localStorage.getItem('token');
        if (savedToken) {
            // We don't have user info persisted; keep UI logged-in without email, or fetch later if needed
            this.updateAuthUI(true, {});
        }
        this.loadInitialData();
        this.initializeMap();
        this.loadMarketPrices();
        this.setupSmoothScrolling();
    }

    setupEventListeners() {
        // Prediction form
        document.getElementById('prediction-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handlePrediction();
        });

        // Login form
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => {
                e.preventDefault();
                const email = (document.getElementById('login-email')?.value || '').trim();
                const password = (document.getElementById('login-password')?.value || '');
                this.handleLogin(email, password);
            });
        }

        // Register form
        const registerForm = document.getElementById('register-form');
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => {
                e.preventDefault();
                const email = (document.getElementById('register-email')?.value || '').trim();
                const password = (document.getElementById('register-password')?.value || '');
                this.handleRegister(email, password);
            });
        }

        // Logout button
        const logoutBtn = document.getElementById('btn-logout');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.logout();
            });
        }

        // State selection for weather
        document.getElementById('state-select').addEventListener('change', (e) => {
            this.loadDistricts(e.target.value);
        });

        // State selection for prediction
        document.getElementById('pred-state').addEventListener('change', (e) => {
            this.loadPredictionDistricts(e.target.value);
        });

        // Satellite layer toggles
        document.getElementById('vegetation-layer').addEventListener('change', (e) => {
            this.toggleVegetationLayer(e.target.checked);
        });

        document.getElementById('temperature-layer').addEventListener('change', (e) => {
            this.toggleTemperatureLayer(e.target.checked);
        });

        document.getElementById('precipitation-layer').addEventListener('change', (e) => {
            this.togglePrecipitationLayer(e.target.checked);
        });
    }

    setupSmoothScrolling() {
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }

    async loadInitialData() {
        try {
            // Load states for weather section
            const statesResponse = await fetch('/api/states');
            const statesData = await statesResponse.json();
            
            if (statesData.success) {
                this.populateStateSelects(statesData.states);
            }

			// Load weather data for default location (Delhi)
			this.loadWeatherData('Delhi', 'Delhi');
			// Also load soil data initially so the soil panel doesn't hang
			this.loadSoilData('Delhi', 'Delhi');
            
        } catch (error) {
            console.error('Error loading initial data:', error);
            this.showError('Failed to load initial data');
        }
    }

    populateStateSelects(states) {
        const weatherStateSelect = document.getElementById('state-select');
        const predStateSelect = document.getElementById('pred-state');
        
        states.forEach(state => {
            const option1 = new Option(state, state);
            const option2 = new Option(state, state);
            weatherStateSelect.add(option1);
            predStateSelect.add(option2);
        });
    }

    async loadDistricts(state) {
        const districtSelect = document.getElementById('district-select');
        districtSelect.innerHTML = '<option value="">Select District</option>';
        
        if (!state) return;

        try {
            // For now, we'll use some common districts
            const commonDistricts = {
                'Punjab': ['Amritsar', 'Ludhiana', 'Jalandhar', 'Patiala'],
                'Haryana': ['Gurgaon', 'Faridabad', 'Panipat', 'Karnal'],
                'Uttar Pradesh': ['Lucknow', 'Kanpur', 'Agra', 'Varanasi'],
                'Maharashtra': ['Mumbai', 'Pune', 'Nagpur', 'Nashik'],
                'Karnataka': ['Bangalore', 'Mysore', 'Hubli', 'Mangalore'],
                'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai', 'Salem'],
                'West Bengal': ['Kolkata', 'Howrah', 'Durgapur', 'Asansol'],
                'Gujarat': ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot'],
                'Rajasthan': ['Jaipur', 'Jodhpur', 'Udaipur', 'Kota'],
                'Delhi': ['Delhi']
            };

            const districts = commonDistricts[state] || ['District 1', 'District 2', 'District 3'];
            districts.forEach(district => {
                const option = new Option(district, district);
                districtSelect.add(option);
            });
        } catch (error) {
            console.error('Error loading districts:', error);
        }
    }

    async loadPredictionDistricts(state) {
        // Same as loadDistricts but for prediction form
        this.loadDistricts(state);
    }

    async loadWeatherData(state, district) {
        try {
            const response = await fetch(`/api/weather?state=${encodeURIComponent(state)}&district=${encodeURIComponent(district)}`);
            const result = await response.json();
            
            if (result.success) {
                this.displayWeatherData(result.data);
                this.updateStats(result.data);
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Error loading weather data:', error);
            this.showError('Failed to load weather data');
        }
    }

    displayWeatherData(data) {
        const weatherInfo = document.getElementById('weather-info');
        weatherInfo.innerHTML = `
            <div class="text-center">
                <h2>${data.temperature}°C</h2>
                <p class="mb-2">${data.condition}</p>
                <div class="row text-center">
                    <div class="col-6">
                        <small>Humidity<br><strong>${data.humidity}%</strong></small>
                    </div>
                    <div class="col-6">
                        <small>Wind<br><strong>${data.wind_speed} km/h</strong></small>
                    </div>
                </div>
                <div class="row text-center mt-2">
                    <div class="col-6">
                        <small>Rainfall<br><strong>${data.rainfall}mm</strong></small>
                    </div>
                    <div class="col-6">
                        <small>Pressure<br><strong>${data.pressure} hPa</strong></small>
                    </div>
                </div>
            </div>
        `;
    }

    updateStats(data) {
        document.getElementById('temperature').textContent = `${data.temperature}°C`;
        document.getElementById('humidity').textContent = `${data.humidity}%`;
        document.getElementById('rainfall').textContent = `${data.rainfall}mm`;
    }

    async loadSoilData(state, district) {
        try {
            const response = await fetch(`/api/soil?state=${encodeURIComponent(state)}&district=${encodeURIComponent(district)}`);
            const result = await response.json();
            
            if (result.success) {
                this.displaySoilData(result.data);
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Error loading soil data:', error);
            this.showError('Failed to load soil data');
        }
    }

    displaySoilData(data) {
        const soilInfo = document.getElementById('soil-info');
        soilInfo.innerHTML = `
            <div class="text-center">
                <h3>pH: ${data.ph}</h3>
                <p class="mb-2">Soil pH Level</p>
                <div class="row text-center">
                    <div class="col-6">
                        <small>Moisture<br><strong>${data.moisture}%</strong></small>
                    </div>
                    <div class="col-6">
                        <small>N<br><strong>${data.nitrogen} ppm</strong></small>
                    </div>
                </div>
                <div class="row text-center mt-2">
                    <div class="col-6">
                        <small>P<br><strong>${data.phosphorus} ppm</strong></small>
                    </div>
                    <div class="col-6">
                        <small>K<br><strong>${data.potassium} ppm</strong></small>
                    </div>
                </div>
                <div class="text-center mt-2">
                    <small>Organic Matter<br><strong>${data.organic_matter}%</strong></small>
                </div>
            </div>
        `;
    }

    updateLocationData() {
        const state = document.getElementById('state-select').value;
        const district = document.getElementById('district-select').value;
        
        if (!state || !district) {
            this.showError('Please select both state and district');
            return;
        }

        this.currentLocation = { state, district };
        this.loadWeatherData(state, district);
        this.loadSoilData(state, district);
        this.updateMapLocation(state, district);
    }

    initializeMap() {
        // Initialize map centered on India
        this.map = L.map('map').setView([20.5937, 78.9629], 5);
        
		// Base OSM layer
		this.baseOsmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
			attribution: '© OpenStreetMap contributors'
		});

		// Real satellite imagery layers
		this.satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
			attribution: '© Esri WorldImagery'
		});
		// Sentinel-2 cloudless (EOX)
		this.sentinelLayer = L.tileLayer('https://tiles.maps.eox.at/wms?service=WMTS&request=GetTile&version=1.0.0&layer=s2cloudless-2021_3857&style=default&tilematrixset=GoogleMapsCompatible&tilematrix={z}&tilerow={y}&tilecol={x}&format=image%2Fjpeg', {
			attribution: '© EOX Sentinel-2 cloudless'
		});

		// Start with satellite imagery visible
		this.satelliteLayer.addTo(this.map);

        // Add vegetation index layer (simulated)
        this.vegetationLayer = L.tileLayer('https://tiles.globalforestwatch.org/umd_tree_cover_loss/{z}/{x}/{y}.png', {
            attribution: '© Global Forest Watch'
        });

        this.toggleVegetationLayer(true);
    }

    updateMapLocation(state, district) {
        // Update map view based on location
        const locations = {
            'Delhi': [28.6139, 77.2090],
            'Mumbai': [19.0760, 72.8777],
            'Bangalore': [12.9716, 77.5946],
            'Chennai': [13.0827, 80.2707],
            'Kolkata': [22.5726, 88.3639],
            'Hyderabad': [17.3850, 78.4867],
            'Pune': [18.5204, 73.8567],
            'Ahmedabad': [23.0225, 72.5714],
            'Jaipur': [26.9124, 75.7873],
            'Lucknow': [26.8467, 80.9462]
        };

        const coords = locations[district] || locations[state] || [20.5937, 78.9629];
        this.map.setView(coords, 8);
        
        // Add marker for current location
        if (this.currentMarker) {
            this.map.removeLayer(this.currentMarker);
        }
        this.currentMarker = L.marker(coords).addTo(this.map);
        this.currentMarker.bindPopup(`<b>${district}, ${state}</b><br>Current Location`);
    }

    refreshSatelliteData() {
        // Simulate refreshing satellite data
        this.showSuccess('Satellite data refreshed successfully');
        
        // Add some random markers to simulate satellite data
        for (let i = 0; i < 5; i++) {
            const lat = 20.5937 + (Math.random() - 0.5) * 10;
            const lng = 78.9629 + (Math.random() - 0.5) * 10;
            L.circleMarker([lat, lng], {
                radius: 5,
                fillColor: '#ff6b6b',
                color: '#fff',
                weight: 1,
                opacity: 1,
                fillOpacity: 0.8
            }).addTo(this.map).bindPopup('Satellite Data Point');
        }
    }

	toggleSatelliteLayer() {
		// Cycle: Esri Satellite -> Sentinel -> OSM -> Esri Satellite
		if (this.map.hasLayer(this.satelliteLayer)) {
			this.map.removeLayer(this.satelliteLayer);
			if (this.sentinelLayer) this.sentinelLayer.addTo(this.map);
			return;
		}
		if (this.sentinelLayer && this.map.hasLayer(this.sentinelLayer)) {
			this.map.removeLayer(this.sentinelLayer);
			if (this.baseOsmLayer) this.baseOsmLayer.addTo(this.map);
			return;
		}
		if (this.baseOsmLayer && this.map.hasLayer(this.baseOsmLayer)) {
			this.map.removeLayer(this.baseOsmLayer);
			this.satelliteLayer.addTo(this.map);
			return;
		}
		// Default to satellite if none present
		this.satelliteLayer.addTo(this.map);
	}

    toggleVegetationLayer(show) {
        if (show) {
            this.vegetationLayer.addTo(this.map);
        } else {
            this.map.removeLayer(this.vegetationLayer);
        }
    }

    toggleTemperatureLayer(show) {
        // Simulate temperature layer toggle
        console.log('Temperature layer toggled:', show);
    }

    togglePrecipitationLayer(show) {
        // Simulate precipitation layer toggle
        console.log('Precipitation layer toggled:', show);
    }

    async handlePrediction() {
        const formData = {
            crop_type: document.getElementById('crop-type').value,
            year: parseInt(document.getElementById('pred-year').value),
            state_name: document.getElementById('pred-state').value,
            area: parseFloat(document.getElementById('area').value),
            production: parseFloat(document.getElementById('production').value)
        };

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            const result = await response.json();
            
            if (result.success) {
                this.displayPredictionResult(result.prediction);
                this.savePredictionToHistory(result.prediction);
            } else {
                this.showError(result.error || 'Prediction failed');
            }
        } catch (error) {
            console.error('Error making prediction:', error);
            this.showError('Failed to make prediction');
        }
    }

    displayPredictionResult(prediction) {
        const resultsDiv = document.getElementById('prediction-results');
        resultsDiv.innerHTML = `
            <div class="alert alert-success">
                <h5><i class="fas fa-check-circle me-2"></i>Prediction Complete</h5>
                <hr>
                <div class="row">
                    <div class="col-6">
                        <strong>Crop:</strong> ${prediction.crop_type}<br>
                        <strong>Year:</strong> ${prediction.year}<br>
                        <strong>State:</strong> ${prediction.state_name}
                    </div>
                    <div class="col-6">
                        <strong>Area:</strong> ${prediction.area} k ha<br>
                        <strong>Production:</strong> ${prediction.production} k tons<br>
                        <strong>Expected:</strong> ${prediction.expected_production} k tons
                    </div>
                </div>
                <hr>
                <div class="text-center">
                    <h3 class="text-primary">${prediction.predicted_yield} ${prediction.unit_yield}</h3>
                    <p class="mb-0">Predicted Yield</p>
                </div>
            </div>
        `;
    }

    savePredictionToHistory(prediction) {
        this.predictionHistory.unshift({
            ...prediction,
            timestamp: new Date().toISOString()
        });

        // Keep only last 10 predictions
        if (this.predictionHistory.length > 10) {
            this.predictionHistory = this.predictionHistory.slice(0, 10);
        }

        this.updateHistoricalData();
    }

    updateHistoricalData() {
        const historicalDiv = document.getElementById('historical-data');
        
        if (this.predictionHistory.length === 0) {
            historicalDiv.innerHTML = '<p class="text-muted">No predictions made yet</p>';
            return;
        }

        const historyHtml = this.predictionHistory.map(pred => `
            <div class="d-flex justify-content-between align-items-center border-bottom py-2">
                <div>
                    <strong>${pred.crop_type}</strong> - ${pred.state_name}<br>
                    <small class="text-muted">${new Date(pred.timestamp).toLocaleDateString()}</small>
                </div>
                <div class="text-end">
                    <strong>${pred.predicted_yield} kg/ha</strong>
                </div>
            </div>
        `).join('');

        historicalDiv.innerHTML = historyHtml;
    }

    async loadMarketPrices() {
        try {
            const response = await fetch('/api/market-prices');
            const result = await response.json();
            
            if (result.success) {
                this.displayMarketPrices(result.data);
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Error loading market prices:', error);
            this.showError('Failed to load market prices');
        }
    }

    displayMarketPrices(data) {
        const tableBody = document.getElementById('market-prices-table');
        tableBody.innerHTML = data.map(item => `
            <tr>
                <td><strong>${item.crop}</strong></td>
                <td>₹${item.price.toLocaleString()}</td>
                <td>
                    <span class="badge ${item.change_percent >= 0 ? 'bg-success' : 'bg-danger'}">
                        ${item.change_percent >= 0 ? '+' : ''}${item.change_percent}%
                    </span>
                </td>
                <td>${item.market}</td>
                <td>${this.formatTimestamp(item.timestamp)}</td>
            </tr>
        `).join('');
    }

	formatTimestamp(timestamp) {
		if (!timestamp) return 'Just now';
		const date = new Date(timestamp);
		if (isNaN(date.getTime())) return 'Just now';
        const now = new Date();
        const diffMs = now - date;
        const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
        
        if (diffHours < 1) {
            return 'Just now';
        } else if (diffHours < 24) {
            return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
        } else {
            return date.toLocaleDateString();
        }
    }

	// --- Auth helpers ---
	async handleRegister(email, password) {
		try {
			const res = await fetch('/api/register', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ email, password })
			});
			const result = await res.json();
			if (result.success) {
				localStorage.setItem('token', result.token);
				this.showSuccess('Registered successfully');
				this.updateAuthUI(true, result.user);
			} else {
				this.showError(result.error || 'Registration failed');
			}
		} catch (e) {
			this.showError('Registration failed');
		}
	}

	async handleLogin(email, password) {
		try {
			const res = await fetch('/api/login', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ email, password })
			});
			const result = await res.json();
			if (result.success) {
				localStorage.setItem('token', result.token);
				this.showSuccess('Logged in');
				this.updateAuthUI(true, result.user);
			} else {
				this.showError(result.error || 'Login failed');
			}
		} catch (e) {
			this.showError('Login failed');
		}
	}

	logout() {
		localStorage.removeItem('token');
		this.updateAuthUI(false, null);
		this.showSuccess('Logged out');
	}

	updateAuthUI(isLoggedIn, user) {
		const loginBtn = document.getElementById('btn-login');
		const registerBtn = document.getElementById('btn-register');
		const userMenu = document.getElementById('user-menu');
		if (!loginBtn || !registerBtn || !userMenu) return;
		if (isLoggedIn) {
			loginBtn.classList.add('d-none');
			registerBtn.classList.add('d-none');
			userMenu.classList.remove('d-none');
			const emailSpan = document.getElementById('user-email');
			if (emailSpan && user && user.email) emailSpan.textContent = user.email;
		} else {
			loginBtn.classList.remove('d-none');
			registerBtn.classList.remove('d-none');
			userMenu.classList.add('d-none');
		}
	}

    showError(message) {
        this.showAlert(message, 'danger');
    }

    showSuccess(message) {
        this.showAlert(message, 'success');
    }

    showAlert(message, type) {
        // Remove existing alerts
        const existingAlerts = document.querySelectorAll('.alert-temp');
        existingAlerts.forEach(alert => alert.remove());

        // Create new alert
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show alert-temp`;
        alertDiv.style.position = 'fixed';
        alertDiv.style.top = '100px';
        alertDiv.style.right = '20px';
        alertDiv.style.zIndex = '9999';
        alertDiv.style.minWidth = '300px';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(alertDiv);

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.agriTechApp = new AgriTechApp();
    // React Market Prices component (no build, via CDN)
    if (window.React && window.ReactDOM && ReactDOM.createRoot) {
        const e = React.createElement;
        function MarketPrices() {
            const [rows, setRows] = React.useState([]);
            const [loading, setLoading] = React.useState(true);
            React.useEffect(() => {
                fetch('/api/market-prices')
                    .then(r => r.json())
                    .then(res => { if (res.success) setRows(res.data); })
                    .finally(() => setLoading(false));
            }, []);
            if (loading) {
                return e('div', { className: 'text-center py-4' }, e('i', { className: 'fas fa-spinner fa-spin me-2' }), 'Loading prices...');
            }
            return e('div', { className: 'row g-3' }, rows.map((item, idx) =>
                e('div', { key: idx, className: 'col-md-4' },
                    e('div', { className: 'feature-card', style: { animation: 'fadeIn .4s ease' } },
                        e('div', { className: 'd-flex justify-content-between align-items-center' },
                            e('strong', null, item.crop),
                            e('span', { className: `badge ${item.change_percent >= 0 ? 'bg-success' : 'bg-danger'}` }, `${item.change_percent >= 0 ? '+' : ''}${item.change_percent}%`)
                        ),
                        e('div', { className: 'mt-2 text-muted' }, `₹${Number(item.price).toLocaleString()} • ${window.agriTechApp.formatTimestamp(item.timestamp)} • ${item.market}`)
                    )
                )
            ));
        }
        const rootEl = document.getElementById('market-react-root');
        if (rootEl) {
            const root = ReactDOM.createRoot(rootEl);
            root.render(React.createElement(MarketPrices));
        }
    }
});

// Global functions for HTML onclick handlers
function updateLocationData() {
    window.agriTechApp.updateLocationData();
}

function refreshSatelliteData() {
    window.agriTechApp.refreshSatelliteData();
}

function toggleSatelliteLayer() {
    window.agriTechApp.toggleSatelliteLayer();
}
