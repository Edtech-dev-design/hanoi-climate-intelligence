// ──────────────────────────────────────────────────────────────────────────────
// HANOI CLIMATE INTELLIGENCE - FRONTEND APP LOGIC
// ──────────────────────────────────────────────────────────────────────────────

// Global State
const API_BASE = (window.location.protocol === "file:" || window.location.port !== "8501")
    ? "http://127.0.0.1:8501"
    : "";

let districtBaselines = {};
let currentDistrict = "";
let sdgChartInstance = null;
let chatHistory = [];
let lastGeneratedReport = "";
let savedScenarios = [];
let latestGeneratedParameters = null;
let latestOptimizedParameters = null;
let currentSlideIndex = 0;
let isRealtimeActive = false;

// Leaflet Map Global
let mapInstance = null;
let mapMarkersGroup = null;

// District coordinates for Leaflet
const DISTRICT_COORDINATES = {
    "Hoàn Kiếm": [21.0285, 105.8542],
    "Ba Đình": [21.0360, 105.8285],
    "Đống Đa": [21.0180, 105.8290],
    "Hai Bà Trưng": [21.0125, 105.8480],
    "Tây Hồ": [21.0680, 105.8150],
    "Cầu Giấy": [21.0300, 105.7950],
    "Thanh Xuân": [21.0020, 105.8120],
    "Hoàng Mai": [20.9750, 105.8450],
    "Long Biên": [21.0350, 105.8900],
    "Hà Đông": [20.9700, 105.7750],
    "Nam Từ Liêm": [21.0150, 105.7650],
    "Bắc Từ Liêm": [21.0550, 105.7600],
    "Gia Lâm": [21.0100, 105.9400],
    "Đông Anh": [21.1350, 105.8400],
    "Sóc Sơn": [21.2580, 105.8150]
};

// DOM Elements
const districtSelect = document.getElementById("districtSelect");
const apiKeyInput = document.getElementById("apiKey");

// Sliders
const slideGreen = document.getElementById("slideGreen");
const slideConcrete = document.getElementById("slideConcrete");
const slideDensity = document.getElementById("slideDensity");
const slideTraffic = document.getElementById("slideTraffic");
const slideWater = document.getElementById("slideWater");

// Slider Labels
const valGreen = document.getElementById("valGreen");
const valConcrete = document.getElementById("valConcrete");
const valDensity = document.getElementById("valDensity");
const valTraffic = document.getElementById("valTraffic");
const valWater = document.getElementById("valWater");

// ML Output Labels
const pm25Val = document.getElementById("pm25Val");
const uhiVal = document.getElementById("uhiVal");
const eqiVal = document.getElementById("eqiVal");

// GeoAI Output Labels
const moranVal = document.getElementById("moranVal");
const ventVal = document.getElementById("ventVal");
const lurVal = document.getElementById("lurVal");

// Big Data Comparison Labels
const histPm25Val = document.getElementById("histPm25Val");
const histPm25DiffVal = document.getElementById("histPm25DiffVal");
const histUhiVal = document.getElementById("histUhiVal");
const histUhiDiffVal = document.getElementById("histUhiDiffVal");

// Visual Elements
const criGaugeVal = document.getElementById("criGaugeVal");
const criFill = document.getElementById("criFill");
const lblHeatRisk = document.getElementById("lblHeatRisk");
const lblFloodRisk = document.getElementById("lblFloodRisk");
const ipccGrid = document.getElementById("ipccGrid");

// Tabs
const tabHeaders = document.querySelectorAll(".tab-header");
const tabContents = document.querySelectorAll(".tab-content");

// Chat
const chatBox = document.getElementById("chatBox");
const chatInput = document.getElementById("chatInput");
const btnSend = document.getElementById("btnSend");
const shortcutButtons = document.querySelectorAll(".shortcuts-grid button");

// Report
const btnGenerateReport = document.getElementById("btnGenerateReport");
const reportPreview = document.getElementById("reportPreview");
const reportActions = document.getElementById("reportActions");
const btnDownloadReport = document.getElementById("btnDownloadReport");

// Impact
const btnImpactAnalysis = document.getElementById("btnImpactAnalysis");

// Ecosystem elements
const equityFill = document.getElementById("equityFill");
const equityVal = document.getElementById("equityVal");
const ecoCo2 = document.getElementById("ecoCo2");
const ecoWater = document.getElementById("ecoWater");
const ecoEnergy = document.getElementById("ecoEnergy");
const ecoHealth = document.getElementById("ecoHealth");
const ecoEconomicVal = document.getElementById("ecoEconomicVal");

// Scenario Elements
const scenarioNameInput = document.getElementById("scenarioNameInput");
const btnSaveScenario = document.getElementById("btnSaveScenario");
const savedScenariosList = document.getElementById("savedScenariosList");
const btnCompareScenarios = document.getElementById("btnCompareScenarios");
const compareResults = document.getElementById("compareResults");
const compareReportContent = document.getElementById("compareReportContent");

// Real-time Sensor Switch Elements
const chkRealtimeSensor = document.getElementById("chkRealtimeSensor");
const lblRealtimeSensor = document.getElementById("lblRealtimeSensor");
const switchIndicator = document.getElementById("switchIndicator");
const switchLabel = document.getElementById("switchLabel");

// Health Profile Elements
const healthProfileSelect = document.getElementById("healthProfileSelect");
const healthBestDistricts = document.getElementById("healthBestDistricts");
const healthWorstDistricts = document.getElementById("healthWorstDistricts");
const healthCriteriaDesc = document.getElementById("healthCriteriaDesc");

// Database forms & Table
const zonesTableBody = document.getElementById("zonesTableBody");
const formAddZone = document.getElementById("formAddZone");
const formDeleteZone = document.getElementById("formDeleteZone");
const deleteSelect = document.getElementById("deleteSelect");

function updateApiKeyStatus() {
    const key = apiKeyInput ? apiKeyInput.value.trim() : "";
    const badge = document.getElementById("connectionBadge");
    const status = document.getElementById("apiKeyStatus");
    const dot = document.getElementById("aiStatusDot");

    if (key && key.startsWith("AIza")) {
        if (badge) {
            badge.textContent = "✅ AI CONNECTED — ai9 ACTIVE";
            badge.style.background = "rgba(16,185,129,0.2)";
            badge.style.borderColor = "rgba(16,185,129,0.6)";
            badge.style.color = "#10b981";
        }
        if (status) status.textContent = "🟢 Key hợp lệ";
        if (dot) { dot.style.background = "#10b981"; dot.style.boxShadow = "0 0 8px #10b981"; }
    } else if (key) {
        if (badge) {
            badge.textContent = "⚠️ KEY KHÔNG HỢP LỆ — Cần AIza...";
            badge.style.background = "rgba(251,191,36,0.15)";
            badge.style.borderColor = "rgba(251,191,36,0.5)";
            badge.style.color = "#fbbf24";
        }
        if (status) status.textContent = "🟡 Key phải bắt đầu bằng AIza...";
        if (dot) { dot.style.background = "#fbbf24"; dot.style.boxShadow = "0 0 8px #fbbf24"; }
    } else {
        if (badge) {
            badge.textContent = "⚙️ NHẬP API KEY ĐỂ KẾT NỐI";
            badge.style.background = "";
            badge.style.borderColor = "";
            badge.style.color = "";
        }
        if (status) status.textContent = "🔴 Chưa có key — AI trả lời hướng dẫn";
        if (dot) { dot.style.background = "#ef4444"; dot.style.boxShadow = "0 0 8px #ef4444"; }
    }
}

function saveApiKey() {
    const key = apiKeyInput ? apiKeyInput.value.trim() : "";
    if (key) {
        localStorage.setItem("gemini_api_key", key);
        updateApiKeyStatus();
        // Flash button feedback
        const btn = document.getElementById("btnSaveKey");
        if (btn) {
            const orig = btn.textContent;
            btn.textContent = "✓ Đã lưu!";
            btn.style.color = "#10b981";
            setTimeout(() => { btn.textContent = orig; btn.style.color = "#fbbf24"; }, 1500);
        }
    }
}

// ──────────────────────────────────────────────────────────────────────────────
// INITIALIZATION
// ──────────────────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", async () => {
    initIPCCMatrix();
    initLeafletMap();
    await fetchDistricts();
    initRadarChart();
    setupEventListeners();
    updateSimulation();
});

// Render the Y=5 (top) to Y=1 (bottom) IPCC matrix cells
function initIPCCMatrix() {
    if (!ipccGrid) return;
    ipccGrid.innerHTML = "";
    for (let r = 0; r < 5; r++) {
        const L = 5 - r;
        for (let c = 0; c < 5; c++) {
            const I = c + 1;
            const prod = L * I;
            
            let riskClass = "r-low";
            if (prod > 16) riskClass = "r-severe";
            else if (prod > 9) riskClass = "r-high";
            else if (prod > 4) riskClass = "r-med";
            
            const cell = document.createElement("div");
            cell.className = `ipcc-cell ${riskClass}`;
            cell.dataset.r = r;
            cell.dataset.c = c;
            cell.textContent = `${L},${I}`;
            ipccGrid.appendChild(cell);
        }
    }
    const overlay = document.createElement("div");
    overlay.id = "dotsOverlay";
    overlay.style.position = "absolute";
    overlay.style.top = "0";
    overlay.style.left = "0";
    overlay.style.width = "100%";
    overlay.style.height = "100%";
    overlay.style.pointerEvents = "none";
    ipccGrid.appendChild(overlay);
}

// Initialize Leaflet Map
function initLeafletMap() {
    if (typeof L === 'undefined') {
        console.warn("Leaflet is not loaded. Map will be disabled.");
        return;
    }
    const mapContainer = document.getElementById('map');
    if (!mapContainer) return;
    
    // Center of Hanoi
    const hanoiCoord = [21.0285, 105.8542];
    mapInstance = L.map('map', {
        zoomControl: true,
        scrollWheelZoom: false
    }).setView(hanoiCoord, 12);
    
    // Add OpenStreetMap dark carto tiles or standard osm tiles
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(mapInstance);
    
    mapMarkersGroup = L.layerGroup().addTo(mapInstance);
    
    // Invalidate size to ensure Map is fully and correctly drawn
    setTimeout(() => {
        if (mapInstance) {
            mapInstance.invalidateSize();
        }
    }, 200);
}

