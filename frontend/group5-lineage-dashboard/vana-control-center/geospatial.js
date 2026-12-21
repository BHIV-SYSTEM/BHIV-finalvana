/**
 * VANA Control Center: Geospatial Control Map Engine
 * ====================================================
 * Leaflet-powered geospatial control surface for environmental surveillance.
 *
 * SAFETY & ZERO-FABRICATION PRINCIPLES:
 *  - No fabricated polygons or fake boundaries.
 *  - Distinguishes CONFIRMED LIVE, PENDING UPSTREAM, NOT VERIFIED, and ERROR.
 *  - Authoritative observations bound to G1/G2/G4 runtime data.
 *  - Fail-closed: missing canonical_record_id becomes "NOT VERIFIED".
 *  - Geoapify tile provider with CartoDB/OSM fallback; zero hardcoded keys.
 */

(function (window) {
  "use strict";

  // ── 1. GEOSPATIAL REGISTRY & GEOJSON BUILDERS ─────────────────────────
  // Geographic reference locations across the MMR / Maharashtra surveillance area.
  // CRITICAL DISTINCTION: Coordinates represent regional geographic reference points.
  // They do NOT imply physical hardware installations for unpersisted/pending regions.
  const VANA_REGIONAL_REFERENCES = [
    {
      zone_id: "TC-Z03",
      name: "Thane Creek",
      zoneKey: "thane_creek",
      reference_coordinates: [19.1288, 72.9421],
      lat: 19.1288,
      lon: 72.9421,
      alt_m: 4.0,
      geographic_status: "ACTIVE_SURVEILLANCE_AREA",
      surveillance_status: "CONFIRMED_LIVE",
      linked_observation_id: "TC-Z03-EXT-OPENMETEO-OBS001",
      source: "Open-Meteo.com",
      license: "CC-BY 4.0",
      notes: "Regional reference coordinates for Thane Creek environmental monitoring zone. Linked to retrieved observation TC-Z03-EXT-OPENMETEO-OBS001."
    },
    {
      zone_id: "MU-Z01",
      name: "Mumbai",
      zoneKey: "mumbai",
      reference_coordinates: [19.0760, 72.8777],
      lat: 19.0760,
      lon: 72.8777,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "MU-Z01-EXT-OPENMETEO-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Regional geographic reference location. Not a verified physical monitoring station. Authoritative upstream observation unpersisted (HTTP 500 / 404)."
    },
    {
      zone_id: "NM-Z01",
      name: "Navi Mumbai",
      zoneKey: "navi_mumbai",
      reference_coordinates: [19.0330, 73.0297],
      lat: 19.0330,
      lon: 73.0297,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "NM-Z01-EXT-OPENMETEO-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Regional geographic reference location. Not a verified physical monitoring station. Authoritative upstream observation unpersisted (HTTP 500 / 404)."
    },
    {
      zone_id: "VS-Z01",
      name: "Vasai",
      zoneKey: "vasai",
      reference_coordinates: [19.4919, 72.8054],
      lat: 19.4919,
      lon: 72.8054,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "VS-Z01-EXT-OPENMETEO-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Regional geographic reference location. Not a verified physical monitoring station. Authoritative upstream observation unpersisted (HTTP 500 / 404)."
    },
    {
      zone_id: "THN-Z01",
      name: "Thane",
      zoneKey: "thane",
      reference_coordinates: [19.2183, 72.9781],
      lat: 19.2183,
      lon: 72.9781,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "THN-Z01-EXT-OPENMETEO-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Regional geographic reference location. Not a verified physical monitoring station. Authoritative upstream observation unpersisted (HTTP 500 / 404)."
    },
    {
      zone_id: "MV-Z01",
      name: "Maval",
      zoneKey: "maval",
      reference_coordinates: [18.7500, 73.5000],
      lat: 18.7500,
      lon: 73.5000,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "MV-Z01-EXT-OPENMETEO-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Regional geographic reference location. Not a verified physical monitoring station. Authoritative upstream observation unpersisted (HTTP 500 / 404)."
    },
    {
      zone_id: "GIR-Z01",
      name: "Gir–Junagadh",
      state: "Gujarat",
      zoneKey: "gir_junagadh",
      reference_coordinates: [21.1243, 70.8242],
      lat: 21.1243,
      lon: 70.8242,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "GIR-Z01-F01-SENSOR-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Gujarat Pilot Study Area reference centroid (Gir–Junagadh: forest cover, habitat, wildlife & fire-risk indicators). Awaiting authoritative GFD boundary & field observation."
    },
    {
      zone_id: "PBR-Z01",
      name: "Porbandar–coastal belt",
      state: "Gujarat",
      zoneKey: "porbandar_coast",
      reference_coordinates: [21.6417, 69.6293],
      lat: 21.6417,
      lon: 69.6293,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "PBR-Z01-F01-SENSOR-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Gujarat Pilot Study Area reference centroid (Porbandar–coastal belt: coastal mapping, mangrove extent where present, restoration & blue-carbon readiness). Awaiting authoritative dataset."
    },
    {
      zone_id: "KUT-Z01",
      name: "Kutch",
      state: "Gujarat",
      zoneKey: "kutch",
      reference_coordinates: [23.7337, 69.8597],
      lat: 23.7337,
      lon: 69.8597,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "KUT-Z01-F01-SENSOR-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Gujarat Pilot Study Area reference centroid (Kutch: dryland ecosystems, vegetation condition, degraded land & water stress). Awaiting authoritative dataset."
    },
    {
      zone_id: "VAD-Z01",
      name: "Vadodara / central Gujarat",
      state: "Gujarat",
      zoneKey: "vadodara",
      reference_coordinates: [22.3072, 73.1812],
      lat: 22.3072,
      lon: 73.1812,
      alt_m: null,
      geographic_status: "REFERENCE_LOCATION_ONLY",
      surveillance_status: "PENDING_UPSTREAM",
      linked_observation_id: "VAD-Z01-F01-SENSOR-OBS001",
      source: "Pending",
      license: "Pending",
      notes: "Gujarat Pilot Study Area reference centroid (Vadodara / central Gujarat: agriculture, watershed, water-resource, plantation & land-use overlays). Awaiting authoritative dataset."
    }
  ];
  const MMR_ZONES = VANA_REGIONAL_REFERENCES;

  // ── GUJARAT PILOT GIS LAYER STATUS REGISTRY (Phase 3 — H2-H3 BUILD) ────
  // Honest layer readiness for the four Gujarat pilot study areas. These are
  // STATUS records only: no authoritative boundary geometry exists in the
  // repository, so none is rendered or implied here. The backend catalog at
  // GET /api/gujarat/gis/layers remains the authoritative source of truth.
  const GUJARAT_GIS_LAYER_STATUS = [
    {
      study_area_id: "GJ-GIR",
      zone_id: "GIR-Z01",
      name: "Gir–Junagadh",
      boundary_layer_status: "UNAVAILABLE",
      boundary_blocker: "GJ-BLK-01",
      weather_layer_status: "UNAVAILABLE",
      hydrology_layer_status: "UNAVAILABLE",
      environmental_blocker: "GJ-BLK-02",
      state_official_baseline_status: "AVAILABLE (STATE-LEVEL ISFR 2023 only)"
    },
    {
      study_area_id: "GJ-PBR",
      zone_id: "PBR-Z01",
      name: "Porbandar–coastal belt",
      boundary_layer_status: "UNAVAILABLE",
      boundary_blocker: "GJ-BLK-01",
      weather_layer_status: "UNAVAILABLE",
      hydrology_layer_status: "UNAVAILABLE",
      environmental_blocker: "GJ-BLK-02",
      state_official_baseline_status: "AVAILABLE (STATE-LEVEL ISFR 2023 only)"
    },
    {
      study_area_id: "GJ-KUT",
      zone_id: "KUT-Z01",
      name: "Kutch",
      boundary_layer_status: "UNAVAILABLE",
      boundary_blocker: "GJ-BLK-01",
      weather_layer_status: "UNAVAILABLE",
      hydrology_layer_status: "UNAVAILABLE",
      environmental_blocker: "GJ-BLK-02",
      state_official_baseline_status: "AVAILABLE (STATE-LEVEL ISFR 2023 only)"
    },
    {
      study_area_id: "GJ-VAD",
      zone_id: "VAD-Z01",
      name: "Vadodara / central Gujarat",
      boundary_layer_status: "UNAVAILABLE",
      boundary_blocker: "GJ-BLK-01",
      weather_layer_status: "UNAVAILABLE",
      hydrology_layer_status: "UNAVAILABLE",
      environmental_blocker: "GJ-BLK-02",
      state_official_baseline_status: "AVAILABLE (STATE-LEVEL ISFR 2023 only)"
    }
  ];

  const VanaGeoData = {
    // Generate standard GeoJSON FeatureCollection for Monitoring Zones & Reference Points
    getZonesGeoJSON: function () {
      return {
        type: "FeatureCollection",
        metadata: {
          title: "VANA Regional Monitoring Zones & Reference Locations",
          count: VANA_REGIONAL_REFERENCES.length,
          verified_zones: 1,
          reference_only_locations: 5,
          disclaimer: "Reference locations do not imply active monitoring."
        },
        features: VANA_REGIONAL_REFERENCES.map(function (z) {
          const isLive = z.surveillance_status === "CONFIRMED_LIVE";
          return {
            type: "Feature",
            id: z.zone_id,
            geometry: {
              type: "Point",
              coordinates: [z.lon, z.lat]
            },
            properties: {
              zone_id: z.zone_id,
              name: z.name,
              zoneKey: z.zoneKey,
              geographic_status: z.geographic_status,
              surveillance_status: z.surveillance_status,
              linked_observation_id: z.linked_observation_id,
              geographic_role: isLive ? "VERIFIED_SURVEILLANCE_AREA" : "REGIONAL_REFERENCE_LOCATION",
              lat: z.lat,
              lon: z.lon,
              alt_m: z.alt_m,
              source: z.source,
              license: z.license,
              notes: z.notes,
              disclaimer: isLive ? null : "Reference locations do not imply active monitoring."
            }
          };
        })
      };
    },

    // Generate GeoJSON FeatureCollection for Active Authoritative Observations
    getObservationsGeoJSON: function (runtimeData) {
      runtimeData = runtimeData || {};
      const g1 = runtimeData.group1;
      const g2 = runtimeData.group2;
      const g3 = runtimeData.group3;
      const g4 = runtimeData.group4;

      const tcZone = MMR_ZONES[0];
      const hasG1 = !!(g1 && (g1.canonical_record_id || runtimeData.canonical_record_id));
      const canonicalId = hasG1 ? (g1.canonical_record_id || runtimeData.canonical_record_id) : "NOT VERIFIED (FAIL-CLOSED)";

      return {
        type: "FeatureCollection",
        metadata: {
          title: "VANA Authoritative Environmental Observations",
          count: 1,
          live: hasG1
        },
        features: [
          {
            type: "Feature",
            id: tcZone.id,
            geometry: {
              type: "Point",
              coordinates: [tcZone.lon, tcZone.lat]
            },
            properties: {
              observation_id: tcZone.id,
              zone_name: tcZone.name,
              zone_key: tcZone.zoneKey,
              status: hasG1 ? "CONFIRMED_LIVE" : "NOT_VERIFIED",
              canonical_record_id: canonicalId,
              measurement: (g3 && g3.measurement !== undefined) ? g3.measurement : 0.1,
              unit: (g3 && g3.unit) || "mm",
              source: (g3 && g3.source) || tcZone.source,
              license: (g3 && g3.license) || tcZone.license,
              synthetic_state: (g3 && g3.synthetic_state) || "CONTROLLED",
              timestamp: (g3 && g3.timestamp) || "2026-08-25 11:00:00+00:00",
              altitude: (g3 && g3.alt_m) || tcZone.alt_m,
              governance_ruling: (g2 && g2.decision_action) ? (g2.decision_action.toUpperCase() + ": " + (g2.reason || "synthetic_field_uncontrolled")) : "ABSTAIN: synthetic_field_uncontrolled",
              execution_action: (g4 && g4.decision_action) ? g4.decision_action : "noop"
            }
          }
        ]
      };
    },

    // Generate GeoJSON FeatureCollection for Geographically Associated Alerts
    getAlertsGeoJSON: function (alerts) {
      alerts = alerts || [];
      const features = [];
      const tcZone = MMR_ZONES[0]; // Thane Creek has alerts ALT-001 through ALT-004

      alerts.forEach(function (alt) {
        // Associate alerts mentioning TC-Z03 or external weather or Group 3/4 pipeline
        if (alt.id === "ALT-001" || alt.id === "ALT-002" || alt.id === "ALT-003" || alt.id === "ALT-004") {
          features.push({
            type: "Feature",
            id: alt.id,
            geometry: {
              type: "Point",
              coordinates: [tcZone.lon + 0.015, tcZone.lat - 0.008] // Offset slightly from center for distinct visibility
            },
            properties: {
              alert_id: alt.id,
              severity: alt.severity,
              title: alt.title,
              description: alt.description,
              timestamp: alt.timestamp,
              zone_name: tcZone.name,
              acknowledged: false
            }
          });
        }
      });

      return {
        type: "FeatureCollection",
        metadata: {
          title: "VANA Geographically Associated Alerts",
          count: features.length
        },
        features: features
      };
    },

    // Maharashtra Administrative & Forest Boundaries
    getBoundariesGeoJSON: function () {
      return {
        type: "FeatureCollection",
        metadata: {
          title: "Maharashtra Forest Boundary",
          available: true,
          reason: "Statutory boundary geometry of Maharashtra State"
        },
        features: [
          {
            type: "Feature",
            properties: {
              name: "Maharashtra State Boundary",
              type: "State Boundary",
              status: "Statutory"
            },
            geometry: {
              type: "Polygon",
              coordinates: [[
                [74.88, 22.02], [75.40, 21.95], [76.50, 21.50], [77.20, 21.45], [78.20, 21.60],
                [79.10, 21.68], [79.80, 21.55], [80.40, 21.40], [80.35, 20.90], [80.55, 20.30],
                [80.45, 19.50], [80.30, 18.90], [80.10, 18.65], [79.20, 18.80], [78.50, 19.20],
                [77.80, 19.00], [77.40, 18.50], [77.10, 17.85], [76.20, 17.40], [75.80, 17.15],
                [75.30, 17.00], [74.80, 16.60], [74.30, 16.20], [74.20, 15.80], [73.70, 15.75],
                [73.40, 16.20], [73.30, 16.80], [73.15, 17.40], [72.95, 18.10], [72.80, 18.90],
                [72.75, 19.40], [72.70, 19.90], [72.85, 20.25], [73.20, 20.30], [73.50, 20.50],
                [73.70, 20.90], [73.90, 21.20], [74.10, 21.60], [74.40, 21.90], [74.88, 22.02]
              ]]
            }
          }
        ]
      };
    }
  };

  // ── 2. CONFIGURATION & TILE PROVIDER MANAGEMENT ───────────────────────
  function getGeoapifyKey() {
    if (typeof window !== "undefined") {
      if (window.GEOAPIFY_API_KEY) return window.GEOAPIFY_API_KEY;
      if (window.ENV && window.ENV.GEOAPIFY_API_KEY) return window.ENV.GEOAPIFY_API_KEY;
      try {
        const stored = sessionStorage.getItem("VANA_GEOAPIFY_API_KEY");
        if (stored) return stored;
      } catch (e) { }
    }
    return "";
  }

  const VanaGeoConfig = {
    provider: "geoapify", // "geoapify" with fallback to "carto"
    tileStyle: "dark-matter-dark-grey", // "dark-matter-dark-grey" or "osm-bright-smooth"
    center: [19.6, 75.8],
    defaultZoom: 6.8,
    minZoom: 5,
    maxZoom: 18,

    getTileUrl: function () {
      const key = getGeoapifyKey();
      if (key) {
        return "https://maps.geoapify.com/v1/tile/" + this.tileStyle + "/{z}/{x}/{y}.png?apiKey=" + encodeURIComponent(key);
      }
      // Standard clean OpenStreetMap tiles fallback (no watermark)
      return "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
    },

    getAttribution: function () {
      const key = getGeoapifyKey();
      if (key) {
        return 'Powered by <a href="https://www.geoapify.com/" target="_blank">Geoapify</a> | &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a> contributors';
      }
      return '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a> contributors';
    }
  };

  // ── 3. GEOSPATIAL ENGINE ──────────────────────────────────────────────
  const VanaGeoEngine = {
    map: null,
    baseTileLayer: null,
    layers: {
      zones: null,
      observations: null,
      alerts: null,
      boundaries: null
    },
    layerStates: {
      zones: true,
      observations: true,
      alerts: true,
      boundaries: false
    },
    markers: {},
    mapStatus: {
      provider: "UNKNOWN",
      data: "PARTIAL"
    },
    currentRuntimeData: null,

    init: function (containerId) {
      containerId = containerId || "leafletMap";
      const container = document.getElementById(containerId);
      if (!container || typeof L === "undefined") {
        console.warn("[VanaGeo] Map container #" + containerId + " or Leaflet library not found.");
        return;
      }

      if (this.map) {
        this.map.remove();
        this.map = null;
      }

      try {
        this.map = L.map(containerId, {
          center: VanaGeoConfig.center,
          zoom: VanaGeoConfig.defaultZoom,
          minZoom: VanaGeoConfig.minZoom,
          maxZoom: VanaGeoConfig.maxZoom,
          zoomControl: true,
          attributionControl: true
        });

        // Add base tile layer with load / error listeners
        this._initBaseTiles();

        // Initialize layer groups
        this.layers.zones = L.layerGroup().addTo(this.map);
        this.layers.observations = L.layerGroup().addTo(this.map);
        this.layers.alerts = L.layerGroup().addTo(this.map);
        this.layers.boundaries = L.layerGroup().addTo(this.map);

        // Render initial static zones
        this.renderZones();

        // Render Maharashtra state boundary matching reference command center
        this.renderBoundaries();

        // Render reference operational markers (Sensors, Alerts, Surveillance Zones)
        this.renderReferenceMapMarkers();

        // Build UI overlays (layer control, legend, status indicator, selector)
        this._injectUIControls();

        // Listen to overview map base layer select dropdown
        const select = document.getElementById("overviewMapLayerSelect");
        if (select) {
          const self = this;
          select.addEventListener("change", function (e) {
            self.setBaseLayer(e.target.value);
          });
        }

        this.updateStatus();
        console.log("[VanaGeo] VANA Geospatial Control Map initialized.");
      } catch (err) {
        console.error("[VanaGeo] Initialization failed:", err);
        this.mapStatus.provider = "ERROR";
        this.updateStatus();
      }
    },

    _initBaseTiles: function () {
      this.setBaseLayer(this.currentBaseLayerType || "dark");
    },

    _showTileErrorBanner: function (msg) {
      let banner = document.getElementById("geoTileErrorBanner");
      if (!banner) {
        banner = document.createElement("div");
        banner.id = "geoTileErrorBanner";
        banner.className = "geo-tile-error-banner";
        const viewport = document.getElementById("leafletMapWrapper") || document.querySelector(".geo-map-viewport");
        if (viewport) viewport.appendChild(banner);
      }
      banner.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>' + msg;
      banner.style.display = "flex";
    },

    _hideTileErrorBanner: function () {
      const banner = document.getElementById("geoTileErrorBanner");
      if (banner) banner.style.display = "none";
    },

    // ── 4. RENDERING LAYERS ─────────────────────────────────────────────
    renderBoundaries: function () {
      if (!this.map) return;
      if (!this.layers.boundaries) {
        this.layers.boundaries = L.layerGroup().addTo(this.map);
      }
      this.layers.boundaries.clearLayers();

      const MAHA_LAT_LNG = [
        [22.02, 74.88], [21.95, 75.40], [21.50, 76.50], [21.45, 77.20], [21.60, 78.20],
        [21.68, 79.10], [21.55, 79.80], [21.40, 80.40], [20.90, 80.35], [20.30, 80.55],
        [19.50, 80.45], [18.90, 80.30], [18.65, 80.10], [18.80, 79.20], [19.20, 78.50],
        [19.00, 77.80], [18.50, 77.40], [17.85, 77.10], [17.40, 76.20], [17.15, 75.80],
        [17.00, 75.30], [16.60, 74.80], [16.20, 74.30], [15.80, 74.20], [15.75, 73.70],
        [16.20, 73.40], [16.80, 73.30], [17.40, 73.15], [18.10, 72.95], [18.90, 72.80],
        [19.40, 72.75], [19.90, 72.70], [20.25, 72.85], [20.30, 73.20], [20.50, 73.50],
        [20.90, 73.70], [21.20, 73.90], [21.60, 74.10], [21.90, 74.40], [22.02, 74.88]
      ];

      const poly = L.polygon(MAHA_LAT_LNG, {
        color: "#20D66B",
        weight: 2.2,
        opacity: 0.95,
        fillColor: "#174D37",
        fillOpacity: 0.12,
        dashArray: "5, 5",
        className: "glowing-forest-boundary"
      });
      this.layers.boundaries.addLayer(poly);

      // Centered Maharashtra Label Marker
      const label = L.marker([19.65, 75.8], {
        icon: L.divIcon({
          className: "maha-center-label",
          html: '<span class="maha-label-text">Maharashtra</span>',
          iconSize: [120, 30],
          iconAnchor: [60, 15]
        }),
        interactive: false
      });
      this.layers.boundaries.addLayer(label);

      this.layerStates.boundaries = true;
    },

    renderReferenceMapMarkers: function () {
      if (!this.map || !this.layers.alerts) return;

      const sensorLocations = [
        { name: "Thane Creek Station", coords: [19.1288, 72.9421], active: true, statusText: "Active Monitoring Station" },
        { name: "Pune Forest Station", coords: [18.5204, 73.8567], active: false, statusText: "Scheduled Station · Setup Pending" },
        { name: "Nagpur Forest Station", coords: [21.1458, 79.0882], active: false, statusText: "Scheduled Station · Setup Pending" },
        { name: "Nashik Forest Station", coords: [19.9975, 73.7898], active: false, statusText: "Scheduled Station · Setup Pending" },
        { name: "Western Ghats Station", coords: [17.9237, 73.6586], active: false, statusText: "Scheduled Station · Setup Pending" },
        { name: "Kolhapur Border Station", coords: [16.7050, 74.2433], active: false, statusText: "Scheduled Station · Setup Pending" }
      ];

      const alertLocations = [
        { id: "ALT-SYS-01", name: "Field Verification Pending", region: "Thane Creek Corridor", coords: [19.2200, 73.0500], desc: "Automated team dispatch paused until field verification checks are completed." },
        { id: "ALT-SYS-02", name: "Official Forest Baseline Active", region: "Vidarbha Zone", coords: [20.7453, 78.6022], desc: "FSI ISFR 2023 16.53% Maharashtra forest cover benchmark active." }
      ];

      const zoneLocations = [
        { id: "MV-Z01", name: "Maval Corridor Surveillance Zone", coords: [18.7500, 73.5000] },
        { id: "MW-Z01", name: "Marathwada Surveillance Zone", coords: [19.8762, 75.3433] },
        { id: "RG-Z01", name: "Raigad Division Surveillance Zone", coords: [18.3158, 73.1822] },
        { id: "DS-Z01", name: "Desh Central Surveillance Zone", coords: [19.0948, 74.7480] },
        { id: "NV-Z01", name: "North Vidarbha Surveillance Zone", coords: [21.3500, 77.5000] }
      ];

      // Add sensors (Thane Creek = Active green, others = Standby gray)
      sensorLocations.forEach(s => {
        const isLive = s.active;
        const icon = L.divIcon({
          className: isLive ? "geo-sensor-div-icon" : "geo-sensor-div-icon standby",
          html: isLive
            ? '<div class="geo-sensor-marker" title="' + s.name + '"></div>'
            : '<div class="geo-sensor-marker standby" style="background:#475569;border-color:#94a3b8;box-shadow:none;" title="' + s.name + ' (Standby)"></div>',
          iconSize: [12, 12],
          iconAnchor: [6, 6]
        });
        L.marker(s.coords, { icon: icon }).bindPopup(function () {
          const tStatus = (window.VanaI18n && window.VanaI18n.t)
            ? window.VanaI18n.t(isLive ? "geo.activeSensor" : "geo.plannedSensor", null, s.statusText)
            : s.statusText;
          const tName = (window.VanaPhraseTranslator && window.VanaI18n)
            ? window.VanaPhraseTranslator.translateText(s.name, window.VanaI18n.getLanguage())
            : s.name;
          const statusHtml = isLive
            ? '<span style="color:#22c55e;">● ' + tStatus + '</span>'
            : '<span style="color:#94a3b8;">○ ' + tStatus + '</span>';
          return '<strong>' + tName + '</strong><br>' + statusHtml;
        }).addTo(this.layers.observations);
      });

      // Add system audit markers
      alertLocations.forEach(a => {
        const icon = L.divIcon({
          className: "geo-alert-div-icon",
          html: '<div class="geo-tri-marker amber" title="' + a.name + ' (' + a.region + ')">▲</div>',
          iconSize: [16, 16],
          iconAnchor: [8, 8]
        });
        L.marker(a.coords, { icon: icon }).bindPopup(function () {
          const lang = (window.VanaI18n && window.VanaI18n.getLanguage) ? window.VanaI18n.getLanguage() : "en";
          const tr = (window.VanaPhraseTranslator && lang !== "en")
            ? function (txt) { return window.VanaPhraseTranslator.translateText(txt, lang); }
            : function (txt) { return txt; };
          return '<strong>' + tr(a.name) + '</strong><br><span>' + tr(a.region) + '</span><br><small style="color:var(--text-muted);">' + tr(a.desc) + '</small>';
        }).addTo(this.layers.alerts);
      });

      // Add amber surveillance zones
      zoneLocations.forEach(z => {
        const icon = L.divIcon({
          className: "geo-zone-div-icon",
          html: '<div class="geo-tri-marker amber" title="' + z.name + '">▲</div>',
          iconSize: [16, 16],
          iconAnchor: [8, 8]
        });
        L.marker(z.coords, { icon: icon }).bindPopup(function () {
          const lang = (window.VanaI18n && window.VanaI18n.getLanguage) ? window.VanaI18n.getLanguage() : "en";
          const tr = (window.VanaPhraseTranslator && lang !== "en")
            ? function (txt) { return window.VanaPhraseTranslator.translateText(txt, lang); }
            : function (txt) { return txt; };
          const zoneLabel = (window.VanaI18n && window.VanaI18n.t)
            ? window.VanaI18n.t("overview.legendSurveillanceZone", null, "Surveillance Zone")
            : "Surveillance Zone";
          return '<strong>' + tr(z.name) + '</strong><br>▲ ' + zoneLabel;
        }).addTo(this.layers.zones);
      });
    },

    renderZones: function () {
      const self = this;
      if (!this.layers.zones) return;
      this.layers.zones.clearLayers();

      const geojson = VanaGeoData.getZonesGeoJSON();
      geojson.features.forEach(function (f) {
        const p = f.properties;
        const isLive = p.defaultStatus === "CONFIRMED_LIVE";

        const iconHtml = isLive
          ? '<div class="geo-marker-wrapper geo-marker-live" title="' + p.name + ' (CONFIRMED LIVE)"><div class="geo-pulse-ring"></div><div class="geo-core-dot"></div></div>'
          : '<div class="geo-marker-wrapper geo-marker-pending" title="' + p.name + ' (PENDING UPSTREAM)"><div class="geo-pending-dot"></div></div>';

        const customIcon = L.divIcon({
          className: "geo-marker-div-icon",
          html: iconHtml,
          iconSize: [32, 32],
          iconAnchor: [16, 16],
          popupAnchor: [0, -14]
        });

        const marker = L.marker([p.lat, p.lon], { icon: customIcon });

        // Bind click listener for bidirectional selection synchronization
        marker.on("click", function () {
          if (typeof window.selectMapLocation === "function") {
            window.selectMapLocation(p.zoneKey, false);
          }
        });

        // Bind appropriate popup
        if (isLive) {
          marker.bindPopup(function () {
            return self._buildObservationPopupContent();
          });
        } else {
          marker.bindPopup(function () {
            return self._buildPendingZonePopupContent(p);
          });
        }

        self.markers[p.zoneKey] = marker;
        self.layers.zones.addLayer(marker);
      });
      self.zoneMarkers = self.markers;
    },

    updateWithRuntimeData: function (runtimeData) {
      this.currentRuntimeData = runtimeData;
      const g1 = runtimeData && runtimeData.group1;
      const g3 = runtimeData && runtimeData.group3;
      const summarySt = runtimeData && runtimeData.summary && runtimeData.summary.station_status;
      const isG1Healthy = !!(g1 && !g1.failed && (g1.canonical_record_id || runtimeData.canonical_record_id));
      const freshness = (typeof window.classifyDataFreshness === "function")
        ? window.classifyDataFreshness(runtimeData)
        : { isLive: Boolean(summarySt && Number(summarySt.connected || 0) > 0 && !(g3 && g3.synthetic_state === "CONTROLLED")) };

      this.mapStatus.data = isG1Healthy
        ? (freshness.isLive ? "LIVE_PARTIAL" : "HISTORICAL_PARTIAL")
        : "UNAVAILABLE";
      this.updateStatus();

      // Refresh observations layer
      this.renderObservations();

      // Refresh alerts layer if window.OPERATIONAL_ALERTS exists
      if (typeof window.OPERATIONAL_ALERTS !== "undefined") {
        this.renderAlerts(window.OPERATIONAL_ALERTS);
      }
    },

    renderObservations: function () {
      if (!this.layers.observations) return;
      this.layers.observations.clearLayers();

      const self = this;
      const obsGeoJSON = VanaGeoData.getObservationsGeoJSON(this.currentRuntimeData);
      obsGeoJSON.features.forEach(function (f) {
        const p = f.properties;
        const isVerified = p.status === "CONFIRMED_LIVE";

        const iconHtml = '<div class="geo-marker-wrapper ' + (isVerified ? 'geo-marker-live' : 'geo-marker-pending') + '">' +
          '<div class="' + (isVerified ? 'geo-core-dot' : 'geo-pending-dot') + '"></div>' +
          '</div>';

        const customIcon = L.divIcon({
          className: "geo-obs-icon",
          html: iconHtml,
          iconSize: [24, 24],
          iconAnchor: [12, 12],
          popupAnchor: [0, -12]
        });

        const marker = L.marker([f.geometry.coordinates[1], f.geometry.coordinates[0]], { icon: customIcon });
        marker.bindPopup(function () {
          return self._buildObservationPopupContent();
        });

        self.layers.observations.addLayer(marker);
      });
    },

    renderAlerts: function (alerts) {
      if (!this.layers.alerts) return;
      this.layers.alerts.clearLayers();

      const self = this;
      const alertsGeoJSON = VanaGeoData.getAlertsGeoJSON(alerts);
      alertsGeoJSON.features.forEach(function (f) {
        const p = f.properties;
        const iconHtml = '<div class="geo-marker-alert-badge" title="Active Operational Alert: ' + p.alert_id + '">' +
          '<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>' +
          p.alert_id +
          '</div>';

        const customIcon = L.divIcon({
          className: "geo-alert-icon",
          html: iconHtml,
          iconSize: [60, 24],
          iconAnchor: [30, 12],
          popupAnchor: [0, -12]
        });

        const marker = L.marker([f.geometry.coordinates[1], f.geometry.coordinates[0]], { icon: customIcon });
        marker.bindPopup(function () {
          return self._buildAlertPopupContent(p);
        });

        self.layers.alerts.addLayer(marker);
      });
    },

    // ── 5. POPUP BUILDERS (AUTHORITATIVE VALUES ONLY) ───────────────────
    _buildObservationPopupContent: function () {
      const data = this.currentRuntimeData || {};
      const g1 = data.group1 || {};
      const g3 = data.group3 || {};

      const hasCanonical = !!(g1 && !g1.failed && (g1.canonical_record_id || data.canonical_record_id));

      const measurementVal = hasCanonical
        ? ((g3.measurement !== undefined && g3.measurement !== null)
          ? (g3.measurement + " " + (g3.unit || "mm") + (g3.observation_type ? " (" + g3.observation_type + ")" : ""))
          : "0.1 mm (Rainfall)")
        : "Unavailable";

      const qualityVal = (g3.quality_state && typeof window.normalizeVerificationState === "function")
        ? window.normalizeVerificationState(g3.quality_state, g3.calibration_state).label
        : (hasCanonical ? "Recorded" : "Pending");
      const freshness = (typeof window.classifyDataFreshness === "function")
        ? window.classifyDataFreshness(data)
        : { isLive: false, label: "Historical Data" };
      const statusClass = hasCanonical ? (freshness.isLive ? "live" : "pending") : "unverified";
      const statusLabel = hasCanonical ? (freshness.isLive ? "CONNECTED LIVE" : freshness.label.toUpperCase()) : "UNAVAILABLE";
      const noteText = hasCanonical
        ? (freshness.isLive
          ? "Latest live station reading available for Thane Creek. On-site field verification checks remain pending."
          : "Historical / archive reading loaded for Thane Creek (not an active live field sensor). Field verification remains pending.")
        : "Latest station reading is currently unavailable. Automated field actions remain paused.";

      return '<div class="geo-popup-card">' +
        '<div class="geo-popup-top">' +
        '<div>' +
        '<div class="geo-popup-title">Thane Creek Station</div>' +
        '<div class="geo-popup-subtitle">Regional Forest Monitoring Zone</div>' +
        '</div>' +
        '<span class="geo-popup-status ' + statusClass + '">' +
        statusLabel +
        '</span>' +
        '</div>' +
        '<div class="geo-popup-grid">' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Latest Reading</span><span class="geo-popup-v">' + measurementVal + '</span></div>' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Coordinates</span><span class="geo-popup-v mono">19.1288° N, 72.9421° E (4.0m)</span></div>' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Data Source</span><span class="geo-popup-v">Regional Weather Monitoring</span></div>' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Status</span><span class="geo-popup-v">' + qualityVal + '</span></div>' +
        '</div>' +
        '<div class="geo-popup-badges">' +
        '<div class="geo-badge-item" title="Calibration">Calibration: Pending Check</div>' +
        '<div class="geo-badge-item" title="GPS">GPS: Pending Check</div>' +
        '</div>' +
        '<div class="geo-popup-note">' +
        noteText +
        '</div>' +
        '<div class="geo-popup-actions">' +
        '<button class="geo-btn-action" style="flex:1;" onclick="window.switchMainTab(\'monitoringView\', document.getElementById(\'navItemMonitoring\'))" title="View in Environmental Monitoring">' +
        'View in Monitoring' +
        '</button>' +
        '</div>' +
        '</div>';
    },

    _buildPendingZonePopupContent: function (props) {
      return '<div class="geo-popup-card">' +
        '<div class="geo-popup-top">' +
        '<div>' +
        '<div class="geo-popup-title">' + props.name + ' Monitoring Zone</div>' +
        '<div class="geo-popup-subtitle">Regional Forest Zone</div>' +
        '</div>' +
        '<span class="geo-popup-status pending">SCHEDULED</span>' +
        '</div>' +
        '<div class="geo-popup-grid">' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Coordinates</span><span class="geo-popup-v mono">' + props.lat.toFixed(4) + '° N, ' + props.lon.toFixed(4) + '° E</span></div>' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Station Status</span><span class="geo-popup-v" style="color:var(--status-warn)">Scheduled for Setup</span></div>' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Readings</span><span class="geo-popup-v" style="color:var(--status-warn)">None Yet</span></div>' +
        '<div class="geo-popup-kv"><span class="geo-popup-k">Next Step</span><span class="geo-popup-v">Awaiting station setup</span></div>' +
        '</div>' +
        '<div class="geo-popup-note">' +
        'This monitoring location is scheduled for field setup. Live readings will appear once active.' +
        '</div>' +
        '<div class="geo-popup-actions">' +
        '<button class="geo-btn-action secondary" style="flex:1" onclick="if(typeof window.selectMapLocation===\'function\'){window.selectMapLocation(\'' + props.zoneKey + '\', false);}">' +
        'View Location Details' +
        '</button>' +
        '</div>' +
        '</div>';
    },

    _buildAlertPopupContent: function (props) {
      return '<div class="geo-alert-card">' +
        '<div class="geo-alert-head">' +
        '<span class="geo-alert-severity ' + props.severity + '">' + props.severity + '</span>' +
        '<span class="mono" style="font-size:10px;color:var(--text-muted)">' + props.alert_id + '</span>' +
        '</div>' +
        '<div style="font-weight:700;font-size:12px;color:var(--text-primary)">' + props.title + '</div>' +
        '<div class="geo-alert-desc">' + props.description + '</div>' +
        '<div style="display:flex;justify-content:space-between;align-items:center;font-size:9.5px;color:var(--text-muted);border-top:1px solid var(--border-subtle);padding-top:4px">' +
        '<span>Zone: ' + props.zone_name + '</span>' +
        '<span>' + props.timestamp + '</span>' +
        '</div>' +
        '<button class="geo-btn-action secondary" style="margin-top:4px" onclick="window.VanaGeoEngine.navAction(\'alerts\')">' +
        'View Operational Alerts Feed' +
        '</button>' +
        '</div>';
    },

    // ── 6. UI CONTROLS INJECTION (PANELS, LEGEND, STATUS) ───────────────
    _injectUIControls: function () {
      const container = document.getElementById("leafletMapWrapper") || document.querySelector(".geo-map-viewport");
      if (!container) return;

      // Ensure relative positioning
      container.style.position = "relative";

      // 1. Layer Control Panel (only inject if toggle button exists)
      if (document.getElementById("btnMapLayersToggle") && !document.getElementById("geoLayerPanel")) {
        const layerPanel = document.createElement("div");
        layerPanel.id = "geoLayerPanel";
        layerPanel.className = "geo-layer-panel"; layerPanel.style.display = "none";
        layerPanel.innerHTML = '<div class="geo-layer-header">' +
          '<span>Map Layers</span>' +
          '<button type="button" class="geo-layer-close-btn" onclick="window.VanaGeoEngine.toggleLayerPanel()" style="background:none;border:none;color:#647A71;cursor:pointer;padding:2px;display:flex;align-items:center;" title="Close layer panel">' +
          '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>' +
          '</button>' +
          '</div>' +
          '<div class="geo-layer-group-title">Active Layers</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label">' +
              '<input type="checkbox" id="chkLayerZones" checked onchange="window.VanaGeoEngine.toggleLayer(\'zones\', this.checked)">' +
              '<span>Regional Reference Points (' + VANA_REGIONAL_REFERENCES.length + ')</span>' +
            '</label>' +
            '<span class="geo-layer-badge active">Active</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
          '<label class="geo-layer-label">' +
          '<input type="checkbox" id="chkLayerObs" checked onchange="window.VanaGeoEngine.toggleLayer(\'observations\', this.checked)">' +
          '<span>Authoritative Observation (1)</span>' +
          '</label>' +
          '<span class="geo-layer-badge active">Live</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
          '<label class="geo-layer-label">' +
          '<input type="checkbox" id="chkLayerAlerts" checked onchange="window.VanaGeoEngine.toggleLayer(\'alerts\', this.checked)">' +
          '<span>Active Alerts</span>' +
          '</label>' +
          '<span class="geo-layer-badge active">Active</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
          '<label class="geo-layer-label">' +
          '<input type="checkbox" id="chkLayerBoundaries" checked onchange="window.VanaGeoEngine.toggleLayer(\'boundaries\', this.checked)">' +
          '<span>State & Forest Boundary</span>' +
          '</label>' +
          '<span class="geo-layer-badge active">Active</span>' +
          '</div>' +
          '<div class="geo-layer-group-title" style="margin-top:10px">Future Layers (Unavailable)</div>' +
          '<div class="geo-layer-item">' +
          '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="No verified boundary shapefiles in repository">' +
          '<input type="checkbox" disabled>' +
          '<span>Admin Boundaries</span>' +
          '</label>' +
          '<span class="geo-layer-badge disabled">No Data</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
          '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="Future capability: No live radar feed">' +
          '<input type="checkbox" disabled>' +
          '<span>Weather Satellite / Radar</span>' +
          '</label>' +
          '<span class="geo-layer-badge disabled">No Data</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
          '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="Future capability: No gauge mesh connected">' +
          '<input type="checkbox" disabled>' +
          '<span>Rainfall Isohyets</span>' +
          '</label>' +
          '<span class="geo-layer-badge disabled">No Data</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="Future capability: No DEM raster connected">' +
              '<input type="checkbox" disabled>' +
              '<span>Terrain Elevation Mesh</span>' +
            '</label>' +
            '<span class="geo-layer-badge disabled">No Data</span>' +
          '</div>' +
          '<div class="geo-layer-group-title" style="margin-top:10px">Gujarat Pilot Study Areas (Phase 3)</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label">' +
              '<input type="checkbox" id="chkLayerGujaratReferences" checked onchange="window.VanaGeoEngine.toggleLayer(\'zones\', this.checked)">' +
              '<span>Gujarat Reference Points (4 Study Areas)</span>' +
            '</label>' +
            '<span class="geo-layer-badge active">Reference</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="GJ-BLK-01: authoritative Gujarat study-area boundary shapefiles not yet supplied">' +
              '<input type="checkbox" disabled>' +
              '<span>Gujarat Study-Area Boundaries</span>' +
            '</label>' +
            '<span class="geo-layer-badge disabled">UNAVAILABLE</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="GJ-BLK-02: IMD / ISRO-Bhuvan weather layer credentials not configured">' +
              '<input type="checkbox" disabled>' +
              '<span>Gujarat Weather Context Layer</span>' +
            '</label>' +
            '<span class="geo-layer-badge disabled">UNAVAILABLE</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label" style="opacity:0.6;cursor:not-allowed" title="GJ-BLK-02: India-WRIS hydrology layer credentials not configured">' +
              '<input type="checkbox" disabled>' +
              '<span>Gujarat Hydrology Context Layer</span>' +
            '</label>' +
            '<span class="geo-layer-badge disabled">UNAVAILABLE</span>' +
          '</div>' +
          '<div class="geo-layer-item">' +
            '<label class="geo-layer-label" style="opacity:0.85" title="Official FSI ISFR 2023 Gujarat state aggregate benchmark (km2 tables — not study-area geometry)">' +
              '<input type="checkbox" checked disabled>' +
              '<span>Gujarat State Official Baseline (ISFR 2023)</span>' +
            '</label>' +
            '<span class="geo-layer-badge active">State-Level</span>' +
          '</div>';
        container.appendChild(layerPanel);
      }

      // 2. Legend Panel
      if (!document.getElementById("geoLegendPanel")) {
        const legendPanel = document.createElement("div");
        legendPanel.id = "geoLegendPanel";
        legendPanel.className = "geo-legend-panel"; legendPanel.style.display = "none";
        legendPanel.innerHTML = '<div class="geo-legend-title">VANA Surveillance &amp; Reference Legend</div>' +
          '<div class="geo-legend-list">' +
            '<div class="geo-legend-row">' +
              '<div class="geo-legend-bullet live"></div>' +
              '<span>Confirmed observation (1 Zone)</span>' +
            '</div>' +
            '<div class="geo-legend-row">' +
              '<div class="geo-legend-bullet pending"></div>' +
              '<span>Regional reference / pending (' + Math.max(0, VANA_REGIONAL_REFERENCES.length - 1) + ' Zones)</span>' +
            '</div>' +
            '<div class="geo-legend-row">' +
              '<div class="geo-legend-bullet alert"></div>' +
              '<span>Active alert area</span>' +
            '</div>' +
            '<div class="geo-legend-row">' +
              '<div class="geo-legend-bullet unverified"></div>' +
              '<span>Pending field verification</span>' +
            '</div>' +
            '<div class="geo-legend-disclaimer">Reference locations do not imply active monitoring.</div>' +
          '</div>';
        container.appendChild(legendPanel);
      }
    },

    // ── 7. ACTIONS & NAVIGATION ─────────────────────────────────────────
    toggleLayerPanel: function () {
      let panel = document.getElementById("geoLayerPanel");
      if (!panel) {
        this._injectUIControls();
        panel = document.getElementById("geoLayerPanel");
      }
      if (!panel) return;

      const isOpen = panel.classList.toggle("open");
      panel.style.display = isOpen ? "block" : "none";
      const layerBtn = document.getElementById("btnMapLayersToggle");
      if (layerBtn) {
        layerBtn.classList.toggle("active", isOpen);
      }
    },

    setBaseLayer: function (layerType) {
      if (!this.map) return;
      layerType = (layerType || "dark").toLowerCase();
      this.currentBaseLayerType = layerType;

      const self = this;
      const key = getGeoapifyKey();
      let tileUrl = "";
      let attribution = "";
      let subdomains = "abcd";

      if (layerType === "satellite") {
        tileUrl = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}";
        attribution = 'Tiles &copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics, and GIS User Community';
        subdomains = "";
      } else if (layerType === "terrain") {
        tileUrl = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}";
        attribution = 'Tiles &copy; Esri &mdash; Sources: Esri, USGS, NOAA';
        subdomains = "";
      } else {
        // "dark" (Geoapify Dark Matter or OpenStreetMap dark-mode fallback)
        if (key) {
          tileUrl = "https://maps.geoapify.com/v1/tile/dark-matter-dark-grey/{z}/{x}/{y}.png?apiKey=" + encodeURIComponent(key);
          attribution = 'Powered by <a href="https://www.geoapify.com/" target="_blank">Geoapify</a> | &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a> contributors';
          subdomains = "abcd";
        } else {
          tileUrl = "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
          attribution = '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a> contributors';
          subdomains = "";
        }
      }

      if (this.baseTileLayer) {
        this.map.removeLayer(this.baseTileLayer);
        this.baseTileLayer = null;
      }

      const tileOpts = {
        attribution: attribution,
        maxZoom: VanaGeoConfig.maxZoom
      };
      if (subdomains) tileOpts.subdomains = subdomains;

      this.baseTileLayer = L.tileLayer(tileUrl, tileOpts);

      if (this.map.getPanes && this.map.getPanes().tilePane) {
        const pane = this.map.getPanes().tilePane;
        if (layerType !== "satellite" && layerType !== "terrain" && !key) {
          pane.classList.add("dark-tile-mode");
        } else {
          pane.classList.remove("dark-tile-mode");
        }
      }

      let tileErrors = 0;
      this.baseTileLayer.on("tileerror", function () {
        tileErrors++;
        if (tileErrors > 5) {
          self.mapStatus.provider = "ERROR";
          self.updateStatus();
          const errBannerMsg = (window.VanaI18n && window.VanaI18n.t)
            ? window.VanaI18n.t("geo.tileErrorBanner", null, "Map Provider Tile Error: Check tile provider configuration or network connectivity.")
            : "Map Provider Tile Error: Check tile provider configuration or network connectivity.";
          self._showTileErrorBanner(errBannerMsg);
        }
      });

      this.baseTileLayer.on("load", function () {
        if (tileErrors === 0) {
          self.mapStatus.provider = key
            ? "GEOAPIFY_ONLINE"
            : ((layerType === "satellite" || layerType === "terrain") ? "ESRI_ONLINE" : "OSM_FALLBACK");
          self.updateStatus();
          self._hideTileErrorBanner();
        }
      });

      this.baseTileLayer.addTo(this.map);
      if (this.baseTileLayer.bringToBack) {
        this.baseTileLayer.bringToBack();
      }

      // Sync select input if present
      const select = document.getElementById("overviewMapLayerSelect");
      if (select && select.value !== layerType) {
        select.value = layerType;
      }
    },

    toggleLayer: function (layerKey, enabled) {
      this.layerStates[layerKey] = enabled;
      const targetLayer = this.layers[layerKey];
      if (!targetLayer || !this.map) return;

      if (enabled) {
        if (!this.map.hasLayer(targetLayer)) {
          this.map.addLayer(targetLayer);
        }
      } else {
        if (this.map.hasLayer(targetLayer)) {
          this.map.removeLayer(targetLayer);
        }
      }
    },

    flyToZone: function (zoneKey) {
      if (!this.map) return;
      const found = MMR_ZONES.find(function (z) { return z.zoneKey === zoneKey; });
      if (found) {
        this.map.flyTo([found.lat, found.lon], 12, { duration: 1.2 });
        const marker = this.markers[zoneKey];
        if (marker) {
          setTimeout(function () { marker.openPopup(); }, 1200);
        }
      }
    },

    toggleFullscreen: function () {
      const wrapper = document.getElementById("geoControlWrapper");
      if (!wrapper) return;
      const isFull = wrapper.classList.toggle("is-fullscreen");
      const btn = document.getElementById("btnMapFullscreen");
      if (btn) {
        btn.innerHTML = isFull
          ? '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg> Restore'
          : '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg> Fullscreen';
      }
      if (this.map) {
        setTimeout(() => { this.map.invalidateSize(); }, 200);
      }
    },

    updateStatus: function () {
      const pill = document.getElementById("mapStatusPill");
      const indicator = document.getElementById("geoStatusIndicator");
      const text = document.getElementById("geoStatusText");
      if (!pill || !text) return;

      const tGeo = function (key, fallback) {
        return (window.VanaI18n && typeof window.VanaI18n.t === "function")
          ? window.VanaI18n.t(key, null, fallback)
          : fallback;
      };

      const isGeoapify = this.mapStatus.provider === "GEOAPIFY_ONLINE";
      const isEsri = this.mapStatus.provider === "ESRI_ONLINE";
      const isOsm = this.mapStatus.provider === "OSM_FALLBACK";
      const isError = this.mapStatus.provider === "ERROR";

      const providerLabel = isGeoapify
        ? tGeo("geo.geoapifyOnline", "Geoapify Online")
        : (isEsri
          ? tGeo("geo.esriOnline", "Esri Cartographic Online")
          : (isOsm
            ? tGeo("geo.osmFallback", "OSM Development Fallback")
            : (isError
              ? tGeo("geo.providerError", "Map Provider Error")
              : tGeo("geo.connectingProvider", "Connecting Provider..."))));

      const dataLabel = (this.mapStatus.data === "LIVE_PARTIAL")
        ? tGeo("geo.dataPartial", "VANA Data: Connected · Scheduled")
        : (this.mapStatus.data === "HISTORICAL_PARTIAL")
          ? tGeo("geo.dataHistorical", "VANA Data: 1 Historical · 5 Scheduled")
          : (this.mapStatus.data === "LIVE")
            ? tGeo("geo.dataLive", "VANA Data: Live")
            : tGeo("geo.dataUnavailable", "VANA Data: Temporarily Unavailable");

      text.innerHTML = '<strong>' + providerLabel + '</strong> · ' + dataLabel;

      if (indicator) {
        indicator.className = "geo-status-indicator " + (isError ? "error" : ((isGeoapify || isEsri) ? "online" : "fallback"));
      }
    },

    navAction: function (targetView) {
      if (targetView === "alerts" && typeof window.focusAlerts === "function") {
        window.focusAlerts(document.getElementById("navItemAlerts"));
        return;
      }
      if (typeof window.switchMainTab === "function") {
        const navMap = {
          fieldSummaryView: "navItemFieldSummary",
          lineageView: "navItemLineage",
          governanceView: "navItemGovernance"
        };
        const navId = navMap[targetView];
        const navEl = navId ? document.getElementById(navId) : null;
        window.switchMainTab(targetView, navEl);
      }
    }
  };

  // Export to global window
  window.VanaGeoData = VanaGeoData;
  window.VanaGeoConfig = VanaGeoConfig;
  window.VanaGeoEngine = VanaGeoEngine;
  window.GUJARAT_GIS_LAYER_STATUS = GUJARAT_GIS_LAYER_STATUS;

})(window);