// Fetch list of districts from FastAPI
async function fetchDistricts() {
    try {
        const response = await fetch(API_BASE + "/api/districts");
        districtBaselines = await response.json();
        
        if (districtSelect) {
            districtSelect.innerHTML = "";
            Object.keys(districtBaselines).forEach(d => {
                const opt = document.createElement("option");
                opt.value = d;
                opt.textContent = d;
                if (d === "Đống Đa") opt.selected = true; // default select
                districtSelect.appendChild(opt);
            });
            currentDistrict = districtSelect.value;
        } else {
            currentDistrict = "Đống Đa";
        }
        loadDistrictBaseline(currentDistrict);
        updateHealthRecommendations();
    } catch (err) {
        console.error("Failed to fetch districts:", err);
    }
}

// Load baseline info into sliders
function loadDistrictBaseline(districtName) {
    const baseline = districtBaselines[districtName];
    if (!baseline) return;
    
    if (slideGreen) slideGreen.value = baseline.green;
    if (slideConcrete) slideConcrete.value = baseline.concrete;
    if (slideDensity) slideDensity.value = baseline.density;
    if (slideTraffic) slideTraffic.value = baseline.traffic;
    if (slideWater) slideWater.value = baseline.water;
    
    // Move Leaflet map view
    const coord = DISTRICT_COORDINATES[districtName];
    if (coord && mapInstance && typeof L !== 'undefined') {
        mapInstance.setView(coord, 13);
    }
    
    updateSliderLabels();
    fetchZones(districtName);
}

function updateSliderLabels() {
    if (valGreen && slideGreen) valGreen.textContent = `${slideGreen.value}%`;
    if (valConcrete && slideConcrete) valConcrete.textContent = `${slideConcrete.value}%`;
    if (valDensity && slideDensity) valDensity.textContent = Number(slideDensity.value).toLocaleString();
    if (valTraffic && slideTraffic) valTraffic.textContent = slideTraffic.value;
    if (valWater && slideWater) valWater.textContent = `${Number(slideWater.value).toFixed(1)} km`;
}

// Initialize Radar Chart using Chart.js
function initRadarChart() {
    if (typeof Chart === 'undefined') {
        console.warn("Chart.js is not loaded. Radar chart will be disabled.");
        return;
    }
    const canvas = document.getElementById("sdgRadarChart");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    Chart.defaults.color = "#94a3b8";
    Chart.defaults.font.family = "'Outfit', sans-serif";
    
    sdgChartInstance = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: [
                'SDG 3: Sức khỏe', 
                'SDG 11: Đô thị', 
                'SDG 13: Khí hậu',
                'SDG 6: Nước sạch', 
                'SDG 15: Hệ sinh thái'
            ],
            datasets: [
                {
                    label: 'Kịch bản mô phỏng',
                    data: [50, 50, 50, 50, 50],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.25)',
                    borderWidth: 2,
                    pointBackgroundColor: '#34d399',
                    pointBorderColor: '#fff',
                    pointRadius: 4
                },
                {
                    label: 'Mục tiêu tối ưu UN',
                    data: [100, 100, 100, 100, 100],
                    borderColor: '#34d399',
                    borderDash: [5, 5],
                    backgroundColor: 'rgba(0,0,0,0)',
                    borderWidth: 1,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    angleLines: { color: 'rgba(255, 255, 255, 0.08)' },
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    pointLabels: {
                        font: { size: 10, weight: '600' },
                        color: '#94a3b8'
                    },
                    ticks: { display: false, maxTicksLimit: 5 },
                    suggestedMin: 0,
                    suggestedMax: 100
                }
            },
            plugins: {
                legend: {
                    display: true,
                    labels: { boxWidth: 12, font: { size: 10 } }
                }
            }
        }
    });
}

// ──────────────────────────────────────────────────────────────────────────────
// SIMULATION UPDATE ENGINE
// ──────────────────────────────────────────────────────────────────────────────
async function updateSimulation() {
    let response;
    try {
        if (isRealtimeActive) {
            const baseline = districtBaselines[currentDistrict];
            if (baseline) {
                if (slideGreen) slideGreen.value = baseline.green;
                if (slideConcrete) slideConcrete.value = baseline.concrete;
                if (slideDensity) slideDensity.value = baseline.density;
                if (slideTraffic) slideTraffic.value = baseline.traffic;
                if (slideWater) slideWater.value = baseline.water;
                updateSliderLabels();
            }
            response = await fetch(API_BASE + `/api/realtime-sensor?district=${encodeURIComponent(currentDistrict)}`);
        } else {
            const payload = {
                green: slideGreen ? parseFloat(slideGreen.value) : 15.0,
                concrete: slideConcrete ? parseFloat(slideConcrete.value) : 60.0,
                density: slideDensity ? parseFloat(slideDensity.value) : 8500.0,
                traffic: slideTraffic ? parseFloat(slideTraffic.value) : 50.0,
                water_dist: slideWater ? parseFloat(slideWater.value) : 3.0,
                district: currentDistrict
            };
            response = await fetch(API_BASE + "/api/predict", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
        }
        
        const metrics = await response.json();
        if (!metrics || metrics.detail) {
            console.warn("Invalid metrics returned from API:", metrics);
            return;
        }
        
        // Update ML labels
        if (pm25Val && metrics.pm25 !== undefined) pm25Val.textContent = metrics.pm25.toFixed(1);
        if (uhiVal && metrics.uhi !== undefined) uhiVal.textContent = `+${metrics.uhi.toFixed(2)}`;
        if (eqiVal && metrics.eqi !== undefined) eqiVal.textContent = metrics.eqi.toFixed(1);
        
        // Update GeoAI Labels
        if (moranVal && metrics.morans_i !== undefined) moranVal.textContent = metrics.morans_i.toFixed(2);
        if (ventVal && metrics.ucl_ventilation !== undefined) ventVal.textContent = metrics.ucl_ventilation.toFixed(2);
        if (lurVal && metrics.lur_exposure !== undefined) lurVal.textContent = metrics.lur_exposure.toFixed(1);
        
        // Update Big Data Comparison Labels
        if (histPm25Val && metrics.hist_pm25_avg !== undefined) histPm25Val.textContent = metrics.hist_pm25_avg.toFixed(1);
        if (histPm25DiffVal && metrics.hist_pm25_diff_pct !== undefined) {
            histPm25DiffVal.textContent = (metrics.hist_pm25_diff_pct >= 0 ? "+" : "") + metrics.hist_pm25_diff_pct.toFixed(1) + "%";
            histPm25DiffVal.style.color = metrics.hist_pm25_diff_pct < 0 ? "#34d399" : "#ef4444";
        }
        if (histUhiVal && metrics.hist_uhi_avg !== undefined) histUhiVal.textContent = (metrics.hist_uhi_avg >= 0 ? "+" : "") + metrics.hist_uhi_avg.toFixed(2);
        if (histUhiDiffVal && metrics.hist_uhi_diff_pct !== undefined) {
            histUhiDiffVal.textContent = (metrics.hist_uhi_diff_pct >= 0 ? "+" : "") + metrics.hist_uhi_diff_pct.toFixed(1) + "%";
            histUhiDiffVal.style.color = metrics.hist_uhi_diff_pct < 0 ? "#34d399" : "#ef4444";
        }

        adjustCardColors(metrics.pm25, metrics.uhi, metrics.eqi, metrics.morans_i, metrics.ucl_ventilation, metrics.lur_exposure);
        
        // Update Gauge CRI
        if (criGaugeVal && metrics.resilience_score !== undefined) criGaugeVal.textContent = metrics.resilience_score.toFixed(1);
        if (criFill && metrics.resilience_score !== undefined) {
            const angle = metrics.resilience_score * 3.6;
            criFill.style.background = `conic-gradient(var(--vnu-blue) 0deg, var(--vnu-blue) ${angle}deg, rgba(255, 255, 255, 0.05) ${angle}deg, rgba(255, 255, 255, 0.05) 360deg)`;
        }
        
        // Update Radar
        if (sdgChartInstance && metrics.sdg3 !== undefined) {
            sdgChartInstance.data.datasets[0].data = [
                metrics.sdg3,
                metrics.sdg11,
                metrics.sdg13,
                metrics.sdg6,
                metrics.sdg15
            ];
            sdgChartInstance.update();
        }
        
        // Update IPCC matrix
        updateIPCCMatrixDots(metrics);
        
        // Update Advanced Ecosystem Services Metrics
        if (equityVal && metrics.green_equity !== undefined) equityVal.textContent = `${metrics.green_equity.toFixed(1)}%`;
        if (equityFill && metrics.green_equity !== undefined) equityFill.style.width = `${metrics.green_equity}%`;
        
        if (ecoCo2 && metrics.co2_seq !== undefined) ecoCo2.textContent = Math.round(metrics.co2_seq).toLocaleString();
        if (ecoWater && metrics.runoff_ret !== undefined) ecoWater.textContent = Math.round(metrics.runoff_ret).toLocaleString();
        if (ecoEnergy && metrics.energy_saving !== undefined) ecoEnergy.textContent = Math.round(metrics.energy_saving).toLocaleString();
        if (ecoHealth && metrics.health_cost_saved !== undefined) ecoHealth.textContent = metrics.health_cost_saved.toFixed(1);
        if (ecoEconomicVal && metrics.economic_value !== undefined) ecoEconomicVal.textContent = metrics.economic_value.toFixed(2);
        
        // Update Satellite & WMO global indexes
        const satAerosol = document.getElementById("satAerosolVal");
        const satLst = document.getElementById("satLstVal");
        const wmoPrecip = document.getElementById("wmoPrecipVal");
        const satNo2 = document.getElementById("satNo2Val");
        const satAlbedo = document.getElementById("satAlbedoVal");
        const wmoAlert = document.getElementById("wmoAlertVal");
        
        if (satAerosol && metrics.aerosol_index !== undefined) satAerosol.textContent = metrics.aerosol_index.toFixed(2);
        if (satLst && metrics.landsat_lst_anomaly !== undefined) satLst.textContent = (metrics.landsat_lst_anomaly >= 0 ? "+" : "") + metrics.landsat_lst_anomaly.toFixed(2);
        if (wmoPrecip && metrics.wmo_precip_mm !== undefined) wmoPrecip.textContent = metrics.wmo_precip_mm.toFixed(1);
        if (satNo2 && metrics.no2_column_mol_m2 !== undefined) satNo2.textContent = metrics.no2_column_mol_m2.toExponential(2) + " mol/m²";
        if (satAlbedo && metrics.surface_albedo !== undefined) satAlbedo.textContent = metrics.surface_albedo.toFixed(2);
        if (wmoAlert && metrics.wmo_alert !== undefined) {
            wmoAlert.textContent = metrics.wmo_alert;
            if (metrics.wmo_alert === "NORMAL") {
                wmoAlert.style.color = "#10b981"; // green
            } else if (metrics.wmo_alert.includes("WARNING")) {
                wmoAlert.style.color = "#fbbf24"; // yellow
            } else {
                wmoAlert.style.color = "#ef4444"; // red
            }
        }
        
        // Update Real-time AI Advisory Feed
        updateLiveAdvisory(metrics);
        
    } catch (err) {
        console.error("Failed to run prediction:", err);
    }
}

function adjustCardColors(pm25, uhi, eqi, moran, vent, lur) {
    const pmColor = pm25 < 15 ? "#34d399" : (pm25 < 25 ? "#fbbf24" : "#ef4444");
    if (pm25Val) pm25Val.style.color = pmColor;
    
    const uhiColor = uhi < 1.5 ? "#34d399" : (uhi < 3.0 ? "#fbbf24" : "#ef4444");
    if (uhiVal) uhiVal.style.color = uhiColor;
    
    const eqiColor = eqi > 75 ? "#34d399" : (eqi > 50 ? "#fbbf24" : "#ef4444");
    if (eqiVal) eqiVal.style.color = eqiColor;

    if (moranVal) {
        moranVal.style.color = moran < 0.3 ? "#34d399" : (moran < 0.6 ? "#fbbf24" : "#ef4444");
    }
    if (ventVal) {
        ventVal.style.color = vent > 0.65 ? "#34d399" : (vent > 0.45 ? "#fbbf24" : "#ef4444");
    }
    if (lurVal) {
        lurVal.style.color = lur < 45 ? "#34d399" : (lur < 70 ? "#fbbf24" : "#ef4444");
    }
}

function updateIPCCMatrixDots(m) {
    if (lblHeatRisk) {
        lblHeatRisk.textContent = m.heat_label;
        lblHeatRisk.style.color = m.heat_color;
        lblHeatRisk.style.fontWeight = "bold";
    }
    
    if (lblFloodRisk) {
        lblFloodRisk.textContent = m.flood_label;
        lblFloodRisk.style.color = m.flood_color;
        lblFloodRisk.style.fontWeight = "bold";
    }
    
    const cellWidth = 45;
    const cellHeight = 45;
    
    const overlay = document.getElementById("dotsOverlay");
    if (!overlay) return;
    overlay.innerHTML = "";
    
    const heatRow = 5 - m.heat_l;
    const heatCol = m.heat_i - 1;
    
    const floodRow = 5 - m.flood_l;
    const floodCol = m.flood_i - 1;
    
    let heatX = heatCol * cellWidth + 14;
    let heatY = heatRow * cellHeight + 14;
    
    let floodX = floodCol * cellWidth + 14;
    let floodY = floodRow * cellHeight + 14;
    
    if (heatRow === floodRow && heatCol === floodCol) {
        heatX -= 6;
        heatY -= 6;
        floodX += 6;
        floodY += 6;
    }
    
    const heatDot = document.createElement("div");
    heatDot.className = "ipcc-dot ipcc-heat";
    heatDot.style.left = `${heatX}px`;
    heatDot.style.top = `${heatY}px`;
    heatDot.textContent = "▲";
    heatDot.title = `Sốc nhiệt: rủi ro ${m.heat_label}`;
    overlay.appendChild(heatDot);
    
    const floodDot = document.createElement("div");
    floodDot.className = "ipcc-dot ipcc-flood";
    floodDot.style.left = `${floodX}px`;
    floodDot.style.top = `${floodY}px`;
    floodDot.textContent = "●";
    floodDot.title = `Ngập lụt: rủi ro ${m.flood_label}`;
    overlay.appendChild(floodDot);
}

// ──────────────────────────────────────────────────────────────────────────────
// EVENT LISTENERS
// ──────────────────────────────────────────────────────────────────────────────
function setupEventListeners() {
    if (apiKeyInput) {
        const storedKey = localStorage.getItem("gemini_api_key");
        if (storedKey) {
            apiKeyInput.value = storedKey;
        }
        updateApiKeyStatus();
        
        apiKeyInput.addEventListener("input", () => {
            localStorage.setItem("gemini_api_key", apiKeyInput.value.trim());
            updateApiKeyStatus();
        });
    }

    if (districtSelect) {
        districtSelect.addEventListener("change", () => {
            currentDistrict = districtSelect.value;
            loadDistrictBaseline(currentDistrict);
            updateSimulation();
            updateHealthRecommendations();
        });
    }
    
    const sliders = [slideGreen, slideConcrete, slideDensity, slideTraffic, slideWater];
    sliders.forEach(slide => {
        if (slide) {
            slide.addEventListener("input", () => {
                updateSliderLabels();
                updateSimulation();
            });
        }
    });

    if (chkRealtimeSensor) {
        chkRealtimeSensor.addEventListener("change", function() {
            isRealtimeActive = this.checked;
            
            // Disable/enable sliders
            const slidersToToggle = [slideGreen, slideConcrete, slideDensity, slideTraffic, slideWater];
            slidersToToggle.forEach(slide => {
                if (slide) slide.disabled = isRealtimeActive;
            });
            
            if (isRealtimeActive) {
                if (lblRealtimeSensor) {
                    lblRealtimeSensor.style.background = "rgba(16, 185, 129, 0.25)";
                    lblRealtimeSensor.style.borderColor = "rgba(16, 185, 129, 0.8)";
                    lblRealtimeSensor.style.boxShadow = "0 0 10px rgba(16, 185, 129, 0.4)";
                }
                if (switchLabel) switchLabel.textContent = "Cảm Biến: BẬT";
                if (switchIndicator) switchIndicator.style.transform = "scale(1.2)";
                
                // When sensor is turned ON, reset sliders to district baseline
                loadDistrictBaseline(currentDistrict);
            } else {
                if (lblRealtimeSensor) {
                    lblRealtimeSensor.style.background = "rgba(16, 185, 129, 0.1)";
                    lblRealtimeSensor.style.borderColor = "rgba(16, 185, 129, 0.25)";
                    lblRealtimeSensor.style.boxShadow = "none";
                }
                if (switchLabel) switchLabel.textContent = "Cảm Biến Thực";
                if (switchIndicator) switchIndicator.style.transform = "scale(1.0)";
            }
            
            updateSimulation();
        });
    }

    if (healthProfileSelect) {
        healthProfileSelect.addEventListener("change", () => {
            updateHealthRecommendations();
        });
    }
    
    // Tabs click handlers
    tabHeaders.forEach(header => {
        header.addEventListener("click", () => {
            tabHeaders.forEach(h => h.classList.remove("active"));
            tabContents.forEach(c => {
                c.classList.remove("active");
                c.style.display = "none";
            });
            header.classList.add("active");
            const targetContent = document.getElementById(header.dataset.tab);
            if (targetContent) {
                targetContent.classList.add("active");
                targetContent.style.display = "flex";
                // Reset scroll position on tab change
                const scrollWrapper = targetContent.querySelector(".tab-scroll-wrapper");
                if (scrollWrapper) scrollWrapper.scrollTop = 0;
            }
            if (mapInstance) {
                setTimeout(() => { mapInstance.invalidateSize(); }, 100);
                setTimeout(() => { mapInstance.invalidateSize(); }, 350);
            }
        });
    });
    
    // Initialize: ensure active tab is shown correctly
    tabContents.forEach(c => {
        c.style.display = c.classList.contains("active") ? "flex" : "none";
    });
    
    if (btnSend) btnSend.addEventListener("click", sendMessage);
    if (chatInput) {
        chatInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") sendMessage();
        });
    }
    
    shortcutButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            sendDirectQuery(btn.dataset.query);
        });
    });
    
    if (btnGenerateReport) btnGenerateReport.addEventListener("click", generateESGReport);
    if (btnDownloadReport) btnDownloadReport.addEventListener("click", downloadESGReport);
    if (btnImpactAnalysis) btnImpactAnalysis.addEventListener("click", runImpactAnalysis);
    
    // Scenario Manager events
    if (btnSaveScenario) btnSaveScenario.addEventListener("click", saveScenario);
    if (btnCompareScenarios) btnCompareScenarios.addEventListener("click", runScenarioComparison);
    
    if (formAddZone) formAddZone.addEventListener("submit", addZoneSubmit);
    if (formDeleteZone) formDeleteZone.addEventListener("submit", deleteZoneSubmit);

    // GenAI Scenario Planner & Carousel Gallery
    const btnGenScenario = document.getElementById("btnGenScenario");
    const btnApplyGenParameters = document.getElementById("btnApplyGenParameters");
    if (btnGenScenario) {
        btnGenScenario.addEventListener("click", generateScenarioPlan);
    }
    if (btnApplyGenParameters) {
        btnApplyGenParameters.addEventListener("click", applyScenarioPlan);
    }

    // VNU Math Optimizer Event
    const btnRunOptimization = document.getElementById("btnRunOptimization");
    if (btnRunOptimization) {
        btnRunOptimization.addEventListener("click", runVNUMathOptimization);
    }

    // Multi-Agent Debate Event
    const btnRunDebate = document.getElementById("btnRunDebate");
    if (btnRunDebate) {
        btnRunDebate.addEventListener("click", runMultiAgentDebate);
    }

    // Carousel Navigation
    const btnCarouselPrev = document.getElementById("btnCarouselPrev");
    const btnCarouselNext = document.getElementById("btnCarouselNext");
    if (btnCarouselPrev) {
        btnCarouselPrev.addEventListener("click", () => moveCarousel(-1));
    }
    if (btnCarouselNext) {
        btnCarouselNext.addEventListener("click", () => moveCarousel(1));
    }

    // Carousel dots
    document.querySelectorAll(".carousel-dot").forEach(dot => {
        dot.addEventListener("click", (e) => {
            const slideIdx = parseInt(e.target.dataset.slide);
            showSlide(slideIdx);
        });
    });

    const btnDistribute = document.getElementById("btnDistributeGreening");
    if (btnDistribute) {
        btnDistribute.addEventListener("click", distributeGreeningToZones);
    }
}

// ──────────────────────────────────────────────────────────────────────────────
// CHAT FUNCTIONALITY
// ──────────────────────────────────────────────────────────────────────────────
async function sendMessage() {
    const text = chatInput ? chatInput.value.trim() : "";
    if (!text) return;
    
    if (chatInput) chatInput.value = "";
    appendMessage("user", "Nhà quy hoạch (Bạn)", text);
    await callChatAPI(text);
}

function sendDirectQuery(queryText) {
    appendMessage("user", "Nhà quy hoạch (Bạn)", queryText);
    callChatAPI(queryText);
}

function appendMessage(role, sender, text) {
    const cls = role === "user" ? "chat-user" : "chat-assistant";
    const msg = document.createElement("div");
    msg.className = `chat-message ${cls}`;
    
    const meta = document.createElement("div");
    meta.className = "chat-meta";
    meta.textContent = sender;
    msg.appendChild(meta);
    
    const body = document.createElement("div");
    body.className = "chat-text";
    body.innerHTML = parseMarkdown(text);
    msg.appendChild(body);
    
    if (chatBox) {
        chatBox.appendChild(msg);
        chatBox.scrollTop = chatBox.scrollHeight;
    }
    
    chatHistory.push({ role, content: text });
}

async function callChatAPI(messageText) {
    // ── Payload đơn giản — Server tự build toàn bộ data context ──────────────
    const payload = {
        message: messageText,
        history: chatHistory,
        district: currentDistrict || "Đống Đa",   // Gợi ý quận, không bắt buộc
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };

    const typing = document.createElement("div");
    typing.className = "chat-message chat-assistant typing-indicator";
    typing.innerHTML = "<div class='chat-meta'>🤖 ai9 — Hanoi Intelligence</div><div class='chat-text'>ai9 đang tư duy và tổng hợp dữ liệu 15 quận...</div>";
    if (chatBox) {
        chatBox.appendChild(typing);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    try {
        // ── Gọi endpoint thống nhất /api/ai-query ────────────────────────────
        const response = await fetch(API_BASE + "/api/ai-query", {
            method: "POST",
            headers: { "Content-Type": "application/json; charset=utf-8" },
            body: JSON.stringify(payload)
        });

        if (chatBox && chatBox.contains(typing)) {
            chatBox.removeChild(typing);
        }

        if (!response.ok) {
            throw new Error("HTTP error " + response.status);
        }

        // ── Tạo bubble chat để stream vào ────────────────────────────────────
        const msg = document.createElement("div");
        msg.className = "chat-message chat-assistant";

        const meta = document.createElement("div");
        meta.className = "chat-meta";
        meta.textContent = "🤖 ai9 — Hanoi Climate Intelligence";
        msg.appendChild(meta);

        const body = document.createElement("div");
        body.className = "chat-text";
        msg.appendChild(body);

        if (chatBox) {
            chatBox.appendChild(msg);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        // ── Đọc SSE stream ────────────────────────────────────────────────────
        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let fullResponseText = "";
        let buffer = "";

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop(); // Giữ dòng còn dang dở

            for (const line of lines) {
                const trimmed = line.trim();
                if (trimmed.startsWith("data: ")) {
                    try {
                        const jsonStr = trimmed.substring(6).trim();
                        const parsed = JSON.parse(jsonStr);
                        if (parsed.text) {
                            fullResponseText += parsed.text;
                            body.innerHTML = parseMarkdown(fullResponseText);
                            if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
                        }
                    } catch (e) {
                        // Bỏ qua dòng JSON không hoàn chỉnh
                    }
                }
            }
        }

        // Xử lý buffer còn lại
        if (buffer && buffer.trim().startsWith("data: ")) {
            try {
                const jsonStr = buffer.trim().substring(6).trim();
                const parsed = JSON.parse(jsonStr);
                if (parsed.text) {
                    fullResponseText += parsed.text;
                    body.innerHTML = parseMarkdown(fullResponseText);
                }
            } catch(e) {}
        }

        chatHistory.push({ role: "assistant", content: fullResponseText });

        if (window.MathJax) {
            window.MathJax.typesetPromise();
        }
    } catch (err) {
        if (chatBox && chatBox.contains(typing)) {
            chatBox.removeChild(typing);
        }
        console.error("ai9 Query error:", err);
        appendMessage("assistant", "🤖 ai9", "⚠️ Kết nối bị gián đoạn. Kiểm tra server đang chạy tại http://127.0.0.1:8501");
    }
}


// Simple Markdown to HTML parser
function parseMarkdown(md) {
    let html = md
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
        
    html = html.replace(/^### (.*$)/gim, '<h3>$1</h3>');
    html = html.replace(/^#### (.*$)/gim, '<h4>$1</h4>');
    html = html.replace(/^## (.*$)/gim, '<h2>$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1>$1</h1>');
    
    html = html.replace(/\*\*(.*?)\*\*/g, '<b>$1</b>');
    
    // Tables
    const lines = html.split('\n');
    let inTable = false;
    let tableHtml = "";
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line.startsWith('|') && line.endsWith('|')) {
            if (!inTable) {
                inTable = true;
                tableHtml = "<table class='parsed-table'>";
            }
            if (line.includes(':---') || line.includes('---:')) {
                continue;
            }
            const cols = line.split('|').map(c => c.trim()).filter(c => c !== "");
            const isHeader = i === 0 || (i > 0 && lines[i - 1].includes('---')) || line.includes('**Kịch Bản**') || line.includes('**Chỉ Số**');
            
            tableHtml += "tr" === "tr" ? "<tr>" : "";
            cols.forEach(col => {
                if (isHeader) {
                    tableHtml += `<th>${col}</th>`;
                } else {
                    tableHtml += `<td>${col}</td>`;
                }
            });
            tableHtml += "</tr>";
        } else {
            if (inTable) {
                inTable = false;
                tableHtml += "</table>";
                lines[i] = tableHtml + "\n" + lines[i];
            }
        }
    }
    html = lines.join('\n');
    
    html = html.replace(/^\s*-\s+(.*$)/gim, '<li>$1</li>');
    html = html.replace(/^\s*\*\s+(.*$)/gim, '<li>$1</li>');
    html = html.replace(/(<li>.*<\/li>)/gim, '<ul>$1</ul>');
    html = html.replace(/\n/g, '<br>');
    
    return html;
}

// ──────────────────────────────────────────────────────────────────────────────
// ESG REPORT GENERATION
// ──────────────────────────────────────────────────────────────────────────────
async function generateESGReport() {
    const pm25 = pm25Val ? parseFloat(pm25Val.textContent) : 42.0;
    const uhi = uhiVal ? parseFloat(uhiVal.textContent.replace("+","")) : 2.5;
    const eqi = eqiVal ? parseFloat(eqiVal.textContent) : 60.0;
    const cri = criGaugeVal ? parseFloat(criGaugeVal.textContent) : 55.0;
    
    const payload = {
        district: currentDistrict,
        green: slideGreen ? parseFloat(slideGreen.value) : 15.0,
        concrete: slideConcrete ? parseFloat(slideConcrete.value) : 60.0,
        density: slideDensity ? parseFloat(slideDensity.value) : 8500.0,
        traffic: slideTraffic ? parseFloat(slideTraffic.value) : 50.0,
        water_dist: slideWater ? parseFloat(slideWater.value) : 3.0,
        pm25: pm25,
        uhi: uhi,
        resilience_score: cri,
        sdg11: sdgChartInstance ? sdgChartInstance.data.datasets[0].data[1] : 50,
        sdg13: sdgChartInstance ? sdgChartInstance.data.datasets[0].data[2] : 50,
        sdg3: sdgChartInstance ? sdgChartInstance.data.datasets[0].data[0] : 50,
        sdg6: sdgChartInstance ? sdgChartInstance.data.datasets[0].data[3] : 50,
        sdg15: sdgChartInstance ? sdgChartInstance.data.datasets[0].data[4] : 50,
        heat_risk_label: lblHeatRisk ? lblHeatRisk.textContent : "Trung bình",
        flood_risk_label: lblFloodRisk ? lblFloodRisk.textContent : "Trung bình",
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };
    
    const reportWrapper = document.getElementById("esgReportPreviewWrapper");
    if (reportWrapper) reportWrapper.style.display = "block";
    const compareReportWrapper = document.getElementById("compareResults");
    if (compareReportWrapper) compareReportWrapper.style.display = "none";
    
    if (reportPreview) reportPreview.innerHTML = "<p style='text-align: center; color:#93c5fd; font-style: italic; margin-top: 50px;'>AI đang biên soạn Báo Cáo Quy Chuẩn ESG... Vui lòng đợi trong giây lát...</p>";
    if (reportActions) reportActions.style.display = "none";
    
    try {
        const response = await fetch(API_BASE + "/api/report", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        lastGeneratedReport = data.report;
        if (reportPreview) reportPreview.innerHTML = parseMarkdown(data.report);
        if (reportActions) reportActions.style.display = "block";
        
        if (window.MathJax) {
            window.MathJax.typesetPromise();
        }
    } catch (err) {
        console.error("Report API error:", err);
        if (reportPreview) reportPreview.innerHTML = "<p style='text-align: center; color:#ef4444; margin-top: 50px;'>⚠️ Lỗi khi xuất báo cáo ESG đô thị.</p>";
    }
}

function downloadESGReport() {
    if (!lastGeneratedReport) return;
    const blob = new Blob([lastGeneratedReport], { type: "text/markdown;charset=utf-8" });
    const link = document.createElement("a");
    const date = new Date().toISOString().slice(0,10).replace(/-/g,"");
    link.href = URL.createObjectURL(blob);
    link.download = `bao_cao_esg_${currentDistrict}_${date}.md`;
    link.click();
}

// ──────────────────────────────────────────────────────────────────────────────
// IMPACT ANALYSIS
// ──────────────────────────────────────────────────────────────────────────────
async function runImpactAnalysis() {
    const baseline = districtBaselines[currentDistrict] || {};
    const payload = {
        district: currentDistrict,
        green_base: baseline.green || 15.0,
        green_sim: slideGreen ? parseFloat(slideGreen.value) : 15.0,
        concrete_base: baseline.concrete || 60.0,
        concrete_sim: slideConcrete ? parseFloat(slideConcrete.value) : 60.0,
        density_base: baseline.density || 8000,
        density_sim: slideDensity ? parseFloat(slideDensity.value) : 8500,
        traffic_base: baseline.traffic || 50.0,
        traffic_sim: slideTraffic ? parseFloat(slideTraffic.value) : 50.0,
        water_base: baseline.water || 3.0,
        water_sim: slideWater ? parseFloat(slideWater.value) : 3.0,
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };
    
    appendMessage("user", "Nhà quy hoạch (Bạn)", `⚡ Hãy thực hiện Phân Tích Tác Động Quy Hoạch của kịch bản mô phỏng hiện tại đối với quận ${currentDistrict}.`);
    
    const typing = document.createElement("div");
    typing.className = "chat-message chat-assistant typing-indicator";
    typing.innerHTML = "<div class='chat-meta'>Chuyên gia AI (VNU Hanoi)</div><div class='chat-text'>Hội đồng khoa học VNU đang tiến hành thẩm định và phân tích tác động sinh thái đa chiều...</div>";
    if (chatBox) {
        chatBox.appendChild(typing);
        chatBox.scrollTop = chatBox.scrollHeight;
    }
    
    try {
        const response = await fetch(API_BASE + "/api/analyze-impact", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        if (chatBox && chatBox.contains(typing)) {
            chatBox.removeChild(typing);
        }
        const data = await response.json();
        appendMessage("assistant", "Chuyên gia AI (VNU Hanoi)", data.report);
        
        if (window.MathJax) {
            window.MathJax.typesetPromise();
        }
    } catch (err) {
        if (chatBox && chatBox.contains(typing)) {
            chatBox.removeChild(typing);
        }
        console.error("Impact API error:", err);
        appendMessage("assistant", "Chuyên gia AI (VNU Hanoi)", "⚠️ Lỗi hệ thống: Không thể hoàn thành phân tích tác động khí hậu đô thị.");
    }
}

// ──────────────────────────────────────────────────────────────────────────────
// SCENARIO COMPARATOR LOGIC
// ──────────────────────────────────────────────────────────────────────────────
function saveScenario() {
    const name = scenarioNameInput ? scenarioNameInput.value.trim() : "";
    if (!name) {
        alert("Vui lòng nhập tên kịch bản!");
        return;
    }
    
    const currentScenario = {
        id: "scen_" + Date.now(),
        name: name,
        green: slideGreen ? parseFloat(slideGreen.value) : 15.0,
        concrete: slideConcrete ? parseFloat(slideConcrete.value) : 60.0,
        density: slideDensity ? parseFloat(slideDensity.value) : 8500.0,
        traffic: slideTraffic ? parseFloat(slideTraffic.value) : 50.0,
        water_dist: slideWater ? parseFloat(slideWater.value) : 3.0
    };
    
    savedScenarios.push(currentScenario);
    if (scenarioNameInput) scenarioNameInput.value = "";
    
    renderSavedScenariosList();
}

function renderSavedScenariosList() {
    const titleSpan = document.querySelector("#scenarioSummaryTitle span");
    if (titleSpan) {
        titleSpan.textContent = `💾 Quản Lý Kịch Bản (${savedScenarios.length})`;
    }
    
    savedScenariosList.innerHTML = "";
    
    if (savedScenarios.length === 0) {
        savedScenariosList.innerHTML = '<p class="no-scenarios">Chưa lưu kịch bản nào. Hãy kéo các slider và lưu kịch bản.</p>';
        btnCompareScenarios.disabled = true;
        return;
    }
    
    savedScenarios.forEach((scen, idx) => {
        const item = document.createElement("div");
        item.className = "scenario-list-item";
        
        item.innerHTML = `
            <div class="scenario-item-info">
                <input type="checkbox" id="chk_${scen.id}" class="scenario-chk" data-id="${scen.id}" checked />
                <label for="chk_${scen.id}"><b>${scen.name}</b> (Phủ xanh: ${scen.green}%)</label>
            </div>
            <button class="btn-delete-scenario" data-id="${scen.id}">Xóa</button>
        `;
        savedScenariosList.appendChild(item);
    });
    
    // Bind delete events
    document.querySelectorAll(".btn-delete-scenario").forEach(btn => {
        btn.addEventListener("click", (e) => {
            const id = e.target.dataset.id;
            savedScenarios = savedScenarios.filter(s => s.id !== id);
            renderSavedScenariosList();
            checkCompareButtonState();
        });
    });
    
    // Bind checkbox change events
    document.querySelectorAll(".scenario-chk").forEach(chk => {
        chk.addEventListener("change", checkCompareButtonState);
    });
    
    checkCompareButtonState();
}

function checkCompareButtonState() {
    const checkedChks = document.querySelectorAll(".scenario-chk:checked");
    // Enable compare button if at least 2 scenarios are checked
    btnCompareScenarios.disabled = checkedChks.length < 2;
}

async function runScenarioComparison() {
    const checkedChks = document.querySelectorAll(".scenario-chk:checked");
    const selectedIds = Array.from(checkedChks).map(chk => chk.dataset.id);
    const scenariosToCompare = savedScenarios.filter(s => selectedIds.includes(s.id));
    
    if (scenariosToCompare.length < 2) return;
    
    // Format payload
    const payload = {
        district: currentDistrict,
        scenarios: scenariosToCompare.map(s => ({
            name: s.name,
            green: s.green,
            concrete: s.concrete,
            density: s.density,
            traffic: s.traffic,
            water_dist: s.water_dist
        })),
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };
    
    const wrapper = document.getElementById("esgReportPreviewWrapper");
    if (wrapper) wrapper.style.display = "none";
    
    if (compareResults) compareResults.style.display = "block";
    if (compareReportContent) compareReportContent.innerHTML = "<p style='text-align: center; color:#93c5fd; font-style: italic; margin-top: 30px;'>Hội đồng AI đang lập báo cáo đối đối kịch bản quy hoạch VNU...</p>";
    
    try {
        const response = await fetch(API_BASE + "/api/compare-scenarios", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        if (compareReportContent) compareReportContent.innerHTML = parseMarkdown(data.report);
        
        if (window.MathJax) {
            window.MathJax.typesetPromise();
        }
    } catch (err) {
        console.error("Compare scenarios API error:", err);
        if (compareReportContent) compareReportContent.innerHTML = "<p style='text-align: center; color:#ef4444; margin-top: 30px;'>⚠️ Lỗi hệ thống khi tiến hành đối sánh.</p>";
    }
}

// ──────────────────────────────────────────────────────────────────────────────
// ZONES DATABASE & FORMS
// ──────────────────────────────────────────────────────────────────────────────
async function fetchZones(districtName) {
    try {
        const response = await fetch(API_BASE + `/api/zones?district=${encodeURIComponent(districtName)}`);
        const zones = await response.json();
        
        // Render table
        if (zonesTableBody) zonesTableBody.innerHTML = "";
        if (deleteSelect) deleteSelect.innerHTML = "";
        
        const zoneTypesMapping = {
            "green_anchor": "Vùng xanh lõi (bảo vệ)",
            "green_corridor": "Hành lang xanh",
            "heat_hotspot": "Điểm nóng (phủ xanh)",
            "development_cool": "Khu phát triển - xây mát",
        };
        
        // Clear map markers before adding new ones
        if (mapMarkersGroup) {
            mapMarkersGroup.clearLayers();
        }
        
        if (zones.length === 0) {
            const row = document.createElement("tr");
            row.innerHTML = `<td colspan="6" style="text-align:center; color:#64748b;">Chưa có dữ liệu vùng con cho quận này.</td>`;
            if (zonesTableBody) zonesTableBody.appendChild(row);
            return;
        }
        
        zones.forEach((z, idx) => {
            // 1. Render Table row
            const row = document.createElement("tr");
            row.innerHTML = `
                <td><b>${z.id}</b></td>
                <td>${z.name}</td>
                <td><span class="vnu-badge" style="background:#1e293b; color:#34d399;">${zoneTypesMapping[z.zone_type] || z.zone_type}</span></td>
                <td>${z.green_coverage_pct}%</td>
                <td style="color:${z.heat_risk === 'thấp' ? '#34d399' : (z.heat_risk === 'trung bình' ? '#fbbf24' : '#ef4444')}">${z.heat_risk}</td>
                <td>${z.area_ha ? z.area_ha.toFixed(1) : '—'} ha</td>
            `;
            if (zonesTableBody) zonesTableBody.appendChild(row);
            
            // Populate delete select
            const opt = document.createElement("option");
            opt.value = z.id;
            opt.textContent = `${z.id} - ${z.name}`;
            if (deleteSelect) deleteSelect.appendChild(opt);
            
            // 2. Render GIS Map Circular overlay
            const baseCoord = DISTRICT_COORDINATES[z.district] || [21.0285, 105.8542];
            
            // Use coordinates if available, otherwise apply calculated offset
            let lat = baseCoord[0];
            let lon = baseCoord[1];
            
            // Apply slight offset to distribute zones visually around center if needed
            const latOffset = ((idx * 17) % 31 - 15) * 0.0007;
            const lonOffset = ((idx * 23) % 31 - 15) * 0.0007;
            
            lat += latOffset;
            lon += lonOffset;
            
            // Select color based on zone type
            let color = "#10b981"; // green corridor (emerald)
            if (z.zone_type === "green_anchor") color = "#22c55e"; // green anchor (green)
            else if (z.zone_type === "heat_hotspot") color = "#ef4444"; // hotspot (red)
            else if (z.zone_type === "development_cool") color = "#14b8a6"; // dev cool (teal)
            
            // Scale circle radius based on area (hectares)
            const radius = Math.sqrt(z.area_ha || 10) * 110; 
            
            if (mapInstance && mapMarkersGroup && typeof L !== 'undefined') {
                const circle = L.circle([lat, lon], {
                    color: color,
                    fillColor: color,
                    fillOpacity: 0.35,
                    radius: radius
                }).addTo(mapMarkersGroup);
                
                const popupContent = `
                    <div style="font-family:'Outfit', sans-serif;">
                        <h4 style="margin:0 0 5px; color:#f97316; font-family:'Lora', serif;">${z.name}</h4>
                        <span class="vnu-badge" style="background:#1e293b; color:#fff; font-size:9px; padding:2px 6px;">
                            ${zoneTypesMapping[z.zone_type] || z.zone_type}
                        </span>
                        <div style="margin-top:6px; font-size:11px;">
                            • Diện tích: <b>${z.area_ha ? z.area_ha.toFixed(1) : '—'} ha</b><br>
                            • Cây xanh: <b>${z.green_coverage_pct}%</b><br>
                            • Đảo nhiệt: <b style="color:${z.heat_risk==='thấp' ? '#34d399' : '#ef4444'}">${z.heat_risk}</b>
                        </div>
                        <p style="margin:6px 0 0; font-size:9.5px; color:#94a3b8; border-top:1px solid rgba(255,255,255,0.05); padding-top:4px;">
                            <i>${z.notes || 'Chưa ghi chú'}</i>
                        </p>
                    </div>
                `;
                circle.bindPopup(popupContent);
            }
        });
    } catch (err) {
        console.error("Failed to fetch zones:", err);
    }
}

async function addZoneSubmit(e) {
    e.preventDefault();
    const payload = {
        id: document.getElementById("addId").value.trim(),
        name: document.getElementById("addName").value.trim(),
        district: currentDistrict,
        ward: document.getElementById("addWard").value.trim(),
        zone_type: document.getElementById("addType").value,
        green_coverage_pct: parseFloat(document.getElementById("addGreen").value),
        heat_risk: document.getElementById("addHeat").value,
        area_ha: parseFloat(document.getElementById("addArea").value),
        notes: document.getElementById("addNotes").value.trim()
    };
    
    try {
        const response = await fetch(API_BASE + "/api/zones/add", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        if (response.ok) {
            alert("Đã thêm vùng quy hoạch mới thành công!");
            formAddZone.reset();
            fetchZones(currentDistrict);
        } else {
            const err = await response.json();
            alert(`Lỗi: ${err.detail}`);
        }
    } catch (err) {
        console.error("Add zone error:", err);
        alert("Lỗi kết nối khi lưu vùng quy hoạch mới.");
    }
}

async function deleteZoneSubmit(e) {
    e.preventDefault();
    const zoneId = deleteSelect.value;
    if (!zoneId) return;
    
    if (!confirm(`Bạn có chắc chắn muốn xóa vùng ${zoneId} khỏi cơ sở dữ liệu?`)) {
        return;
    }
    
    try {
        const response = await fetch(API_BASE + "/api/zones/delete", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: zoneId })
        });
        
        if (response.ok) {
            alert("Đã xóa vùng quy hoạch thành công.");
            fetchZones(currentDistrict);
        } else {
            const err = await response.json();
            alert(`Lỗi: ${err.detail}`);
        }
    } catch (err) {
        console.error("Delete zone error:", err);
        alert("Lỗi kết nối khi xóa vùng quy hoạch.");
    }
}

// ──────────────────────────────────────────────────────────────────────────────
/* CAROUSEL GALLERY LOGIC */
// ──────────────────────────────────────────────────────────────────────────────
function showSlide(idx) {
    const slides = document.querySelectorAll(".carousel-slide");
    const dots = document.querySelectorAll(".carousel-dot");
    if (slides.length === 0) return;
    
    if (idx >= slides.length) {
        currentSlideIndex = 0;
    } else if (idx < 0) {
        currentSlideIndex = slides.length - 1;
    } else {
        currentSlideIndex = idx;
    }
    
    slides.forEach(slide => slide.classList.remove("active"));
    dots.forEach(dot => dot.classList.remove("active"));
    
    slides[currentSlideIndex].classList.add("active");
    if (dots[currentSlideIndex]) {
        dots[currentSlideIndex].classList.add("active");
    }
}

function moveCarousel(direction) {
    showSlide(currentSlideIndex + direction);
}

// Auto-slide every 7 seconds
setInterval(() => {
    const tabGenAI = document.getElementById("tabGenAI");
    if (tabGenAI && tabGenAI.classList.contains("active")) {
        moveCarousel(1);
    }
}, 7000);

// ──────────────────────────────────────────────────────────────────────────────
/* GENERATIVE AI PLANNER LOGIC */
// ──────────────────────────────────────────────────────────────────────────────
async function generateScenarioPlan() {
    const btnGenScenario = document.getElementById("btnGenScenario");
    const genaiBriefContent = document.getElementById("genaiBriefContent");
    const genaiActionsArea = document.getElementById("genaiActionsArea");
    
    const goalSelect = document.getElementById("genGoalSelect");
    const promptInput = document.getElementById("genPromptInput");
    
    if (!btnGenScenario || !genaiBriefContent || !genaiActionsArea) return;
    
    btnGenScenario.disabled = true;
    btnGenScenario.textContent = "AI ĐANG LẬP KỊCH BẢN QUY HOẠCH...";
    genaiBriefContent.innerHTML = "<p style='text-align: center; color:#93c5fd; font-style: italic; margin-top: 60px;'>Hội đồng AI VNU đang lập kịch bản quy hoạch thực chứng và giải trình khoa học... Vui lòng đợi...</p>";
    genaiActionsArea.style.display = "none";
    
    const payload = {
        district: currentDistrict,
        goal: goalSelect ? goalSelect.value : "net_zero",
        custom_prompt: promptInput ? promptInput.value.trim() : "",
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };
    
    try {
        const response = await fetch(API_BASE + "/api/generate-scenario", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        if (!response.ok) {
            throw new Error("API request failed");
        }
        
        const data = await response.json();
        latestGeneratedParameters = {
            green: data.green,
            concrete: data.concrete,
            density: data.density,
            traffic: data.traffic,
            water_dist: data.water_dist
        };
        
        genaiBriefContent.innerHTML = parseMarkdown(data.justification);
        genaiActionsArea.style.display = "block";
        
        if (window.MathJax) {
            window.MathJax.typesetPromise();
        }
    } catch (err) {
        console.error("Generate scenario error:", err);
        genaiBriefContent.innerHTML = "<p style='text-align: center; color:#ef4444; margin-top: 60px;'>⚠️ Lỗi hệ thống: Không thể khởi tạo kịch bản AI tạo sinh. Hãy thử lại hoặc kiểm tra API Key.</p>";
    } finally {
        btnGenScenario.disabled = false;
        btnGenScenario.textContent = "🚀 AI PHÁT SINH KỊCH BẢN QUY HOẠCH";
    }
}

async function applyScenarioPlan() {
    if (!latestGeneratedParameters) {
        alert("Chưa có kịch bản quy hoạch nào được sinh ra!");
        return;
    }
    
    if (slideGreen) slideGreen.value = latestGeneratedParameters.green;
    if (slideConcrete) slideConcrete.value = latestGeneratedParameters.concrete;
    if (slideDensity) slideDensity.value = latestGeneratedParameters.density;
    if (slideTraffic) slideTraffic.value = latestGeneratedParameters.traffic;
    if (slideWater) slideWater.value = latestGeneratedParameters.water_dist;
    
    updateSliderLabels();
    await updateSimulation();
    
    alert("Đã áp dụng thành công kịch bản AI tạo sinh lên bộ giả lập! Hệ thống đã tự động chạy lại dự báo Học máy.");
}

function updateHealthRecommendations() {
    const profileSelect = document.getElementById("healthProfileSelect");
    if (!profileSelect) return;
    const profile = profileSelect.value;
    const criteriaDesc = document.getElementById("healthCriteriaDesc");
    const bestContainer = document.getElementById("healthBestDistricts");
    const worstContainer = document.getElementById("healthWorstDistricts");
    if (!bestContainer || !worstContainer) return;
    
    let criteriaText = "";
    if (profile === "respiratory") {
        criteriaText = `Theo hướng dẫn của <b>WHO 2021</b>, nồng độ PM2.5 năm trung bình không được vượt quá <b>5 µg/m³</b>. Người nhạy cảm hô hấp cần tránh vùng tập trung Moran's I cao (>0.5) và chỉ số thông gió UCL thấp (<0.45) vì dễ hình thành bẫy khói bụi hẻm phố.`;
    } else if (profile === "cardiovascular") {
        criteriaText = `Theo khuyến nghị của <b>Hiệp hội Tim mạch thế giới & IPCC AR6</b>, hiện tượng stress nhiệt UHI (>2.5°C) kết hợp mật độ bê tông cao gia tăng đáng kể nguy cơ đột quỵ ở người cao tuổi. Ưu tiên các quận có mảng xanh lớn che phủ bóng mát.`;
    } else if (profile === "pediatric") {
        criteriaText = `Theo nghiên cứu từ <b>UNICEF & US EPA</b>, trẻ em hít thở lượng không khí nhiều hơn người lớn so với thể trọng. Cần ưu tiên khu vực có chỉ số phơi nhiễm LUR cực thấp (<45) và khoảng cách nước mặt gần để giảm bụi mịn lơ lửng tầm thấp.`;
    } else {
        criteriaText = `Theo tiêu chuẩn <b>IPCC Đô thị Xanh</b>, nâng cao chất lượng sống toàn diện yêu cầu chỉ số EQI > 70. Người nhạy cảm cần chọn khu vực có sự kết hợp hài hòa giữa độ thông thoáng tự nhiên UCL và mật độ dân cư vừa phải.`;
    }
    criteriaDesc.innerHTML = criteriaText;
    
    const scores = [];
    Object.keys(districtBaselines).forEach(d => {
        const base = districtBaselines[d];
        if (!base) return;
        
        let score = 50;
        
        const pm25 = base.pm25 || 42.0;
        const uhi = base.uhi || 2.5;
        const green = base.green || 15.0;
        const concrete = base.concrete || 60.0;
        const traffic = base.traffic || 50.0;
        const density = base.density || 8000;
        
        const moran = 0.85 * (concrete / 100) + 0.15 * (traffic / 100) - 0.45 * (green / 100);
        const vent = 1.0 - (0.5 * (concrete / 100) + 0.35 * (density / 45000) + 0.15 * (traffic / 100));
        const lur = (0.35 * concrete + 0.25 * (density / 450) + 0.3 * traffic);
        
        if (profile === "respiratory") {
            score -= (pm25 - 20) * 1.5;
            score += (vent - 0.5) * 40;
            score -= (moran - 0.3) * 30;
            score -= (lur - 50) * 0.5;
        } else if (profile === "cardiovascular") {
            score -= (uhi - 1.5) * 15;
            score += (green - 15) * 1.2;
            score -= (concrete - 50) * 0.8;
            score -= (density / 1000) * 0.6;
        } else if (profile === "pediatric") {
            score -= (pm25 - 20) * 1.2;
            score -= (lur - 40) * 1.0;
            score -= (traffic - 40) * 0.8;
            score += (green - 15) * 0.8;
        } else {
            const eqi = 100 - (pm25 / 98 * 40 + uhi / 6 * 30 + (100 - green) * 0.3);
            score = eqi;
        }
        
        scores.push({ name: d, score: score, pm25: pm25, uhi: uhi, green: green });
    });
    
    scores.sort((a, b) => b.score - a.score);
    
    bestContainer.innerHTML = "";
    scores.slice(0, 3).forEach((item, idx) => {
        const card = document.createElement("div");
        card.setAttribute("style", "background: rgba(16, 185, 129, 0.05); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 6px; padding: 10px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;");
        card.innerHTML = `
            <div>
                <span style="font-weight: 700; color: white;">${idx + 1}. Quận ${item.name}</span><br>
                <span style="font-size: 0.72rem; color: #a7f3d0;">PM2.5: ${item.pm25.toFixed(1)} µg/m³ | UHI: +${item.uhi.toFixed(2)}°C</span>
            </div>
            <span class="vnu-badge" style="background:#10b981; color: white; border-radius: 4px; padding: 2px 8px; font-size: 0.7rem;">Phù hợp</span>
        `;
        bestContainer.appendChild(card);
    });
    
    worstContainer.innerHTML = "";
    scores.slice(-3).reverse().forEach((item, idx) => {
        const card = document.createElement("div");
        card.setAttribute("style", "background: rgba(239, 68, 68, 0.05); border: 1px solid rgba(239, 68, 68, 0.2); border-radius: 6px; padding: 10px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;");
        card.innerHTML = `
            <div>
                <span style="font-weight: 700; color: white;">${idx + 1}. Quận ${item.name}</span><br>
                <span style="font-size: 0.72rem; color: #fca5a5;">PM2.5: ${item.pm25.toFixed(1)} µg/m³ | UHI: +${item.uhi.toFixed(2)}°C</span>
            </div>
            <span class="vnu-badge" style="background:#ef4444; color: white; border-radius: 4px; padding: 2px 8px; font-size: 0.7rem;">Cần cải thiện</span>
        `;
        worstContainer.appendChild(card);
    });
}

// ──────────────────────────────────────────────────────────────────────────────
// VNU MATH OPTIMIZER LOGIC (C++ / PYTHON REGIONAL SOLVER)
// ──────────────────────────────────────────────────────────────────────────────
async function runVNUMathOptimization() {
    const btnRun = document.getElementById("btnRunOptimization");
    const optResultContent = document.getElementById("optResultContent");
    const optTargetSelect = document.getElementById("optTargetSelect");
    
    if (!btnRun || !optResultContent || !optTargetSelect) return;
    
    btnRun.disabled = true;
    btnRun.textContent = "ĐANG TÌM PHƯƠNG ÁN TỐI ƯU...";
    optResultContent.style.display = "block";
    optResultContent.innerHTML = "<p style='text-align: center; color:#f97316; font-style: italic; margin-top: 20px;'>Hệ thống C++ Hybrid đang giải ma trận ràng buộc và lập mô phỏng quy hoạch tối ưu...</p>";
    
    const payload = {
        district: currentDistrict,
        target: optTargetSelect.value,
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };
    
    try {
        const response = await fetch(API_BASE + "/api/optimize-zone", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        if (!response.ok) {
            throw new Error("Lỗi kết nối máy chủ");
        }
        
        const data = await response.json();
        
        // Save optimized parameters to global state
        latestOptimizedParameters = {
            green: data.green,
            concrete: data.concrete,
            density: data.density,
            traffic: data.traffic,
            water_dist: data.water_dist
        };
        
        // Get baseline parameters for comparison
        const baseline = districtBaselines[currentDistrict] || { green: 15, concrete: 60, traffic: 50 };
        
        const diffGreen = data.green - baseline.green;
        const diffConcrete = data.concrete - baseline.concrete;
        const diffTraffic = data.traffic - baseline.traffic;
        
        const zoneTypeNames = {
            "core": "Nội Đô Lịch Sử Nén (Phủ xanh tối đa 40%, Chi phí bê tông x2)",
            "transition": "Đô Thị Phát Triển Mới (Phủ xanh tối đa 55%, Chi phí thường)",
            "suburban": "Ngoại Thành Sinh Thái (Phủ xanh tối đa 75%, Chi phí thấp)"
        };
        
                let treeListHtml = "";
                if (data.total_trees > 0) {
                    treeListHtml = `
                    <div style="margin-top: 8px; border-top: 1px dotted rgba(255,255,255,0.1); padding-top: 6px;">
                        • Tổng số cây đề xuất trồng: <b style="color:#34d399;">${data.total_trees.toLocaleString()} cây</b> (Diện tích: ${data.zones_area_ha.toFixed(1)} ha)<br>
                        • Chi tiết phân loài cây đô thị Hà Nội (VNU):<br>
                        <div style="display:grid; grid-template-columns:1fr 1fr; gap:4px; padding-left:10px; margin-top:4px; color:#cbd5e1;">
                            <span>- Sao Đen: <b>${data.tree_count_breakdown["Sao Đen"].toLocaleString()}</b> cây</span>
                            <span>- Lim Xẹt: <b>${data.tree_count_breakdown["Lim Xẹt"].toLocaleString()}</b> cây</span>
                            <span>- Bàng Đài Loan: <b>${data.tree_count_breakdown["Bàng Đài Loan"].toLocaleString()}</b> cây</span>
                            <span>- Lộc Vừng: <b>${data.tree_count_breakdown["Lộc Vừng"].toLocaleString()}</b> cây</span>
                            <span>- Xà Cừ: <b>${data.tree_count_breakdown["Xà Cừ"].toLocaleString()}</b> cây</span>
                        </div>
                    </div>`;
                } else {
                    treeListHtml = `
                    <div style="margin-top: 8px; border-top: 1px dotted rgba(255,255,255,0.1); padding-top: 6px; color:#94a3b8; font-style:italic;">
                        • Không cần trồng thêm cây mới (mục tiêu phủ xanh đã đạt hoặc vượt kịch bản cơ sở).
                    </div>`;
                }

                optResultContent.innerHTML = `
            <div style="font-family:'Outfit', sans-serif;">
                <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.08); padding-bottom:8px; margin-bottom:12px;">
                    <span style="font-weight:700; color:#f97316; font-size:0.95rem;">📊 KẾT QUẢ TỐI ƯU HÓA TOÁN HỌC</span>
                    <span class="vnu-badge" style="background:#0284c7; color:white; font-size:0.68rem; padding:2px 8px; border-radius:4px;">${data.engine}</span>
                </div>
                
                <p style="font-size:0.75rem; color:#cbd5e1; margin-bottom:12px; line-height:1.4;">
                     📍 <b>Phân vùng địa bàn:</b> ${zoneTypeNames[data.zone_type] || data.zone_type}
                </p>
                
                <table class="parsed-table" style="width:100%; font-size:0.75rem; margin-bottom:12px; border-collapse:collapse;">
                    <thead>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.15);">
                            <th style="text-align:left; padding:4px;">Thông Số Quy Hoạch</th>
                            <th style="text-align:center; padding:4px;">Hiện Tại</th>
                            <th style="text-align:center; padding:4px;">Tối Ưu</th>
                            <th style="text-align:right; padding:4px;">Thay Đổi</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.05);">
                            <td style="padding:6px 4px;">🌳 Phủ xanh (%)</td>
                            <td style="text-align:center; color:#94a3b8;">${baseline.green.toFixed(1)}%</td>
                            <td style="text-align:center; color:#34d399; font-weight:700;">${data.green.toFixed(1)}%</td>
                            <td style="text-align:right; color:#34d399; font-weight:700;">${diffGreen >= 0 ? "+" : ""}${diffGreen.toFixed(1)}%</td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.05);">
                            <td style="padding:6px 4px;">🏢 Bê tông hóa (%)</td>
                            <td style="text-align:center; color:#94a3b8;">${baseline.concrete.toFixed(1)}%</td>
                            <td style="text-align:center; color:#60a5fa; font-weight:700;">${data.concrete.toFixed(1)}%</td>
                            <td style="text-align:right; color:#60a5fa; font-weight:700;">${diffConcrete >= 0 ? "+" : ""}${diffConcrete.toFixed(1)}%</td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.05);">
                            <td style="padding:6px 4px;">🚗 Giao thông (0-100)</td>
                            <td style="text-align:center; color:#94a3b8;">${baseline.traffic.toFixed(0)}</td>
                            <td style="text-align:center; color:#fbbf24; font-weight:700;">${data.traffic.toFixed(0)}</td>
                            <td style="text-align:right; color:#fbbf24; font-weight:700;">${diffTraffic >= 0 ? "+" : ""}${diffTraffic.toFixed(0)}</td>
                        </tr>
                    </tbody>
                </table>
                
                <div style="background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.05); padding:10px; border-radius:6px; margin-bottom:12px; font-size:0.72rem; line-height:1.45;">
                    <span style="font-weight:700; color:#f97316; display:block; margin-bottom:6px;">📈 DỰ BÁO TÁC ĐỘNG & NGÂN SÁCH</span>
                    • Bụi mịn PM2.5 dự kiến: <b style="color:#fca5a5;">${data.pm25.toFixed(1)} µg/m³</b><br>
                    • Chênh lệch đảo nhiệt UHI: <b style="color:#fca5a5;">+${data.uhi.toFixed(2)} °C</b><br>
                    • Ngân sách đầu tư ước tính: <b style="color:#a7f3d0;">${data.estimated_cost_billiard.toFixed(2)} Tỷ VNĐ</b> (phân kỳ 3 năm)<br>
                    • Ca bệnh hô hấp phòng tránh được: <b style="color:#a7f3d0;">${data.pm25_reduction.toFixed(1)} trẻ em / năm</b>
                    ${treeListHtml}
                </div>
                
                <button class="btn-primary btn-block" id="btnApplyOptimized" style="background:#10b981; border-color:#34d399; margin-top:8px;">
                    📥 ÁP DỤNG THÔNG SỐ TỐI ƯU LÊN BỘ GIẢ LẬP
                </button>
            </div>
        `;
        const btnApplyOptimized = document.getElementById("btnApplyOptimized");
        if (btnApplyOptimized) {
            btnApplyOptimized.addEventListener("click", applyOptimizedParameters);
        }
        
    } catch (err) {
        console.error("VNU optimization solver error:", err);
        optResultContent.innerHTML = "<p style='text-align: center; color:#ef4444; margin-top: 20px;'>⚠️ Lỗi tối ưu hóa. Vui lòng kiểm tra lại kết nối mạng.</p>";
    } finally {
        btnRun.disabled = false;
        btnRun.textContent = "⚙️ CHẠY TỐI ƯU HÓA TOÁN HỌC";
    }
}

async function applyOptimizedParameters() {
    if (!latestOptimizedParameters) {
        alert("Không tìm thấy thông số tối ưu!");
        return;
    }
    
    if (slideGreen) slideGreen.value = latestOptimizedParameters.green;
    if (slideConcrete) slideConcrete.value = latestOptimizedParameters.concrete;
    if (slideDensity) slideDensity.value = latestOptimizedParameters.density;
    if (slideTraffic) slideTraffic.value = latestOptimizedParameters.traffic;
    if (slideWater) slideWater.value = latestOptimizedParameters.water_dist;
    
    updateSliderLabels();
    await updateSimulation();
    
    alert("Đã áp dụng thành công kịch bản tối ưu hóa VNU! Các thanh trượt và mô hình dự báo ML đã được cập nhật.");
}

// ──────────────────────────────────────────────────────────────────────────────
// LIVE VNU AI ADVISORY FEED LOGIC
// ──────────────────────────────────────────────────────────────────────────────
function updateLiveAdvisory(m) {
    const list = document.getElementById("liveAdvisoryList");
    if (!list) return;
    list.innerHTML = "";
    
    const green = slideGreen ? parseFloat(slideGreen.value) : 15.0;
    const concrete = slideConcrete ? parseFloat(slideConcrete.value) : 60.0;
    
    const advisories = [];
    
    // PM2.5 Advisory
    if (m.pm25 !== undefined) {
        if (m.pm25 > 35.0) {
            advisories.push({
                type: "danger",
                text: `💨 Bụi mịn PM2.5 ở mức <b>${m.pm25.toFixed(1)} µg/m³</b>, vượt chuẩn WHO gấp <b>${(m.pm25/5).toFixed(1)}</b> lần. Khuyến nghị ứng dụng giếng trời lọc sinh học và màng lọc HEPA áp lực dương cho nhà ống.`
            });
        } else if (m.pm25 < 15.0) {
            advisories.push({
                type: "success",
                text: `🌱 Nồng độ PM2.5 lý tưởng đạt chuẩn xanh VNU (${m.pm25.toFixed(1)} µg/m³). Khuyến khích bảo tồn dải xanh đệm.`
            });
        } else {
            advisories.push({
                type: "info",
                text: `💨 Bụi mịn PM2.5 ổn định ở mức ${m.pm25.toFixed(1)} µg/m³. Cần duy trì kiểm soát lưu lượng xe tải đi vào nội đô.`
            });
        }
    }
    
    // UHI Advisory
    if (m.uhi !== undefined) {
        if (m.uhi > 2.5) {
            advisories.push({
                type: "warning",
                text: `🔥 Đảo nhiệt đô thị UHI ở mức cao (+${m.uhi.toFixed(2)}°C). Đề xuất phủ xanh mái nhà (eco-roofs) và dùng sơn phản quang nhiệt Albedo >= 78.`
            });
        } else if (m.uhi < 1.0) {
            advisories.push({
                type: "success",
                text: `❄️ Chênh lệch đảo nhiệt UHI ở mức an toàn (+${m.uhi.toFixed(2)}°C). Tối ưu cho sức khỏe người cao tuổi tim mạch.`
            });
        }
    }
    
    // Concrete and Sponge City Advisory
    if (concrete > 75.0) {
        advisories.push({
            type: "danger",
            text: `⚠️ Bê tông hóa bề mặt quá cao (${concrete}%). Dòng chảy tràn bề mặt tăng gấp 5 lần. Cần chuyển đổi sang vỉa hè cỏ ngập nước tự ngấm.`
        });
    } else if (concrete < 30.0) {
        advisories.push({
            type: "success",
            text: `🌧️ Hạ tầng bọt biển tối ưu: Tỷ lệ bê tông thấp (${concrete}%) giúp khôi phục 85% khả năng lưu trữ nước tự nhiên của đất.`
        });
    }
    
    // Green Coverage and UN Standards
    if (green < 20.0) {
        advisories.push({
            type: "warning",
            text: `🌳 Che phủ xanh đạt ${green}%, chưa đáp ứng tiêu chuẩn tối thiểu 30% của UN-Habitat. Khuyến nghị tạo thêm pocket parks.`
        });
    } else if (green >= 30.0) {
        advisories.push({
            type: "success",
            text: `🌳 Đạt chỉ tiêu phủ xanh bền vững của LHQ (>=30%). Phân bổ mảng xanh cân bằng tốt.`
        });
    }
    
    // Resilience Score Advisory
    if (m.resilience_score !== undefined) {
        if (m.resilience_score < 55.0) {
            advisories.push({
                type: "danger",
                text: `🚨 Chỉ số CRI thích ứng khí hậu thấp (${m.resilience_score.toFixed(1)}/100). Đề nghị chạy <b>Bộ tối ưu hóa C++</b> để cải tổ thông số.`
            });
        } else if (m.resilience_score >= 70.0) {
            advisories.push({
                type: "success",
                text: `🌟 Năng lực thích ứng khí hậu hợp nhất CRI ở mức xuất sắc (${m.resilience_score.toFixed(1)}/100). Đạt các mục tiêu UN SDGs.`
            });
        }
    }
    
    // Render
    if (advisories.length === 0) {
        list.innerHTML = `<li class="info">Hệ thống đang hoạt động trong ngưỡng an toàn.</li>`;
    } else {
        advisories.forEach(adv => {
            const li = document.createElement("li");
            li.className = adv.type;
            li.innerHTML = adv.text;
            list.appendChild(li);
        });
    }
}

// ──────────────────────────────────────────────────────────────────────────────
// ZONES DYNAMIC GREENING DISTRIBUTION LOGIC
// ──────────────────────────────────────────────────────────────────────────────
async function distributeGreeningToZones() {
    const targetGreen = slideGreen ? parseFloat(slideGreen.value) : 15.0;
    if (!confirm(`Hệ thống VNU GeoAI sẽ tự động phân bổ chỉ tiêu phủ xanh ${targetGreen}% xuống các phân vùng con thuộc quận ${currentDistrict} dựa trên chức năng sử dụng đất và mục tiêu thích ứng. Bạn có đồng ý thực hiện?`)) {
        return;
    }
    
    const btn = document.getElementById("btnDistributeGreening");
    if (btn) {
        btn.disabled = true;
        btn.textContent = "ĐANG PHÂN BỔ CHỈ TIÊU XANH...";
    }
    
    try {
        const response = await fetch(API_BASE + "/api/zones/distribute", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                district: currentDistrict,
                target_green: targetGreen
            })
        });
        
        if (response.ok) {
            const res = await response.json();
            alert(`Đã hoàn thành phân bổ chỉ tiêu phủ xanh tối ưu lên ${res.count} vùng con thuộc quận ${currentDistrict}! Dữ liệu vùng con và bản đồ GIS đã tự động đồng bộ.`);
            // Tải lại bảng vùng con và các marker bản đồ
            fetchZones(currentDistrict);
        } else {
            const err = await response.json();
            alert(`Lỗi phân bổ: ${err.detail}`);
        }
    } catch (err) {
        console.error("Distribute greening error:", err);
        alert("Lỗi kết nối khi phân bổ chỉ tiêu xanh.");
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.textContent = "⚡ Tự Động Phân Bổ Chỉ Tiêu Xanh Lên Vùng Con";
        }
    }
}

async function runMultiAgentDebate() {
    const queryInput = document.getElementById("multiAgentInput");
    const btn = document.getElementById("btnRunDebate");
    const scientistRes = document.getElementById("scientistResponse");
    const plannerRes = document.getElementById("plannerResponse");
    const advisorRes = document.getElementById("advisorResponse");
    
    if (!queryInput || !btn || !scientistRes || !plannerRes || !advisorRes) return;
    
    const queryText = queryInput.value.trim();
    if (!queryText) {
        alert("Vui lòng nhập chủ đề tranh luận hoặc câu hỏi!");
        return;
    }
    
    btn.disabled = true;
    btn.textContent = "ĐANG TRANH LUẬN...";
    
    const loadingHtml = `<p class="agent-placeholder" style="color:#f97316;">Đang nghiên cứu và lập luận...</p>`;
    scientistRes.innerHTML = loadingHtml;
    plannerRes.innerHTML = loadingHtml;
    advisorRes.innerHTML = loadingHtml;
    
    const payload = {
        message: queryText,
        district: currentDistrict,
        green: slideGreen ? parseFloat(slideGreen.value) : 15.0,
        concrete: slideConcrete ? parseFloat(slideConcrete.value) : 60.0,
        density: slideDensity ? parseFloat(slideDensity.value) : 8500.0,
        traffic: slideTraffic ? parseFloat(slideTraffic.value) : 50.0,
        water_dist: slideWater ? parseFloat(slideWater.value) : 3.0,
        api_key: apiKeyInput ? apiKeyInput.value.trim() : ""
    };
    
    try {
        const response = await fetch(API_BASE + "/api/multi-agent", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        if (!response.ok) {
            throw new Error("Lỗi kết nối máy chủ");
        }
        
        const data = await response.json();
        
        // Show structured markdown responses
        scientistRes.innerHTML = `<div style="padding:10px 0;">${parseMarkdown(data.scientist)}</div>`;
        plannerRes.innerHTML = `<div style="padding:10px 0;">${parseMarkdown(data.planner)}</div>`;
        advisorRes.innerHTML = `<div style="padding:10px 0;">${parseMarkdown(data.advisor)}</div>`;
        
    } catch (err) {
        console.error("Multi-Agent debate error:", err);
        const errorHtml = `<p class="agent-placeholder" style="color:#ef4444;">⚠️ Lỗi phản biện. Không thể kết nối với máy chủ.</p>`;
        scientistRes.innerHTML = errorHtml;
        plannerRes.innerHTML = errorHtml;
        advisorRes.innerHTML = errorHtml;
    } finally {
        btn.disabled = false;
        btn.textContent = "🚀 Khởi chạy tranh luận khí hậu";
    }
}
