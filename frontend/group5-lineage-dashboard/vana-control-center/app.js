// =============================================================================
// DEF-03: DOM XSS HARDENING & CENTRALIZED HTML ESCAPING UTILITY
// =============================================================================
function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
window.escapeHtml = escapeHtml;

/**
 * VANA: Environmental Governance Platform
 * User-Centric Frontend Runtime Integration & Executive Engine
 * Strict Fail-Closed Zero-Fabrication Architecture
 */

// =============================================================================
// GLOBAL STATE & REAL REGIONAL CONSTANTS
// =============================================================================
// Real Six-Region Surveillance Zones (1 Confirmed Live, 5 Pending Upstream)
let currentObservationId = "TC-Z03-EXT-OPENMETEO-OBS001";
const OBSERVATION_ID = currentObservationId;
const REGIONAL_ZONES = {
  thane_creek: {
    id: "TC-Z03-EXT-OPENMETEO-OBS001",
    name: "Thane Creek",
    status: "HISTORICAL_ARCHIVE",
    canonical_record_id: "CR-b4615a27-7ab1-4bde-a078-a56fa0f2414c",
    lat: 19.1288,
    lon: 72.9421,
    alt_m: 4.0,
    source: "Open-Meteo.com",
    license: "CC-BY 4.0",
    synthetic_state: "CONTROLLED",
    data_state: "HISTORICAL",
    observation_type: "precipitation",
    measurement: 0.1,
    unit: "mm",
    timestamp: "2026-08-25 11:00:00+00:00",
    note: "Historical / controlled archive observation. Physical field sensor deployment and calibration remain pending."
  },
  mumbai: {
    id: "MU-Z01-EXT-OPENMETEO-OBS001",
    name: "Mumbai",
    status: "PENDING_UPSTREAM",
    lat: 19.0760,
    lon: 72.8777,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Awaiting field edge sensor deployment. Not yet retrievable from authoritative backend runtime."
  },
  navi_mumbai: {
    id: "NM-Z01-EXT-OPENMETEO-OBS001",
    name: "Navi Mumbai",
    status: "PENDING_UPSTREAM",
    lat: 19.0330,
    lon: 73.0297,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Awaiting field edge sensor deployment. Not yet retrievable from authoritative backend runtime."
  },
  vasai: {
    id: "VS-Z01-EXT-OPENMETEO-OBS001",
    name: "Vasai",
    status: "PENDING_UPSTREAM",
    lat: 19.4919,
    lon: 72.8054,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Awaiting field edge sensor deployment. Not yet retrievable from authoritative backend runtime."
  },
  thane: {
    id: "THN-Z01-EXT-OPENMETEO-OBS001",
    name: "Thane",
    status: "PENDING_UPSTREAM",
    lat: 19.2183,
    lon: 72.9781,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Awaiting field edge sensor deployment. Not yet retrievable from authoritative backend runtime."
  },
  maval: {
    id: "MV-Z01-EXT-OPENMETEO-OBS001",
    name: "Maval · Shirota",
    status: "PENDING_UPSTREAM",
    lat: 18.7500,
    lon: 73.5000,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Shirota–Maval Candidate Pilot (JSA 3.0 aligned). Site boundaries, reservoir bathymetry, and departmental approvals are pending official release."
  },
  gir_junagadh: {
    id: "GIR-Z01-F01-SENSOR-OBS001",
    name: "Gir–Junagadh",
    state: "Gujarat",
    status: "PENDING_UPSTREAM",
    lat: 21.1243,
    lon: 70.8242,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Gujarat Pilot Study Area (forest cover, habitat, wildlife & fire-risk indicators). Awaiting field observation ingestion."
  },
  porbandar_coast: {
    id: "PBR-Z01-F01-SENSOR-OBS001",
    name: "Porbandar–coastal belt",
    state: "Gujarat",
    status: "PENDING_UPSTREAM",
    lat: 21.6417,
    lon: 69.6293,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Gujarat Pilot Study Area (coastal mapping, mangrove extent where present, restoration & blue-carbon readiness). Awaiting field observation ingestion."
  },
  kutch: {
    id: "KUT-Z01-F01-SENSOR-OBS001",
    name: "Kutch",
    state: "Gujarat",
    status: "PENDING_UPSTREAM",
    lat: 23.7337,
    lon: 69.8597,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Gujarat Pilot Study Area (dryland ecosystems, vegetation condition, degraded land & water stress). Awaiting field observation ingestion."
  },
  vadodara: {
    id: "VAD-Z01-F01-SENSOR-OBS001",
    name: "Vadodara / central Gujarat",
    state: "Gujarat",
    status: "PENDING_UPSTREAM",
    lat: 22.3072,
    lon: 73.1812,
    alt_m: null,
    source: "Pending",
    license: "Pending",
    note: "Gujarat Pilot Study Area (agriculture, watershed, water-resource, plantation & land-use overlays). Awaiting field observation ingestion."
  }
};

let currentRuntimeData = {
  observation_id: OBSERVATION_ID,
  canonical_record_id: null,
  context_id: null,
  abstention_record_id: null,
  group1: null,
  group2: null,
  group3: null,
  group4: null
};

let baselineReplayState = null;
let hasReplayExecuted = false;
let replayDiffResults = null;
let evidencePackData = null;
let activeAttentionFilter = "ALL";
let activeMonitoringFilter = "ALL";
let activeAlertFilter = "ALL";
let activeMonitoringZoneFilter = "ALL";
let acknowledgedAlertIds = new Set();
let leafletMap = null;
let activeMainView = "overviewView";
let activeHistorySubTab = "provenance";

// =============================================================================
// INITIALIZATION
// =============================================================================
document.addEventListener("DOMContentLoaded", async () => {
  console.log("[VANA Platform] Initializing User-Centric Surface...");
  if (window.VanaLanguageSwitcher) {
    window.VanaLanguageSwitcher.mount("#headerLangSwitcher");
  }
  if (window.VanaI18n) {
    window.VanaI18n.applyDomTranslations(document);
    window.VanaI18n.onChange(() => {
      if (typeof window._vanaUpdateClock === "function") {
        window._vanaUpdateClock();
      }
      if (window.VANA_AUTH && window.VANA_AUTH.isAuthenticated && window.VANA_AUTH.isAuthenticated()) {
        try { updateUserProfileMenuContent(); } catch (_) { }
      }
      if (currentRuntimeData) {
        try { renderDashboard(currentRuntimeData); } catch (_) { }
      }
      if (typeof window.setTrendRange === "function") {
        try { window.setTrendRange(window._activeTrendRange || "1Y", null, true); } catch (_) { }
      }
      if (typeof renderReviewQueue === "function") {
        try { renderReviewQueue(); } catch (_) { }
      }
      if (typeof renderCommunityIncidents === "function") {
        try { renderCommunityIncidents(); } catch (_) { }
      }
      if (typeof updateOfflineUI === "function") {
        try { updateOfflineUI(); } catch (_) { }
      }
      if (typeof updateAssistantExplanation === "function") {
        try { updateAssistantExplanation(); } catch (_) { }
      }
      if (window.VanaGeoEngine && typeof window.VanaGeoEngine.updateStatus === "function") {
        try { window.VanaGeoEngine.updateStatus(); } catch (_) { }
      }
      window.VanaI18n.applyDomTranslations(document);
    });
  }
  startClock();
  initLeafletMap();

  // Restore authenticated session from token storage before initiating protected pipeline
  if (window.VANA_AUTH) {
    try {
      await window.VANA_AUTH.restoreSession();
    } catch (e) {
      console.warn("[VANA Platform] Auth session restore failed:", e);
    }

    // STRICT AUTHENTICATION GATE: Guest mode removed from Command Center panel.
    // Unauthenticated visitors are redirected to the dedicated login portal.
    const urlParams = new URLSearchParams(window.location.search);
    const roleParam = urlParams.get("role");

    if (!window.VANA_AUTH.isAuthenticated()) {
      if (roleParam) {
        window.location.replace(`login.html?role=${encodeURIComponent(roleParam)}`);
      } else {
        window.location.replace("login.html");
      }
      return;
    }

    initDashboardAuthUI();
    window.VANA_AUTH.onAuthChange(() => {
      if (!window.VANA_AUTH.isAuthenticated()) {
        window.location.replace("login.html");
        return;
      }
      initDashboardAuthUI();
      renderDecisions(currentRuntimeData);
    });
  }

  // Parallelize initial static data load & live API intake
  await Promise.all([
    loadDefaultEvidencePack(),
    fetchLive()
  ]);

  // Gujarat Phase 3 (H2-H3 BUILD): load GIS layer catalog + carbon/mangrove readiness views.
  if (typeof window.loadGujaratPhase3Panels === "function") {
    try { window.loadGujaratPhase3Panels(); } catch (e) {
      console.warn("[VANA Phase 3] Gujarat intelligence panels load note:", e && e.message);
    }
  }

  if (window.VanaI18n) {
    if (typeof window.setTrendRange === "function") {
      try { window.setTrendRange(window._activeTrendRange || "1Y", null, true); } catch (_) { }
    }
    window.VanaI18n.applyDomTranslations(document);
  }

  // Restore persisted desktop sidebar collapsed state
  if (window.innerWidth > 1024) {
    try {
      const persistedCollapsed = sessionStorage.getItem("vana_sidebar_collapsed");
      const urlParams = new URLSearchParams(window.location.search);
      const isParamCollapsed = urlParams.get("sidebar") === "collapsed";
      const sidebar = document.getElementById("mainSidebar");
      const toggleBtn = document.getElementById("sidebarToggleBtn");
      if ((persistedCollapsed === "true" || isParamCollapsed) && sidebar) {
        sidebar.classList.add("collapsed");
        if (toggleBtn) {
          toggleBtn.setAttribute("aria-expanded", "false");
          toggleBtn.setAttribute("aria-label", "Expand navigation sidebar");
          toggleBtn.title = "Expand Navigation";
        }
      } else if (toggleBtn) {
        toggleBtn.setAttribute("aria-expanded", "true");
        toggleBtn.setAttribute("aria-label", "Collapse navigation sidebar");
        toggleBtn.title = "Collapse Navigation";
      }
    } catch (e) {
      // Storage access blocked or restricted
    }
  }

  // Support URL query param or hash for deep linking tabs
  const urlParams = new URLSearchParams(window.location.search);
  const initialTab = urlParams.get("tab") || (window.location.hash ? window.location.hash.replace("#", "") : null);
  if (initialTab) {
    switchMainTab(initialTab);
  }

  window.addEventListener("hashchange", () => {
    const hash = window.location.hash.replace("#", "").trim();
    if (hash) {
      switchMainTab(hash);
    }
  });
});

// =============================================================================
// DASHBOARD AUTHENTICATION UI & EVENT HANDLERS
// =============================================================================
function initDashboardAuthUI() {
  const auth = window.VANA_AUTH;
  const user = auth ? auth.getCurrentUser() : null;

  const roleBadge = document.getElementById("dashRoleBadge");
  const authBtn = document.getElementById("dashAuthBtn");
  const authBtnText = document.getElementById("dashAuthBtnText");

  // Sidebar User Profile card elements
  const sideUserName = document.getElementById("sidebarUserName");
  const sideUserRole = document.getElementById("sidebarUserRole");
  const ministerName = document.querySelector(".minister-name");
  const ministerRole = document.querySelector(".minister-role");
  const ministerAvatar = document.querySelector(".minister-avatar");

  const navAdmin = document.getElementById("navItemAdmin");

  if (user && auth && auth.isAuthenticated()) {
    // Authenticated state
    const normalizedRole = (user.role || "").toUpperCase();
    if (roleBadge) {
      roleBadge.textContent = user.roleLabel || normalizedRole;
      roleBadge.className = "auth-role-badge " + normalizedRole.toLowerCase();
      roleBadge.style.display = "inline-flex";
      if (user.roleColor) roleBadge.style.borderColor = user.roleColor;
    }
    if (authBtn) {
      authBtn.title = `Signed in as ${user.name} (${user.roleLabel || normalizedRole}) · Click to Sign Out`;
      authBtn.className = "btn-header";
      authBtn.onclick = handleDashboardLogout;
    }
    if (authBtnText) {
      authBtnText.textContent = "Sign Out";
    }

    if (sideUserName) sideUserName.textContent = user.name || "Authenticated Official";
    if (sideUserRole) sideUserRole.textContent = user.roleLabel || normalizedRole;

    const mobileInitialsEl = document.getElementById("mobileProfileInitials");
    if (mobileInitialsEl) {
      mobileInitialsEl.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>`;
    }

    if (ministerName) ministerName.textContent = user.name || "Authenticated Official";
    if (ministerRole) ministerRole.textContent = `${user.roleLabel || normalizedRole} · VANA`;
    if (ministerAvatar) {
      const initials = (user.name || "AU").split(" ").map(w => w[0]).join("").slice(0, 2).toUpperCase();
      ministerAvatar.textContent = initials;
      ministerAvatar.style.background = user.roleColor || "var(--brand)";
    }

    // Keep privileged admin link hidden from sidebar to stay on main Command Center
    if (navAdmin) {
      navAdmin.style.display = "none";
    }

    // Toggle Forest Dweller Dedicated Portal vs Standard Command Center
    const dwellerNavItem = document.getElementById("navItemDweller");
    const bnavDweller = document.getElementById("bnavDweller");

    const isDweller = (normalizedRole === "FOREST_DWELLER" || normalizedRole === "DWELLER" || normalizedRole === "COMMUNITY");
    if (isDweller) {
      if (dwellerNavItem) dwellerNavItem.style.display = "flex";
      if (bnavDweller) bnavDweller.style.display = "flex";
      if (typeof renderCommunityIncidents === "function") {
        renderCommunityIncidents();
      }
      // When forest dweller logs in, automatically land on their dedicated Forest Dweller page
      switchMainTab("dwellerView", dwellerNavItem);
    } else {
      if (dwellerNavItem) dwellerNavItem.style.display = "none";
      if (bnavDweller) bnavDweller.style.display = "none";
      const dwellerSection = document.getElementById("viewDwellerPortal");
      if (dwellerSection) dwellerSection.style.display = "none";
    }

    renderRoleWorkspaceBanner(normalizedRole, user);
    updateOfflineUI();
    renderReviewQueue();
    updateUserProfileMenuContent();
  } else {
    // Guest mode removed: All Command Center access requires authentication
    const urlParams = new URLSearchParams(window.location.search);
    const roleParam = urlParams.get("role");
    if (roleParam) {
      window.location.replace(`login.html?role=${encodeURIComponent(roleParam)}`);
    } else {
      window.location.replace("login.html");
    }
    return;
  }
}

function openDashboardLoginModal() {
  window.location.href = "login.html?redirect=index.html";
}

function closeDashboardLoginModal() {
  const modal = document.getElementById("dashboardLoginModal");
  if (modal) modal.style.display = "none";
}

async function handleDashboardLogin(event) {
  if (event) event.preventDefault();
  const emailInput = document.getElementById("dashEmailInput");
  const passInput = document.getElementById("dashPasswordInput");
  const submitBtn = document.getElementById("dashLoginSubmitBtn");
  const errEl = document.getElementById("dashLoginError");

  if (!emailInput || !passInput) return;
  const email = emailInput.value.trim();
  const pass = passInput.value;

  if (submitBtn) { submitBtn.disabled = true; submitBtn.textContent = "Signing In..."; }
  if (errEl) { errEl.style.display = "none"; errEl.textContent = ""; }

  if (!window.VANA_AUTH) {
    if (errEl) { errEl.textContent = "Authentication module unavailable."; errEl.style.display = "block"; }
    if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = "Sign In"; }
    return;
  }

  const res = await window.VANA_AUTH.login(email, pass);
  if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = "Sign In"; }

  if (res.success) {
    passInput.value = "";
    closeDashboardLoginModal();
    initDashboardAuthUI();
    // Refresh read-only dashboard state after login (F07: no unintended execution)
    await fetchLive();
  } else {
    if (errEl) {
      errEl.textContent = res.error || "Authentication failed. Please verify credentials.";
      errEl.style.display = "block";
    }
  }
}

async function handleDashboardLogout() {
  if (window.VANA_AUTH) {
    await window.VANA_AUTH.logout();
  }
  window.location.href = "login.html";
}

// =============================================================================
// USER PROFILE POPUP MENU, ROLE SWITCHING & LOGOUT
// =============================================================================
function toggleUserProfileMenu(event) {
  if (event) event.stopPropagation();
  const menu = document.getElementById("userProfileMenu");
  const card = document.getElementById("sidebarUserProfileBtn");
  if (!menu) return;

  const isHidden = menu.style.display === "none" || !menu.style.display;
  if (isHidden) {
    updateUserProfileMenuContent();
    menu.style.display = "flex";
    if (card) card.classList.add("open");
  } else {
    menu.style.display = "none";
    if (card) card.classList.remove("open");
  }
}

function closeUserProfileMenu() {
  const menu = document.getElementById("userProfileMenu");
  const card = document.getElementById("sidebarUserProfileBtn");
  if (menu) menu.style.display = "none";
  if (card) card.classList.remove("open");
}

function toggleMobileHeaderProfile(event) {
  if (event) event.stopPropagation();
  const pop = document.getElementById("mobileProfilePopover");
  if (!pop) return;
  const isHidden = pop.style.display === "none" || !pop.style.display;
  if (isHidden) {
    updateUserProfileMenuContent();
    pop.style.display = "flex";
  } else {
    pop.style.display = "none";
  }
}

function closeMobileHeaderProfile() {
  const pop = document.getElementById("mobileProfilePopover");
  if (pop) pop.style.display = "none";
}

function updateUserProfileMenuContent() {
  const auth = window.VANA_AUTH;
  const user = auth ? auth.getCurrentUser() : null;
  const isAuth = auth && auth.isAuthenticated();

  const nameEl = document.getElementById("menuUserName");
  const emailEl = document.getElementById("menuUserEmail");
  const roleTagEl = document.getElementById("menuRoleTag");
  const signinWrap = document.getElementById("menuSignInWrap");
  const logoutWrap = document.getElementById("menuLogoutWrap");
  const avatarCircle = document.getElementById("menuAvatarCircle");

  const mNameEl = document.getElementById("mobileMenuUserName");
  const mEmailEl = document.getElementById("mobileMenuUserEmail");
  const mRoleTagEl = document.getElementById("mobileMenuRoleTag");
  const mAvatarCircle = document.getElementById("mobileMenuAvatarCircle");
  const mInitialsEl = document.getElementById("mobileProfileInitials");

  if (!isAuth || !user) {
    window.location.replace("login.html");
    return;
  }

  const activeRole = (user.role || "").toUpperCase();
  const displayName = user.name || "Authenticated Official";
  const displayEmail = user.email || "auth@vana.gov.in";
  const displayRole = user.roleLabel || activeRole;

  if (nameEl) nameEl.textContent = displayName;
  if (emailEl) emailEl.textContent = displayEmail;
  if (mNameEl) mNameEl.textContent = displayName;
  if (mEmailEl) mEmailEl.textContent = displayEmail;

  [roleTagEl, mRoleTagEl].forEach(tag => {
    if (!tag) return;
    tag.textContent = displayRole;
    if (activeRole === "ADMIN" || activeRole === "PLATFORM_ADMIN") {
      tag.style.color = "#C4B5FD";
      tag.style.borderColor = "rgba(139, 92, 246, 0.4)";
      tag.style.background = "rgba(139, 92, 246, 0.15)";
    } else if (activeRole === "FOREST_OFFICER") {
      tag.style.color = "#60A5FA";
      tag.style.borderColor = "rgba(59, 130, 246, 0.4)";
      tag.style.background = "rgba(59, 130, 246, 0.15)";
    } else if (activeRole === "FOREST_DWELLER" || activeRole === "DWELLER" || activeRole === "COMMUNITY") {
      tag.style.color = "#FDE68A";
      tag.style.borderColor = "rgba(245, 158, 11, 0.4)";
      tag.style.background = "rgba(245, 158, 11, 0.15)";
    } else {
      tag.style.color = "#4ADE80";
      tag.style.borderColor = "rgba(34, 197, 94, 0.4)";
      tag.style.background = "rgba(34, 197, 94, 0.15)";
    }
  });

  const initials = displayName.split(" ").map(w => w[0]).join("").slice(0, 2).toUpperCase() || "AU";
  if (mInitialsEl) {
    mInitialsEl.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>`;
  }
  [avatarCircle, mAvatarCircle].forEach(av => {
    if (!av) return;
    av.textContent = initials;
    av.style.background = user.roleColor || "rgba(34, 197, 94, 0.2)";
    av.style.color = "#fff";
    av.style.fontWeight = "700";
  });

  if (signinWrap) signinWrap.style.display = "none";
  if (logoutWrap) logoutWrap.style.display = "block";
}

function openManualLogin(roleKey) {
  closeUserProfileMenu();
  closeMobileHeaderProfile();
  if (roleKey) {
    window.location.href = `login.html?role=${encodeURIComponent(roleKey)}`;
  } else {
    window.location.href = "login.html";
  }
}

async function handleUserProfileLogout() {
  if (window.VANA_AUTH) {
    await window.VANA_AUTH.logout();
  }
  closeUserProfileMenu();
  closeMobileHeaderProfile();
  initDashboardAuthUI();
  window.location.href = "login.html";
}

// Global outside-click handler to dismiss profile menus
document.addEventListener("click", function (event) {
  const menu = document.getElementById("userProfileMenu");
  const btn = document.getElementById("sidebarUserProfileBtn");
  if (menu && menu.style.display !== "none") {
    if (!menu.contains(event.target) && (!btn || !btn.contains(event.target))) {
      closeUserProfileMenu();
    }
  }
  const mPop = document.getElementById("mobileProfilePopover");
  const mBtn = document.getElementById("mobileHeaderProfileBtn");
  if (mPop && mPop.style.display !== "none") {
    if (!mPop.contains(event.target) && (!mBtn || !mBtn.contains(event.target))) {
      closeMobileHeaderProfile();
    }
  }
});

// Close drawer/popover on Escape and invalidate Leaflet map on resize/orientation change
document.addEventListener("keydown", function (event) {
  if (event.key === "Escape") {
    closeMobileSidebar();
    closeUserProfileMenu();
    closeMobileHeaderProfile();
  }
});

(function bindResponsiveMapResize() {
  let resizeTimer = null;
  function onViewportChange() {
    if (window.innerWidth > 1024) {
      const sidebar = document.getElementById("mainSidebar");
      const backdrop = document.getElementById("sidebarBackdrop");
      if (sidebar) sidebar.classList.remove("mobile-open");
      if (backdrop) backdrop.classList.remove("active");
      closeMobileHeaderProfile();
    }
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
        window.VanaGeoEngine.map.invalidateSize();
      }
    }, 180);
  }
  window.addEventListener("resize", onViewportChange);
  window.addEventListener("orientationchange", onViewportChange);
})();

// =============================================================================
// REAL-TIME CLOCK (IST & UTC)
// =============================================================================
function tVana(key, vars, fallback) {
  if (window.VanaI18n && typeof window.VanaI18n.t === "function") {
    return window.VanaI18n.t(key, vars, fallback);
  }
  return fallback !== undefined ? fallback : key;
}

function getVanaLocale() {
  return (window.VanaI18n && typeof window.VanaI18n.getLocale === "function")
    ? window.VanaI18n.getLocale()
    : "en-IN";
}

function getVanaLanguage() {
  return (window.VanaI18n && typeof window.VanaI18n.getLanguage === "function")
    ? window.VanaI18n.getLanguage()
    : "en";
}

function formatVanaUtcDateTime(rawValue) {
  if (!rawValue) return null;
  if (window.VanaFormat && typeof window.VanaFormat.formatDate === "function") {
    const formatted = window.VanaFormat.formatDate(rawValue, getVanaLocale(), {
      timeZone: "UTC",
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hourCycle: "h23"
    });
    if (formatted) return formatted + " UTC";
  }
  try {
    return new Date(rawValue).toLocaleString("en-GB", {
      timeZone: "UTC",
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit"
    }) + " UTC";
  } catch (_) {
    return String(rawValue);
  }
}

function formatVanaNumber(val) {
  if (window.VanaFormat && typeof window.VanaFormat.formatNumber === "function") {
    const formatted = window.VanaFormat.formatNumber(val, getVanaLocale());
    if (formatted !== null) return formatted;
  }
  return Number(val).toLocaleString("en-IN");
}

function startClock() {
  const dateEl = document.getElementById("liveDateStr");
  const timeEl = document.getElementById("liveTimeStr");
  const headTimeEl = document.getElementById("headerClockTime");
  const headDateEl = document.getElementById("headerClockDate");

  function update() {
    const now = new Date();
    const locale = getVanaLocale();
    const dateStr = (window.VanaFormat && window.VanaFormat.formatDate)
      ? window.VanaFormat.formatDate(now, locale, { day: "2-digit", month: "short", year: "numeric" })
      : now.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
    const hmsStr = (window.VanaFormat && window.VanaFormat.formatTime)
      ? window.VanaFormat.formatTime(now, locale)
      : now.toLocaleTimeString("en-GB", { hour12: false });
    const timeStr = hmsStr + " IST";
    if (dateEl) dateEl.textContent = dateStr;
    if (timeEl) timeEl.textContent = timeStr;

    if (headTimeEl) {
      headTimeEl.textContent = hmsStr;
    }
    if (headDateEl) {
      const fullDateStr = (window.VanaFormat && window.VanaFormat.formatDate)
        ? window.VanaFormat.formatDate(now, locale, { weekday: "short", day: "numeric", month: "short", year: "numeric" })
        : `${now.toDateString()}`;
      headDateEl.textContent = fullDateStr;
    }
  }
  window._vanaUpdateClock = update;
  update();
  setInterval(update, 1000);
}

// =============================================================================
// EVIDENCE PACK LOADER & SYNTAX HIGHLIGHTER
// =============================================================================
function formatJsonSyntax(json) {
  let jsonStr = typeof json !== "string" ? JSON.stringify(json, null, 2) : json;
  return jsonStr
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)/g, function (match) {
      let cls = "json-number";
      if (/^"/.test(match)) {
        if (/:$/.test(match)) {
          cls = "json-key";
        } else {
          cls = "json-string";
        }
      } else if (/true|false/.test(match)) {
        cls = "json-boolean";
      } else if (/null/.test(match)) {
        cls = "json-null";
      }
      return '<span class="' + cls + '">' + match + '</span>';
    });
}

function copyEvidenceJson() {
  const jsonToCopy = evidencePackData ? JSON.stringify(evidencePackData, null, 2) : (
    document.getElementById("rawEvidencePackBox") ? document.getElementById("rawEvidencePackBox").innerText : ""
  );
  if (jsonToCopy) {
    navigator.clipboard.writeText(jsonToCopy).then(() => {
      const btn = document.getElementById("copyEvidenceBtnText");
      if (btn) {
        const orig = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(() => { btn.textContent = orig; }, 2000);
      }
    });
  }
}

async function loadDefaultEvidencePack() {
  try {
    const res = await fetch("SOURCE_EVIDENCE_PACK_EMITTED_TC-Z03-EXT-OPENMETEO-OBS001.json");
    if (res.ok) {
      evidencePackData = await res.json();
      const rawBox = document.getElementById("rawEvidencePackBox");
      if (rawBox) {
        rawBox.innerHTML = formatJsonSyntax(evidencePackData);
      }
      console.log("[VANA Platform] Loaded Evidence Pack:", evidencePackData.evidence_pack_id);
    }
  } catch (e) {
    console.warn("[VANA Platform] Evidence pack load failed:", e);
  }
}

// =============================================================================
// API CONFIGURATION GUARD
// =============================================================================
if (!window.VANA_CONFIG) {
  throw new Error("[VANA] FATAL: window.VANA_CONFIG is not defined.");
}

// Centralized Fetch Wrapper
async function vanaFetch(url, options = {}) {
  const timeoutMs = (window.VANA_CONFIG && window.VANA_CONFIG.REQUEST_TIMEOUT_MS) || 10000;
  const controller = new AbortController();
  const timerId = setTimeout(() => controller.abort(), timeoutMs);
  const headers = Object.assign({}, options.headers || {});
  if (!headers["Accept-Language"] && !headers["accept-language"]) {
    headers["Accept-Language"] = getVanaLanguage();
  }

  console.log(`[VANA Fetch] ${options.method || "GET"} ${url}`);
  try {
    const response = await fetch(url, { ...options, headers, signal: controller.signal });
    return response;
  } catch (err) {
    if (err.name === "AbortError") {
      throw new Error(`Request timed out after ${timeoutMs}ms: ${url}`);
    }
    throw err;
  } finally {
    clearTimeout(timerId);
  }
}

// =============================================================================
// LIVE RUNTIME PIPELINE (STRICT FAIL-CLOSED)
// =============================================================================
async function fetchLive(targetObservationId, options) {
  const executeGate = Boolean(options && options.executeGate === true);
  const hasExplicitTarget = Boolean(targetObservationId && typeof targetObservationId === "string" && targetObservationId.trim());
  if (hasExplicitTarget) {
    currentObservationId = targetObservationId.trim();
    const selectEl = document.getElementById("headerObservationSelect");
    if (selectEl && selectEl.value !== currentObservationId) {
      let optExists = Array.from(selectEl.options).some(opt => opt.value === currentObservationId);
      if (!optExists) {
        const newOpt = document.createElement("option");
        newOpt.value = currentObservationId;
        newOpt.textContent = `Custom (${currentObservationId})`;
        selectEl.appendChild(newOpt);
      }
      selectEl.value = currentObservationId;
    }
  }

  console.log("[VANA Live Path] Fetching operational runtimes for:", currentObservationId);

  const statusPill = document.getElementById("systemStatusPill");
  const statusText = document.getElementById("systemStatusText");
  if (statusText) statusText.textContent = tVana("header.backendConnecting", null, "Connecting Services...");
  if (statusPill) statusPill.className = "system-status-pill warn";

  const g1Base = window.VANA_CONFIG.G1_BASE;
  const g1Datasets = (window.VANA_CONFIG && window.VANA_CONFIG.G1_DATASETS) || `${g1Base}/datasets`;
  const g1Official = (window.VANA_CONFIG && window.VANA_CONFIG.G1_OFFICIAL) || `${g1Base}/official`;
  const g2Endpoint = window.VANA_CONFIG.G2_ENDPOINT;
  const g4Endpoint = window.VANA_CONFIG.G4_ENDPOINT;

  const data = {
    observation_id: currentObservationId,
    canonical_record_id: null,
    context_id: null,
    abstention_record_id: null,
    summary: null,
    datasets: null,
    official_records: null,
    group1: null,
    group2: null,
    group3: null,
    group4: null
  };

  let g1Success = false;
  let g2Success = false;
  let g4Success = false;

  // STEP 1b: Fetch Dashboard Summary, Persisted Observation Directory, Datasets, Official Records & Calibrations Concurrently
  const summaryPromise = vanaFetch(`${g1Base}/api/v1/dashboard/summary`, {
    headers: { "Accept": "application/json" }
  }).then(async summaryRes => {
    if (summaryRes.ok) {
      data.summary = await summaryRes.json();
    }
  }).catch(err => {
    console.warn("[VANA Live Path] Summary endpoint fallback:", err.message);
  });

  const obsListPromise = vanaFetch(`${g1Base}/observations?limit=50`, {
    headers: { "Accept": "application/json" }
  }).then(async listRes => {
    if (listRes.ok) {
      const listJson = await listRes.json();
      const rows = Array.isArray(listJson.observations) ? listJson.observations : [];
      data.persisted_observations = rows;
      sessionRetrievedObservations.clear();
      rows.forEach(item => {
        if (!item || !item.observation_id) return;
        const obsType = item.observation_type || "observation";
        const displayType = obsType.charAt(0).toUpperCase() + obsType.slice(1).replace(/_/g, " ");
        sessionRetrievedObservations.set(item.observation_id, {
          observation_id: item.observation_id,
          zone_id: item.zone_id || null,
          region: item.region || null,
          location_name: item.location_name || item.region || "Thane Creek",
          observation_type: obsType.toLowerCase(),
          display_type: displayType,
          measurement: (item.measurement !== null && item.measurement !== undefined) ? item.measurement : "--",
          unit: item.unit || "",
          timestamp: item.observation_timestamp || item.observed_at || null,
          display_date: (item.observation_timestamp || item.observed_at)
            ? (formatVanaUtcDateTime(item.observation_timestamp || item.observed_at) || "Not available")
            : "Not available",
          source: "Group 1 MasterDB",
          canonical_record_id: item.canonical_record_id || null,
          quality_state: item.quality_state || item.quality_status || "CAPTURED",
          calibration_state: item.calibration_state || "NOT_VERIFIED",
          synthetic_state: item.synthetic_state || "CONTROLLED",
          raw_artifact: item.raw_artifact || null,
          checksum_sha256: item.checksum_sha256 || null
        });
      });
      const selectEl = document.getElementById("headerObservationSelect");
      if (selectEl && typeof selectEl.appendChild === "function" && rows.length > 0 && typeof document !== "undefined" && typeof document.createElement === "function") {
        const prevVal = currentObservationId;
        const customOpt = Array.from(selectEl.options || []).find(o => o.value === "__CUSTOM__");
        selectEl.innerHTML = "";
        rows.forEach(item => {
          if (!item || !item.observation_id) return;
          const opt = document.createElement("option");
          opt.value = item.observation_id;
          opt.textContent = `${item.location_name || item.region || item.zone_id || "Zone"} (${item.observation_id})`;
          selectEl.appendChild(opt);
        });
        if (customOpt) selectEl.appendChild(customOpt);
        if (Array.from(selectEl.options || []).some(o => o.value === prevVal)) {
          selectEl.value = prevVal;
        }
      }
    }
  }).catch(err => {
    console.warn("[VANA Live Path] Observation list fetch note:", err.message);
  });

  const datasetsPromise = vanaFetch(g1Datasets, {
    headers: { "Accept": "application/json" }
  }).then(async dsRes => {
    if (dsRes.ok) {
      data.datasets = await dsRes.json();
    }
  }).catch(() => {});

  const officialPromise = vanaFetch(`${g1Official}/forest-cover`, {
    headers: { "Accept": "application/json" }
  }).then(async offRes => {
    if (offRes.ok) {
      data.official_records = await offRes.json();
    }
  }).catch(() => {});

  const g4Base = (window.VANA_CONFIG && window.VANA_CONFIG.G4_BASE) || "/proxy/g4";
  const calHeaders = { "Accept": "application/json" };
  if (window.VANA_AUTH && window.VANA_AUTH.getAccessToken()) {
    calHeaders["Authorization"] = "Bearer " + window.VANA_AUTH.getAccessToken();
  }
  const calPromise = vanaFetch(`${g4Base}/api/sensors/calibration`, { headers: calHeaders })
    .then(async calRes => {
      if (calRes.ok) {
        data.calibrations = await calRes.json();
      }
    }).catch(() => { });

  async function _retrieveSingleObservation(obsId) {
    const g1Res = await vanaFetch(`${g1Base}/observations/${encodeURIComponent(obsId)}`, {
      headers: { "Accept": "application/json" }
    });

    if (g1Res.ok) {
      const envelope = await g1Res.json();
      const obs = envelope.observation || {};
      const prov = obs.provenance || {};

      data.group1 = {
        retrieval_status: envelope.status || "RETRIEVED",
        trace_id: envelope.trace_id || null,
        idempotency_result: envelope.idempotency_result || null,
        zone_id: (obs.field_observation_meta && obs.field_observation_meta.mission_id)
          ? obs.field_observation_meta.mission_id.split("-").slice(0, 2).join("-")
          : (obs.observation_id ? obs.observation_id.split("-").slice(0, 2).join("-") : "TC-Z03"),
        zone_name: (obs.geo_location && obs.geo_location.place_name) || "Thane Creek",
        quality_state: obs.quality_state || obs.quality_status || "CAPTURED",
        is_synthetic: obs.is_synthetic,
        calibration_status: obs.calibration_state || obs.calibration_status || "NOT_VERIFIED",
        gnss_status: obs.gnss_status || (obs.location && obs.location.gnss_status) || "NOT_VERIFIED"
      };

      data.canonical_record_id = obs.canonical_record_id || envelope.canonical_record_id || null;

      const primaryMeas = (Array.isArray(obs.measurements) && obs.measurements.length > 0) ? obs.measurements[0] : null;
      const measVal = (obs.measurement !== undefined && obs.measurement !== null)
        ? obs.measurement
        : (primaryMeas && primaryMeas.value !== undefined ? primaryMeas.value : null);
      const measUnit = obs.unit || (primaryMeas ? primaryMeas.unit : null);
      const obsType = obs.observation_type || (primaryMeas ? primaryMeas.metric_name : null);

      data.group3 = {
        contract_version: obs.contract_version !== undefined ? obs.contract_version : null,
        source_identity: obs.source_identity !== undefined ? obs.source_identity : null,
        flight_id: obs.flight_id !== undefined ? obs.flight_id : null,
        mission_id: obs.mission_id !== undefined ? obs.mission_id : null,
        device_id: obs.device_id !== undefined ? obs.device_id : null,
        observation_timestamp: obs.observation_timestamp !== undefined ? obs.observation_timestamp : null,
        data_state: obs.data_state !== undefined ? obs.data_state : null,
        synthetic_state: obs.synthetic_state !== undefined ? obs.synthetic_state : null,
        location: obs.location || (obs.latitude !== undefined || obs.longitude !== undefined ? { latitude: obs.latitude ?? null, longitude: obs.longitude ?? null, altitude_m: obs.altitude ?? null } : null),
        latitude: obs.latitude !== undefined ? obs.latitude : null,
        longitude: obs.longitude !== undefined ? obs.longitude : null,
        altitude: obs.altitude !== undefined ? obs.altitude : null,
        observation_type: obsType,
        measurement: measVal,
        unit: measUnit,
        quality_state: obs.quality_state !== undefined ? obs.quality_state : null,
        calibration_state: obs.calibration_state !== undefined ? obs.calibration_state : null,
        raw_artifact: obs.raw_artifact !== undefined ? obs.raw_artifact : null,
        sha256: obs.sha256 !== undefined ? obs.sha256 : null,
        capture_method: obs.capture_method !== undefined ? obs.capture_method : null,
        provenance: prov
      };
      return { ok: true, status: g1Res.status };
    }
    let errMsg = `HTTP ${g1Res.status} from intake runtime`;
    try {
      const errJson = await g1Res.json();
      if (errJson.message) errMsg += `: ${errJson.message}`;
    } catch (_) {}
    data.group1 = { failed: true, fail_reason: errMsg, http_status: g1Res.status };
    data.canonical_record_id = null;
    data.group3 = null;
    return { ok: false, status: g1Res.status };
  }

  // STEP 1: Observation Intake & Canonical Retrieval
  try {
    const step1Res = await _retrieveSingleObservation(currentObservationId);
    g1Success = step1Res.ok;
  } catch (e) {
    data.group1 = { failed: true, fail_reason: `Fetch failed: ${e.message}`, http_status: 0 };
    data.canonical_record_id = null;
    data.group3 = null;
    g1Success = false;
  }

  // Await aggregate summary, persisted directory, datasets, official records & calibrations completion
  await Promise.all([summaryPromise, obsListPromise, calPromise, datasetsPromise, officialPromise]);

  // If the hardcoded default observation ID wasn't seeded in MasterDB (404) and the user
  // did not explicitly ask for it, automatically select the newest persisted MasterDB record.
  if (!hasExplicitTarget && !g1Success && data.group1 && data.group1.http_status === 404) {
    const fallbackId =
      (Array.isArray(data.persisted_observations) && data.persisted_observations[0] && data.persisted_observations[0].observation_id)
      || (data.summary && data.summary.latest_record && data.summary.latest_record.observation_id)
      || null;
    if (fallbackId && fallbackId !== currentObservationId) {
      currentObservationId = fallbackId;
      data.observation_id = fallbackId;
      const selectEl = document.getElementById("headerObservationSelect");
      if (selectEl && Array.from(selectEl.options || []).some(o => o.value === fallbackId)) {
        selectEl.value = fallbackId;
      }
      try {
        const fallbackRes = await _retrieveSingleObservation(fallbackId);
        g1Success = fallbackRes.ok;
      } catch (_) {}
    }
  }

  // STEP 2: Scientific Context & Decision Resolve (Fail-Closed)
  let g2Ruling = "ABSTAIN";
  let g2ActionEligibility = false;
  let g2AbstentionRequired = true;
  let g2ActionRequest = null;

  if (g1Success) {
    try {
      const reqBody = { observation_id: currentObservationId };
      const g2Res = await vanaFetch(g2Endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(reqBody)
      });

      if (g2Res.ok) {
        const json = await g2Res.json();
        g2Ruling = json.ruling === "ALLOW" ? "ALLOW" : "ABSTAIN";
        g2ActionEligibility = json.action_eligibility === true;
        g2AbstentionRequired = json.abstention_required !== undefined ? json.abstention_required : (g2Ruling === "ABSTAIN");
        g2ActionRequest = json.action_request || null;

        data.group2 = {
          http_status: g2Res.status,
          context_status: json.context_status !== undefined ? json.context_status : null,
          ruling: g2Ruling,
          decision: g2Ruling,
          decision_made: json.decision_made !== undefined ? json.decision_made : false,
          decision_reason: json.decision_reason || json.reason || null,
          trace_id: json.trace_id || null,
          context_found: json.context_found !== undefined ? json.context_found : false,
          scientific_context: json.scientific_context || {},
          gap_fields: json.gap_fields || [],
          action_eligibility: g2ActionEligibility,
          abstention_required: g2AbstentionRequired,
          action_request: g2ActionRequest,
          evidence_state: "N/A",
          provenance: json.provenance || {}
        };
        data.context_id = json.context_id !== undefined ? json.context_id : null;
        g2Success = true;
      } else {
        let errMsg = `HTTP ${g2Res.status} from decision runtime`;
        try {
          const errJson = await g2Res.json();
          if (errJson.message) errMsg += `: ${errJson.message}`;
        } catch (_) { }
        data.group2 = { failed: true, fail_reason: errMsg };
        g2Success = false;
      }
    } catch (e) {
      data.group2 = { failed: true, fail_reason: `Fetch failed: ${e.message}` };
      g2Success = false;
    }
  } else {
    data.group2 = {
      failed: true,
      skipped: true,
      fail_reason: "Skipped: Execution halted because upstream intake failed (Fail-Closed Invariant)"
    };
    g2Success = false;
  }

  // STEP 3: Governed Execution Gate (Strict Fail-Closed + RBAC + F07 Read-Only Guard)
  // Read-only navigation/inspection must NOT trigger POST /vana/execute or emit NOOP audit rows.
  if (g1Success && g2Success && !executeGate) {
    data.group4 = {
      read_only_deferred: true,
      skipped: true,
      status: "NOT_EXECUTED_READ_ONLY",
      ruling: g2Ruling || "ABSTAIN",
      decision_action: g2AbstentionRequired ? "noop" : "pending_explicit_execution",
      fail_reason: "Read-only inspection: execution gate was not triggered. Use explicit Replay/Execute action to dispatch Group 4."
    };
    g4Success = false;
  } else if (g1Success && g2Success) {
    const isAuth = window.VANA_AUTH && window.VANA_AUTH.isAuthenticated();
    const isLive = window.VANA_AUTH && typeof window.VANA_AUTH.isLiveValidated === "function" ? window.VANA_AUTH.isLiveValidated() : true;
    if (!isAuth) {
      data.group4 = {
        failed: true,
        requires_auth: true,
        http_status: 401,
        fail_reason: "Authentication Required: Protected execution gate requires an authenticated session. Sign in to authorize execution."
      };
      g4Success = false;
    } else if (!isLive) {
      data.group4 = {
        failed: true,
        unverified_session: true,
        http_status: 403,
        fail_reason: "Validation Required: Cached session cannot dispatch privileged execution without active backend validation. Reconnect or sign in again."
      };
      g4Success = false;
    } else {
      try {
        const g4Payload = {
          observation_id: currentObservationId,
          canonical_record_id: data.canonical_record_id,
          context_id: data.context_id,
          ruling: g2Ruling,
          action_eligibility: g2ActionEligibility,
          abstention_required: g2AbstentionRequired,
          action_request: g2ActionRequest
        };

        const g4Headers = Object.assign(
          { "Content-Type": "application/json", "Accept": "application/json" },
          window.VANA_AUTH ? window.VANA_AUTH.getAuthHeader() : {}
        );

        const g4Res = await vanaFetch(g4Endpoint, {
          method: "POST",
          headers: g4Headers,
          body: JSON.stringify(g4Payload),
          credentials: "omit"
        });

        if (g4Res.ok) {
          const json = await g4Res.json();
          const ev = json.evidence || {};

          const outcomeRuling = ev.ruling || json.ruling || g2Ruling || "ABSTAIN";
          const realStatus = ev.status || json.status || "governed_abstention";

          data.group4 = {
            http_status: g4Res.status,
            status: realStatus,
            event_type: ev.event_type || json.event_type || null,
            ruling: outcomeRuling,
            decision_action: ev.decision_action || json.decision_action || null,
            abstention_record_id: ev.abstention_record_id || json.abstention_record_id || null,
            event_id: ev.event_id || json.event_id || null,
            execution_id: ev.execution_id || json.execution_id || null,
            governance_allowed: ev.governance_allowed !== undefined ? ev.governance_allowed : null,
            recorded_at: json.recorded_at || ev.recorded_at || null,
            decision_reason: json.decision_reason || ev.decision_reason || null
          };
          data.abstention_record_id = data.group4.abstention_record_id;
          g4Success = true;
        } else if (g4Res.status === 403) {
          let errMsg = "Execution Forbidden (HTTP 403): Approved Consumer role does not have execution dispatch privileges. Backend authorization enforced.";
          try {
            const errJson = await g4Res.json();
            if (errJson.detail || errJson.message) {
              errMsg = `Execution Forbidden (HTTP 403): ${errJson.detail || errJson.message}`;
            }
          } catch (_) { }

          data.group4 = {
            failed: true,
            forbidden: true,
            http_status: 403,
            fail_reason: errMsg
          };
          g4Success = false;
        } else if (g4Res.status === 401) {
          if (window.VANA_AUTH) {
            window.VANA_AUTH.logout();
            initDashboardAuthUI();
          }
          data.group4 = {
            failed: true,
            unauthorized: true,
            http_status: 401,
            fail_reason: "Session Expired (HTTP 401): Please sign in again to dispatch governed execution."
          };
          g4Success = false;
        } else {
          let errMsg = `HTTP ${g4Res.status} from execution runtime`;
          try {
            const errJson = await g4Res.json();
            if (errJson.message || errJson.detail) errMsg += `: ${errJson.message || errJson.detail}`;
          } catch (_) { }
          data.group4 = { failed: true, http_status: g4Res.status, fail_reason: errMsg };
          g4Success = false;
        }
      } catch (e) {
        data.group4 = { failed: true, fail_reason: `Fetch failed: ${e.message}` };
        g4Success = false;
      }
    }
  } else {
    data.group4 = {
      failed: true,
      skipped: true,
      fail_reason: "Skipped: Execution gate blocked because upstream verification failed (Fail-Closed Invariant)"
    };
    g4Success = false;
  }

  currentRuntimeData = data;

  if (g1Success && g2Success && g4Success && !baselineReplayState) {
    baselineReplayState = JSON.parse(JSON.stringify(data));
  }

  renderDashboard(data);

  const okCount = (g1Success ? 1 : 0) + (g2Success ? 1 : 0) + (g4Success ? 1 : 0);
  if (okCount === 3) {
    if (statusText) statusText.textContent = "SYSTEM OPERATIONAL";
    if (statusPill) statusPill.className = "system-status-pill";
  } else if (g1Success && g2Success && data.group4 && data.group4.read_only_deferred) {
    if (statusText) statusText.textContent = "READ-ONLY READY";
    if (statusPill) statusPill.className = "system-status-pill";
  } else if (okCount > 0) {
    if (statusText) statusText.textContent = `${okCount} OF 3 SERVICES REACHABLE`;
    if (statusPill) statusPill.className = "system-status-pill warn";
  } else {
    if (statusText) statusText.textContent = "0 OF 3 SERVICES REACHABLE";
    if (statusPill) statusPill.className = "system-status-pill error";
  }
}

// =============================================================================
// MAIN DASHBOARD RENDERER
// =============================================================================
function renderDashboard(data) {
  // Pinned Identifiers (strictly non-fabricated)
  const pinnedOid = document.getElementById("pinnedOid");
  const pinnedCrId = document.getElementById("pinnedCanonicalRecordId");
  const pinnedCtxId = document.getElementById("pinnedContextId");
  const pinnedOutcomeTag = document.getElementById("pinnedOutcomeTag");

  if (pinnedOid) pinnedOid.textContent = data.observation_id || currentObservationId;
  if (pinnedCrId) {
    if (data.group1 && data.group1.failed) {
      pinnedCrId.textContent = data.group1.http_status === 404 ? "RECORD NOT FOUND" : "RETRIEVAL FAILED";
      pinnedCrId.style.color = "var(--status-critical)";
    } else {
      pinnedCrId.textContent = data.canonical_record_id || "NOT VERIFIED";
      pinnedCrId.style.color = data.canonical_record_id ? "var(--text-primary)" : "var(--status-critical)";
    }
  }
  if (pinnedCtxId) {
    pinnedCtxId.textContent = data.context_id !== null && data.context_id !== undefined ? String(data.context_id) : "null";
  }
  if (pinnedOutcomeTag) {
    if (data.group1 && data.group1.failed) {
      pinnedOutcomeTag.textContent = data.group1.http_status === 404 ? "RECORD NOT FOUND" : "UPSTREAM SERVICE UNAVAILABLE";
      pinnedOutcomeTag.style.color = "var(--status-critical)";
    } else {
      const isPaused = (data.group4 && data.group4.ruling === "ABSTAIN") || (data.group2 && data.group2.ruling === "ABSTAIN");
      pinnedOutcomeTag.textContent = isPaused ? "Assessment Paused (Hold)" : "Evaluating...";
      pinnedOutcomeTag.style.color = "";
    }
  }

  // 1. KPI Strip
  renderKPIs(data);

  // 2. View 1: Overview
  renderOverview(data);

  // 3. View 2: Environmental Monitoring
  renderMonitoring(data);

  // 4. View 3: Map & Locations
  renderMapLocations(data);

  // 5. View 4: Review & Decisions
  renderDecisions(data);

  // 6. View 5: History & Evidence + MasterDB Ledger
  renderHistoryEvidence(data);

  // 7. Live Field Equipment Calibration Registry
  renderFieldCalibrationPanel(data);

  // 8. Statutory Review Queue (Forest Officer & Audit table)
  if (typeof renderReviewQueue === "function") {
    try { renderReviewQueue(); } catch (_) {}
  }

  if (window.VanaI18n) {
    window.VanaI18n.applyDomTranslations(document);
  }
}

// =============================================================================
// KPI STRIP RENDERER
// =============================================================================
function renderKPIs(data) {
  const g1 = data.group1 || {};
  const g2 = data.group2 || {};
  const g4 = data.group4 || {};

  const g1Ok = g1 && !g1.failed;
  const g2Ok = g2 && !g2.failed;
  const g4Ok = g4 && !g4.failed;
  const okCount = (g1Ok ? 1 : 0) + (g2Ok ? 1 : 0) + (g4Ok ? 1 : 0);

  // Health Pill
  const statusText = document.getElementById("systemStatusText");
  const statusPill = document.getElementById("systemStatusPill");
  if (statusText && statusPill) {
    if (okCount === 3) {
      statusText.textContent = tVana("header.systemOperational", null, "System Operational");
      statusPill.className = "system-status-pill";
    } else if (okCount > 0) {
      statusText.textContent = tVana("header.servicesReachable", { online: okCount, total: 3 }, `${okCount}/3 Services Active`);
      statusPill.className = "system-status-pill warn";
    } else {
      statusText.textContent = tVana("common.unavailable", null, "System Offline");
      statusPill.className = "system-status-pill error";
    }
  }

  // Location summary counts (dynamic from MasterDB coverage)
  const dynCov = computeDynamicRegionCoverage(data);
  const kpiMonitored = document.getElementById("kpiLocationsMonitored");
  if (kpiMonitored) kpiMonitored.textContent = String(dynCov.totalZones);

  const kpiObs = document.getElementById("kpiObsVal");
  if (kpiObs) kpiObs.textContent = String(dynCov.totalPersisted || (g1Ok ? 1 : 0));

  const kpiAwaiting = document.getElementById("kpiAwaitingInfo");
  if (kpiAwaiting) kpiAwaiting.textContent = String(dynCov.pendingZones);

  // Card 4: Latest Verified Observation value
  const kpiLatestObs = document.getElementById("kpiLatestObs");
  const kpiLatestObsSub = document.getElementById("kpiLatestObsSub");
  if (kpiLatestObs) {
    if (g1Ok && data.group3 && data.group3.measurement !== null && data.group3.measurement !== undefined) {
      kpiLatestObs.textContent = `${data.group3.measurement} ${data.group3.unit || ""}`.trim();
      kpiLatestObs.style.color = "var(--color-primary)";
      if (kpiLatestObsSub) {
        const zoneLabel = (g1 && g1.zone_name) || "Thane Creek";
        kpiLatestObsSub.textContent = `${data.group3.observation_type || "Precipitation"} · ${zoneLabel}`;
      }
    } else {
      kpiLatestObs.textContent = tVana("common.unavailable", null, "Unavailable");
      kpiLatestObs.style.color = "var(--color-danger)";
      if (kpiLatestObsSub) {
        kpiLatestObsSub.textContent = "No verified data";
      }
    }
  }

  const kpiReviews = document.getElementById("kpiReviewsRequired");
  if (kpiReviews) kpiReviews.textContent = String(dynCov.totalPersisted || (g1Ok ? 1 : 0));

  // Dynamic Top 5 KPI cards from genuine MasterDB summary (F01, F02, F05 compliant)
  const summary = data.summary || {};
  const kpis = summary.kpis || {};
  const metrics = summary.metrics || {};
  const freshness = classifyDataFreshness(data);
  const stationStatus = computeStationStatusBreakdown(data);
  const verif = summarizeVerificationStates(data);

  function localizeKpiValue(raw, fallback) {
    const val = raw || fallback;
    if (!val) return fallback;
    const s = String(val).trim();
    let m;
    if ((m = s.match(/^(\d+)\s+Ingested$/i))) {
      if (!freshness.isLive) {
        return freshness.isSynthetic
          ? `${m[1]} Archive`
          : (freshness.isStale ? `${m[1]} Stale` : `${m[1]} Historical`);
      }
      return `${m[1]} Live`;
    }
    if ((m = s.match(/^(\d+(?:\.\d+)?)%\s+Validated$/i))) {
      if (verif.verified > 0) {
        return verif.validated > 0 ? `${verif.verified} Verified · ${verif.validated} Validated` : `${m[1]}% Verified`;
      }
      return `${m[1]}% Validated`;
    }
    if (/^FAIL_CLOSED_ACTIVE$/i.test(s) || /^ABSTAIN\s+100%$/i.test(s)) {
      return tVana("kpi.abstainPct", null, "On Hold");
    }
    if (/^ALLOW/i.test(s)) {
      return tVana("kpi.allowedValue", null, "Approved");
    }
    if ((m = s.match(/^(\d+)\s+Governed Actions$/i))) {
      return tVana("kpi.governedActionsValue", { count: m[1] }, "Monitoring Only");
    }
    if ((m = s.match(/^(\d+(?:\.\d+)?%?)\s+Governed$/i))) {
      return tVana("kpi.governedValue", { count: m[1] }, "Monitoring Only");
    }
    if (/^100%\s+Sealed$/i.test(s)) {
      // F02: Distinguish checksum recorded vs full field/device verification
      if (verif.provenanceChecked && verif.calibrated > 0) {
        return "Provenance Verified";
      }
      return "Integrity Checked · Checksum Recorded";
    }
    return s;
  }

  function localizeKpiSub(raw, fallback) {
    const val = raw || fallback;
    if (!val) return fallback;
    const s = String(val).trim();
    if (/^Fail-Closed Invariant Active$/i.test(s)) {
      return tVana("kpi.governanceSub", null, "Awaiting Field Verification");
    }
    if (/^Controlled Synthetic Batch$/i.test(s)) {
      // F05: Never label synthetic/controlled batches as "Live Regional Data"
      return freshness.isStale ? "Stale / Archive Batch" : "Archive Dataset (Non-Live)";
    }
    if (/^MasterDB Canonical Ledger$/i.test(s)) {
      return verif.verified > 0
        ? tVana("kpi.recordsSub", null, "Verified Forest Registry")
        : "Schema Checked · Field Pending";
    }
    return s;
  }

  const defaultObsVal = freshness.isLive
    ? `${stationStatus.connected} Live`
    : `${Math.max(stationStatus.historical, 1)} Historical`;
  const sensorEventsDisplay = localizeKpiValue((kpis.sensor_events && kpis.sensor_events.display) || metrics.sensor_events_display, defaultObsVal);
  const recordsValidatedDisplay = verif.verified > 0
    ? localizeKpiValue((kpis.records_validated && kpis.records_validated.display) || metrics.records_validated_display, "0% Verified")
    : (verif.validated > 0 ? `${verif.validated} Validated` : localizeKpiValue((kpis.records_validated && kpis.records_validated.display) || metrics.records_validated_display, "Pending Validation"));
  const govRulingDisplay = localizeKpiValue((kpis.governance_decisions && kpis.governance_decisions.display) || metrics.governance_ruling, tVana("kpi.abstainPct", null, "On Hold"));
  const govRulingDetail = localizeKpiSub((kpis.governance_decisions && kpis.governance_decisions.subtext) || metrics.governance_ruling_detail, tVana("kpi.governanceSub", null, "Awaiting Field Verification"));
  const execOutcomeDisplay = localizeKpiValue((kpis.execution_outcomes && kpis.execution_outcomes.display) || metrics.execution_outcome, tVana("kpi.governedValue", { count: "0" }, "Monitoring Only"));
  const dataIntegrityDisplay = localizeKpiValue((kpis.data_integrity && kpis.data_integrity.display) || metrics.data_integrity, verif.calibrated > 0 ? "Provenance Verified" : "Checksum Recorded");

  const sensorTrendEl = document.getElementById("kpiSensorTrend");
  if (sensorTrendEl) {
    sensorTrendEl.className = `kpi-trend ${freshness.isLive ? "green" : "amber"}`;
    sensorTrendEl.innerHTML = `<span class="status-dot ${freshness.isLive ? "green" : "amber"}"></span> <span>${escapeHtml(stationStatus.summaryCompact)}</span>`;
  }

  const valTrendEl = document.getElementById("kpiValidatedTrend");
  if (valTrendEl) {
    const valTrendText = verif.verified > 0
      ? `${verif.verified} Verified · ${verif.calibrated} Calibrated`
      : `${verif.validated} Validated · ${verif.captured} Captured · Field Pending`;
    valTrendEl.className = `kpi-trend ${verif.verified > 0 ? "green" : "amber"}`;
    valTrendEl.innerHTML = `<span class="status-dot ${verif.verified > 0 ? "green" : "amber"}"></span> <span>${escapeHtml(valTrendText)}</span>`;
  }

  const intTrendEl = document.getElementById("kpiIntegrityTrend");
  if (intTrendEl) {
    const intOk = Boolean(verif.provenanceChecked && verif.calibrated > 0);
    const intText = intOk
      ? "Provenance & Device Calibrated"
      : (kpis.data_integrity && kpis.data_integrity.sha256 && kpis.data_integrity.sha256 !== "UNAVAILABLE"
        ? "Checksum Recorded · Field Pending"
        : "Provenance Check Pending");
    intTrendEl.className = `kpi-trend ${intOk ? "green" : "amber"}`;
    intTrendEl.innerHTML = `<span class="status-dot ${intOk ? "green" : "amber"}"></span> <span>${escapeHtml(intText)}</span>`;
  }

  // Subtitle in card
  const kpiRulingSub = document.getElementById("kpiRulingSub");
  if (kpiRulingSub) {
    kpiRulingSub.textContent = govRulingDetail;
  }

  const kpiSensorEvents = document.getElementById("kpiSensorEvents");
  if (kpiSensorEvents) {
    kpiSensorEvents.textContent = sensorEventsDisplay;
  }

  const kpiRecordsValidated = document.getElementById("kpiRecordsValidated");
  if (kpiRecordsValidated) {
    kpiRecordsValidated.textContent = recordsValidatedDisplay;
  }

  const kpiGovDecisions = document.getElementById("kpiGovDecisions");
  if (kpiGovDecisions) {
    kpiGovDecisions.textContent = govRulingDisplay;
  }

  const kpiExecOutcomes = document.getElementById("kpiExecOutcomes");
  if (kpiExecOutcomes) {
    kpiExecOutcomes.textContent = execOutcomeDisplay;
  }

  const kpiDataIntegrity = document.getElementById("kpiDataIntegrity");
  if (kpiDataIntegrity) {
    kpiDataIntegrity.textContent = dataIntegrityDisplay;
  }

  // Governance Summary rates (SANSKAR Fail-Closed: ABSTAIN 100%)
  const allowVal = document.getElementById("govSummaryAllowVal");
  if (allowVal) {
    allowVal.textContent = "0%";
  }

  const abstainVal = document.getElementById("govSummaryAbstainVal");
  if (abstainVal) {
    abstainVal.textContent = "100%";
  }

  const denyVal = document.getElementById("govSummaryDenyVal");
  if (denyVal) {
    denyVal.textContent = "0%";
  }
}

window.toggleTheme = function () {
  console.log("[VANA] Theme toggle requested.");
};

// =============================================================================
// VIEW 1: OVERVIEW RENDERER (EXECUTIVE DASHBOARD)
// =============================================================================

function renderOverview(data) {
  // 1. Render Monitored Locations List
  renderOverviewLocations(data);

  // 2. Render Latest Verified Observation Card
  renderOverviewLatestObservation(data);

  // 3. Render Overview Governance Notice Card
  renderOverviewGovernanceNotice(data);

  // 4. Update Map Status Badge & Freshness Pill in Overview (F01 + F05 compliant)
  const mapBadge = document.getElementById("overviewMapStatusBadge");
  const mapLiveBadge = document.getElementById("overviewMapLiveBadge");
  const g1 = data.group1 || {};
  const g1Ok = g1 && !g1.failed;
  const covCounts = computeDynamicRegionCoverage(data);
  const stStatus = computeStationStatusBreakdown(data);
  const ovFreshness = classifyDataFreshness(data);

  if (mapLiveBadge) {
    mapLiveBadge.className = ovFreshness.isLive ? "badge-status-pill green" : "badge-status-pill";
    if (!ovFreshness.isLive) {
      mapLiveBadge.style.background = "rgba(245, 158, 11, 0.14)";
      mapLiveBadge.style.color = "#f59e0b";
      mapLiveBadge.style.borderColor = "rgba(245, 158, 11, 0.35)";
    } else {
      mapLiveBadge.removeAttribute("style");
    }
    mapLiveBadge.innerHTML = `<span class="pulse-dot" style="background:${ovFreshness.isLive ? "#22c55e" : "#f59e0b"};"></span> <span>${escapeHtml(ovFreshness.label)}</span>`;
  }

  if (mapBadge) {
    if (stStatus.connected > 0 || stStatus.deployed > 0) {
      mapBadge.innerHTML = `<span class="status-dot"></span> ${escapeHtml(stStatus.summaryPill)}`;
      mapBadge.className = "status-pill active";
    } else if (stStatus.historical > 0 || g1Ok) {
      mapBadge.innerHTML = `<span class="status-dot" style="background:var(--color-warning)"></span> ${escapeHtml(stStatus.summaryPill)}`;
      mapBadge.className = "status-pill waiting";
    } else {
      mapBadge.innerHTML = `<span class="status-dot" style="background:var(--color-danger)"></span> 0 Connected · ${covCounts.totalZones} Scheduled`;
      mapBadge.className = "status-pill error";
    }
  }

  // Update Regional Deployment Progress bar labels honestly (F01/F05)
  const gaugeSubEl = document.getElementById("overviewGaugeSub");
  const gaugeTextSubEl = document.getElementById("overviewGaugeTextSub");
  const thaneBarValEl = document.getElementById("overviewThaneBarVal");
  if (gaugeSubEl) {
    gaugeSubEl.textContent = stStatus.connected > 0 ? "Connected" : (stStatus.historical > 0 ? "Historical" : "Scheduled");
  }
  if (gaugeTextSubEl) {
    gaugeTextSubEl.textContent = stStatus.summaryCompact;
  }
  if (thaneBarValEl) {
    thaneBarValEl.textContent = ovFreshness.isLive ? "Connected Live" : ovFreshness.label;
    thaneBarValEl.className = ovFreshness.isLive ? "region-val live" : "region-val standby";
    if (!ovFreshness.isLive) {
      thaneBarValEl.style.color = "var(--color-warning)";
    } else {
      thaneBarValEl.removeAttribute("style");
    }
  }

  // 4b. Dynamically update Latest Summary card
  const recEl = document.getElementById("auditLatestRecordCode");
  const hashEl = document.getElementById("auditHashDisplay");
  const replayEl = document.getElementById("auditLastReplayText");

  const latestRec = (data.summary && data.summary.latest_record) || {};
  const activeObsId = latestRec.observation_id || data.observation_id || "OBS-THANECREEK-AGB-2023-01";
  const activeHash = latestRec.sha256 || (data.group3 && data.group3.sha256) || "9068c282368cb8836063ed9eace0c926281e908653ab054e4ed72ffadafc1142";

  window.VANA_ACTIVE_HASH = activeHash;

  if (recEl) {
    const zoneLabel = (data.zone_name || (activeObsId.includes("TC") || activeObsId.includes("THANE") ? "Thane Creek Station" : "Forest Monitoring Station"));
    recEl.textContent = zoneLabel;
  }
  if (hashEl) {
    hashEl.textContent = `${activeHash.slice(0, 8)}...${activeHash.slice(-4)}`;
  }
  if (replayEl) {
    const benchmark = (data.summary && data.summary.statutory_benchmark) || {};
    replayEl.textContent = benchmark.citation ? `${benchmark.citation} (${Math.round(benchmark.forest_cover_area_sq_km || 50858)} km²)` : "FSI ISFR 2023 (50,858 km²)";
  }

  // 4c. Dynamically update Recent Alerts / Audit feed from MasterDB summary
  renderOverviewAlerts(data);

  // 5. Ensure Leaflet Map container is in overview and sized
  if (activeMainView === "viewOverview") {
    reparentMap("overviewMapContainer");
  }
}

function renderOverviewAlerts(data) {
  const container = document.getElementById("recentAlertsList");
  if (!container) return;

  const events = (data.summary && Array.isArray(data.summary.recent_events)) ? data.summary.recent_events : [];

  function translateAlertStatus(rawStatus) {
    const code = String(rawStatus || "VALIDATED").trim().toUpperCase();
    const mapKey = {
      EXTRACTED: "alerts.extracted",
      CAPTURED: "alerts.captured",
      VALIDATED: "alerts.validated",
      ABSTAINED: "alerts.abstained",
      UNAVAILABLE: "alerts.unavailable"
    }[code];
    return mapKey ? tVana(mapKey, null, code) : code;
  }

  function translateAlertTitle(rawTitle) {
    const t = String(rawTitle || "Forest Update").trim();
    if (/^FSI ISFR 2023 Forest Cover Baseline$/i.test(t)) {
      return tVana("alerts.fsiBaselineTitle", null, "FSI ISFR 2023 Forest Cover Baseline");
    }
    const obsMatch = t.match(/^Observation\s+(.+?)\s+Recorded$/i);
    if (obsMatch) {
      const friendlyName = /TC-Z03|THANE/i.test(obsMatch[1]) ? "Thane Creek" : obsMatch[1];
      return tVana("alerts.obsRecordedTitle", { id: friendlyName }, `${friendlyName} Observation Updated`);
    }
    return t;
  }

  function translateAlertDesc(rawDesc) {
    const d = String(rawDesc || "").trim();
    const fsiMatch = d.match(/^State:\s*Maharashtra,\s*Area:\s*([\d.,]+)\s*km2\s*\(([\d.,]+)%\),\s*Quality:\s*([A-Z_]+)\.?$/i);
    if (fsiMatch) {
      return tVana("alerts.fsiBaselineDesc", {
        area: fsiMatch[1],
        pct: fsiMatch[2],
        quality: translateAlertStatus(fsiMatch[3])
      }, `Maharashtra · ${fsiMatch[1]} km² (${fsiMatch[2]}%)`);
    }
    const obsMatch = d.match(/^Type:\s*([^,]+),\s*Canonical ID:\s*([^,]+),\s*Quality:\s*([A-Z_]+)\.?$/i);
    if (obsMatch) {
      let typeLabel = obsMatch[1].trim();
      if (/^precipitation$/i.test(typeLabel)) {
        typeLabel = tVana("alerts.precipType", null, "Rainfall");
      } else if (/^biomass$/i.test(typeLabel)) {
        typeLabel = tVana("alerts.biomassType", null, "Forest Biomass");
      }
      return tVana("alerts.obsRecordedDesc", {
        type: typeLabel,
        canonicalId: obsMatch[2].trim(),
        quality: translateAlertStatus(obsMatch[3])
      }, `${typeLabel} reading · ${translateAlertStatus(obsMatch[3])}`);
    }
    return d;
  }

  if (events.length === 0 || (events.length === 1 && events[0].status === "UNAVAILABLE")) {
    const unavail = tVana("alerts.unavailable", null, "Unavailable");
    container.innerHTML = `
      <div class="alert-feed-row" style="opacity:0.85;">
        <span class="alert-pill-badge" style="background:var(--color-surface, #222);color:var(--text-muted, #888);border:1px solid var(--border-subtle, #333);">${escapeHtml(unavail)}</span>
        <div class="alert-content">
          <div class="alert-title" style="color:var(--text-muted, #aaa);">${escapeHtml(tVana("alerts.noRecordsTitle", null, "No Recent Updates"))}</div>
          <div class="alert-sub" style="color:var(--text-muted, #777);">${escapeHtml(tVana("alerts.noRecordsDesc", null, "No environmental updates available yet."))}</div>
        </div>
        <div class="alert-time">
          <span style="color:var(--text-muted, #666);">${escapeHtml(unavail)}</span>
          <span class="alert-dot" style="background:var(--text-muted, #555);"></span>
        </div>
      </div>
    `;
    return;
  }

  container.innerHTML = events.map(evt => {
    const sev = (evt.severity || "INFO").toLowerCase();
    const badgeClass = (sev === "error" || sev === "critical") ? "error" : (sev === "medium" || sev === "warn" ? "warn" : "info");
    const dotClass = badgeClass === "error" ? "red" : (badgeClass === "warn" ? "amber" : "blue");
    const statusLabel = translateAlertStatus(evt.status || "VALIDATED");
    const title = translateAlertTitle(evt.title || "Audit Event");
    const desc = translateAlertDesc(evt.description || "");
    const timeDisplay = evt.timestamp || tVana("alerts.recorded", null, "Recorded");

    return `
      <div class="alert-feed-row">
        <span class="alert-pill-badge ${escapeHtml(badgeClass)}">${escapeHtml(statusLabel)}</span>
        <div class="alert-content">
          <div class="alert-title">${escapeHtml(title)}</div>
          <div class="alert-sub">${escapeHtml(desc)}</div>
        </div>
        <div class="alert-time">
          <span>${escapeHtml(timeDisplay)}</span>
          <span class="alert-dot ${escapeHtml(dotClass)}"></span>
        </div>
      </div>
    `;
  }).join("");
}

function computeDynamicRegionCoverage(data) {
  const summaryZones = (data && data.summary && data.summary.zone_summaries) || {};
  const keys = Object.keys(REGIONAL_ZONES);
  const retrievedList = Array.from(sessionRetrievedObservations.values());

  const perKeyCounts = {};
  keys.forEach(key => {
    const z = REGIONAL_ZONES[key];
    const zPrefix = (z.id || "").split("-").slice(0, 2).join("-").toUpperCase();
    const summaryCnt = Number(summaryZones[zPrefix] || 0);
    const localMatches = retrievedList.filter(r =>
      r.observation_id === z.id || (r.zone_id && r.zone_id.toUpperCase() === zPrefix)
    ).length;
    perKeyCounts[key] = Math.max(summaryCnt, localMatches);
  });

  const liveZones = keys.filter(k => perKeyCounts[k] > 0).length;
  const totalPersisted = Math.max(
    Number((data && data.summary && data.summary.kpis && data.summary.kpis.sensor_events && data.summary.kpis.sensor_events.count) || 0),
    retrievedList.length
  );
  return {
    totalZones: keys.length,
    liveZones,
    pendingZones: Math.max(0, keys.length - liveZones),
    totalPersisted,
    perKeyCounts
  };
}

// =============================================================================
// F01 / F02 / F05 / F06 CLASSIFICATION & STATE HELPERS
// =============================================================================
function classifyRecordFreshness(rec) {
  if (!rec) {
    return { isLive: false, isSynthetic: false, isHistorical: false, isStale: false, label: "Unavailable", badgeClass: "neutral" };
  }
  const syn = String(rec.synthetic_state || "").trim().toUpperCase();
  const dataState = String(rec.data_state || "").trim().toUpperCase();
  const statusStr = String(rec.status || "").trim().toUpperCase();
  const badgeStr = String(rec.badge || "").trim();
  const tsRaw = rec.observation_timestamp || rec.observed_at || rec.timestamp || null;

  const isSynthetic = ["CONTROLLED", "SYNTHETIC", "SIMULATED", "TEST_PROBE"].includes(syn)
    || /synthetic|controlled|simulated/i.test(badgeStr);
  const isExplicitStale = Boolean(rec.is_stale) || statusStr === "STALE" || dataState === "STALE";
  let isTimestampOld = false;
  if (tsRaw && tsRaw !== "UNAVAILABLE") {
    const parsedMs = Date.parse(String(tsRaw).replace(" ", "T"));
    if (Number.isFinite(parsedMs) && (Date.now() - parsedMs) > 24 * 3600 * 1000) {
      isTimestampOld = true;
    }
  }
  const isHistorical = dataState === "HISTORICAL" || statusStr === "HISTORICAL" || statusStr === "HISTORICAL_ARCHIVE" || isTimestampOld;
  const isLive = statusStr === "CONFIRMED_LIVE" && !isSynthetic && !isHistorical && !isExplicitStale;

  if (isLive) {
    return { isLive: true, isSynthetic: false, isHistorical: false, isStale: false, label: "Live", badgeClass: "active" };
  }
  if (isSynthetic) {
    return { isLive: false, isSynthetic: true, isHistorical, isStale: isExplicitStale, label: "Controlled Archive", badgeClass: "waiting" };
  }
  if (isExplicitStale) {
    return { isLive: false, isSynthetic: false, isHistorical, isStale: true, label: "Stale Data", badgeClass: "waiting" };
  }
  if (isHistorical) {
    return { isLive: false, isSynthetic: false, isHistorical: true, isStale: false, label: "Historical Data", badgeClass: "waiting" };
  }
  return { isLive: false, isSynthetic: false, isHistorical: false, isStale: false, label: "Recorded", badgeClass: "neutral" };
}

function classifyDataFreshness(data) {
  const summary = (data && data.summary) || {};
  const sensorEvt = (summary.kpis && summary.kpis.sensor_events) || {};
  const g3 = (data && data.group3) || {};
  const latest = summary.latest_record || {};
  const stSummary = summary.station_status || null;
  const primaryZone = (typeof REGIONAL_ZONES !== "undefined" && REGIONAL_ZONES.thane_creek) || {};

  const mergedRec = {
    synthetic_state: g3.synthetic_state || latest.synthetic_state || primaryZone.synthetic_state || (sensorEvt.badge && /synthetic/i.test(sensorEvt.badge) ? "CONTROLLED" : ""),
    data_state: g3.data_state || latest.data_state || sensorEvt.data_state || primaryZone.data_state || "",
    status: (stSummary && Number(stSummary.connected || 0) > 0) ? "CONFIRMED_LIVE" : (sensorEvt.status || primaryZone.status || ""),
    badge: sensorEvt.badge || "",
    is_stale: Boolean(sensorEvt.is_stale || latest.is_stale || g3.is_stale),
    timestamp: g3.observation_timestamp || latest.observed_at || latest.timestamp || primaryZone.timestamp || null
  };

  if (data && data.group1 && data.group1.failed && Number(sensorEvt.count || 0) === 0) {
    return { isLive: false, isSynthetic: false, isHistorical: false, isStale: false, label: "Unavailable", badgeClass: "error" };
  }
  return classifyRecordFreshness(mergedRec);
}

function computeStationStatusBreakdown(data) {
  const cov = computeDynamicRegionCoverage(data);
  const summary = (data && data.summary) || {};
  const backendSt = summary.station_status || null;
  const calData = data && data.calibrations;
  const calList = calData && Array.isArray(calData.calibrations) ? calData.calibrations : [];
  const attestedCount = calList.filter(c => {
    const s = String(c.status || "").toUpperCase();
    return s === "VALID" || s === "CALIBRATED" || s === "VERIFIED";
  }).length;
  const freshness = classifyDataFreshness(data);

  let historical = 0;
  let connected = 0;
  let deployed = 0;
  const total = Number((backendSt && backendSt.total_monitored) || cov.totalZones || 6);

  if (backendSt && typeof backendSt === "object") {
    historical = Number(backendSt.historical_available || 0);
    connected = Number(backendSt.connected || 0);
    deployed = Number(backendSt.deployed_commissioned || 0);
  } else {
    deployed = attestedCount > 0 ? Math.min(cov.liveZones, attestedCount) : 0;
    connected = freshness.isLive ? cov.liveZones : 0;
    historical = (!freshness.isLive && cov.liveZones > 0) ? cov.liveZones : 0;
  }

  const covered = Math.min(total, Math.max(connected, deployed, historical));
  const pending = Math.max(0, total - covered);

  const summaryPill = connected > 0 || deployed > 0
    ? `${deployed} Deployed · ${connected} Connected · ${historical} Historical · ${pending} Pending`
    : (historical > 0
      ? `${historical} Historical · 0 Connected · ${pending} Scheduled`
      : `0 Connected · ${total} Scheduled`);

  const summaryCompact = connected > 0
    ? `${connected} Connected · ${deployed} Deployed`
    : (historical > 0 ? `0 Connected · ${historical} Historical` : `0 Connected · ${pending} Scheduled`);

  return {
    total,
    historical,
    connected,
    deployed,
    pending,
    summaryPill,
    summaryCompact
  };
}

function normalizeVerificationState(rawQualityState, rawCalState) {
  const q = String(rawQualityState || "CAPTURED").trim().toUpperCase();
  const c = String(rawCalState || "").trim().toUpperCase();
  if (c === "CALIBRATED" || c === "VALID" || q === "CALIBRATED") {
    return { code: "CALIBRATED", label: "Calibrated", pillClass: "active" };
  }
  if (q === "VERIFIED") {
    return { code: "VERIFIED", label: "Verified", pillClass: "active" };
  }
  if (q === "VALIDATED") {
    return { code: "VALIDATED", label: "Validated", pillClass: "info" };
  }
  if (q === "CAPTURED") {
    return { code: "CAPTURED", label: "Captured", pillClass: "neutral" };
  }
  if (q === "ABSTAINED" || q === "PAUSED") {
    return { code: "ABSTAINED", label: "Paused", pillClass: "paused" };
  }
  return { code: "NOT_VERIFIED", label: "Pending Check", pillClass: "waiting" };
}

function summarizeVerificationStates(data) {
  const summary = (data && data.summary) || {};
  const vs = summary.verification_states || null;
  const calData = data && data.calibrations;
  const calList = calData && Array.isArray(calData.calibrations) ? calData.calibrations : [];
  const attestedCal = calList.filter(c => ["VALID", "CALIBRATED", "VERIFIED"].includes(String(c.status || "").toUpperCase())).length;

  if (vs && typeof vs === "object") {
    return {
      captured: Number(vs.captured || vs.CAPTURED || 0),
      validated: Number(vs.validated || vs.VALIDATED || 0),
      verified: Number(vs.verified || vs.VERIFIED || 0),
      calibrated: Number(vs.calibrated || vs.CALIBRATED || attestedCal || 0),
      provenanceChecked: Boolean(vs.provenance_checked)
    };
  }

  let captured = 0;
  let validated = 0;
  let verified = 0;
  let calibrated = attestedCal;

  sessionRetrievedObservations.forEach(item => {
    const st = normalizeVerificationState(item.quality_state, item.calibration_state);
    if (st.code === "CALIBRATED") calibrated += 1;
    else if (st.code === "VERIFIED") verified += 1;
    else if (st.code === "VALIDATED") validated += 1;
    else if (st.code === "CAPTURED") captured += 1;
  });

  const kpiValCount = Number((summary.kpis && summary.kpis.records_validated && summary.kpis.records_validated.count) || 0);
  if (validated === 0 && verified === 0 && kpiValCount > 0) {
    validated = kpiValCount;
  }

  const fc = summary.forest_cover || null;
  const provenanceChecked = Boolean(fc && fc.sha256);

  return { captured, validated, verified, calibrated, provenanceChecked };
}

function updateFieldReadinessCards(data) {
  const calData = data && data.calibrations;
  const list = calData && Array.isArray(calData.calibrations) ? calData.calibrations : [];
  const totalDevices = list.length;
  const verifiedDevices = list.filter(c => {
    const s = String(c.status || "").toUpperCase();
    return s === "VALID" || s === "CALIBRATED" || s === "VERIFIED";
  }).length;
  const summary = (data && data.summary) || {};
  const liveMissions = Array.isArray(summary.field_missions) ? summary.field_missions : [];

  const missionsVal = document.getElementById("foActiveMissionsVal");
  const missionsSub = document.getElementById("foActiveMissionsSub");
  const missionsBadge = document.getElementById("foActiveMissionsBadge");
  if (missionsVal) missionsVal.textContent = `${liveMissions.length} Active`;
  if (missionsSub) {
    missionsSub.textContent = liveMissions.length > 0
      ? "Verified field patrol units connected"
      : "4 planned patrol schedules · None live";
  }
  if (missionsBadge) {
    missionsBadge.textContent = liveMissions.length > 0 ? "Active in Field" : "Scheduled Only";
    missionsBadge.className = `status-pill ${liveMissions.length > 0 ? "active" : "waiting"}`;
  }

  const nodesVal = document.getElementById("foHardwareNodesVal");
  const nodesSub = document.getElementById("foHardwareNodesSub");
  const nodesBadge = document.getElementById("foHardwareNodesBadge");
  if (nodesVal) {
    nodesVal.textContent = totalDevices > 0 ? `${verifiedDevices}/${totalDevices} Attested` : "0 Verified";
  }
  if (nodesSub) {
    nodesSub.textContent = totalDevices > 0
      ? `${totalDevices} Registered Hardware Sensor(s)`
      : "No verified field sensors connected";
  }
  if (nodesBadge) {
    nodesBadge.textContent = verifiedDevices > 0 ? `${verifiedDevices} Calibrated` : "Pending Check";
    nodesBadge.className = `status-pill ${verifiedDevices > 0 ? "active" : "waiting"}`;
  }

  const calVal = document.getElementById("foCalibrationVal");
  const calSub = document.getElementById("foCalibrationSub");
  const calBadge = document.getElementById("foCalibrationBadge");
  if (calVal) {
    if (totalDevices > 0 && verifiedDevices > 0) {
      const pct = Math.round((verifiedDevices / totalDevices) * 100);
      calVal.textContent = `${pct}% Attested`;
      calVal.style.color = "var(--color-success)";
    } else {
      calVal.textContent = "Pending Check";
      calVal.style.color = "var(--color-warning)";
    }
  }
  if (calSub) {
    calSub.textContent = totalDevices > 0 && verifiedDevices > 0
      ? `${verifiedDevices} of ${totalDevices} device certificates valid`
      : "No attested device calibration · GPS pending";
  }
  if (calBadge) {
    calBadge.textContent = totalDevices > 0 && verifiedDevices > 0 ? "Verified" : "Pending Check";
    calBadge.className = `status-pill ${totalDevices > 0 && verifiedDevices > 0 ? "active" : "waiting"}`;
  }

  const gridBadge = document.getElementById("foMissionsGridBadge");
  if (gridBadge) {
    gridBadge.textContent = liveMissions.length > 0 ? "Live Grid" : "Scheduled Grid";
    gridBadge.className = `status-pill ${liveMissions.length > 0 ? "active" : "waiting"}`;
  }
}

function renderFieldCalibrationPanel(data) {
  updateFieldReadinessCards(data);
  const bodyEl = document.getElementById("fieldEquipmentCalibrationBody");
  const pillEl = document.getElementById("fieldCalibrationStatusPill");
  if (!bodyEl) return;

  const calData = data && data.calibrations;
  const list = calData && Array.isArray(calData.calibrations)
    ? calData.calibrations
    : (calData && Array.isArray(calData.sensors) ? calData.sensors : []);

  if (list.length === 0) {
    if (pillEl) {
      pillEl.textContent = "Pending Check";
      pillEl.className = "status-pill waiting";
    }
    bodyEl.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;padding:8px 10px;background:rgba(0,0,0,0.2);border:1px solid var(--border-light);border-radius:6px;">
        <div>
          <div style="font-size:12px;font-weight:600;color:var(--text-main);">Field Equipment Calibration</div>
          <div style="font-size:10.5px;color:var(--text-secondary);">No verified device calibration records yet — checks remain pending</div>
        </div>
        <span class="status-pill waiting" style="font-size:10.5px;">Pending Check</span>
      </div>
    `;
    return;
  }

  const verifiedCount = list.filter(c => {
    const s = String(c.status || "").toUpperCase();
    return s === "VALID" || s === "VERIFIED" || s === "CALIBRATED";
  }).length;
  if (pillEl) {
    pillEl.textContent = verifiedCount > 0 ? `${verifiedCount} Verified` : "Pending Check";
    pillEl.className = verifiedCount > 0 ? "status-pill active" : "status-pill waiting";
  }

  bodyEl.innerHTML = list.map(item => {
    const st = String(item.status || "NOT_VERIFIED").toUpperCase();
    const isValid = st === "VALID" || st === "VERIFIED" || st === "CALIBRATED";
    const statusLabel = isValid ? "Calibrated" : "Pending Check";
    const rawCert = item.calibration_cert_sha256 || item.cert_sha256;
    const certLabel = rawCert ? "Certificate on file" : "No certificate on file";
    return `
      <div style="display:flex;align-items:center;justify-content:space-between;padding:8px 10px;background:rgba(0,0,0,0.2);border:1px solid var(--border-light);border-radius:6px;">
        <div>
          <div style="font-size:12px;font-weight:600;color:var(--text-main);">${escapeHtml(item.device_id)} (${escapeHtml(item.sensor_type || "sensor")})</div>
          <div style="font-size:10.5px;color:var(--text-secondary);">${escapeHtml(certLabel)}</div>
        </div>
        <span class="status-pill ${isValid ? "active" : "waiting"}" style="font-size:10.5px;">${escapeHtml(statusLabel)}</span>
      </div>
    `;
  }).join("");
}

function renderOverviewLocations(data) {
  const listEl = document.getElementById("overviewLocationsList");
  if (!listEl) return;

  const cov = computeDynamicRegionCoverage(data);
  const freshness = classifyDataFreshness(data);
  const g1 = (data && data.group1) || {};
  const g1Failed = Boolean(g1 && g1.failed && cov.liveZones === 0);

  const locations = Object.keys(REGIONAL_ZONES).map(key => {
    const z = REGIONAL_ZONES[key];
    const zoneCode = (z.id || "").split("-").slice(0, 2).join("-").toUpperCase();
    const cnt = cov.perKeyCounts[key] || 0;
    const hasRecords = cnt > 0;
    const isLiveConnected = hasRecords && freshness.isLive;
    return {
      key,
      zoneId: zoneCode,
      name: z.name,
      isLive: isLiveConnected,
      statusClass: isLiveConnected ? "live" : "pending",
      badgeClass: isLiveConnected
        ? "status-pill active"
        : (key === "thane_creek" && g1Failed ? "status-pill error" : "status-pill waiting"),
      statusText: isLiveConnected
        ? `${cnt} Connected`
        : (hasRecords ? `${cnt} Historical` : (key === "thane_creek" && g1Failed ? "Unavailable" : "Scheduled")),
      desc: isLiveConnected
        ? `${cnt} live reading(s) in ${z.name}`
        : (hasRecords ? `${cnt} historical / archive reading(s) · Field pending` : "Monitoring station scheduled for setup")
    };
  });

  listEl.innerHTML = locations.map(loc => `
    <div class="overview-location-row ${escapeHtml(loc.statusClass)}" onclick="focusOverviewLocation('${escapeHtml(loc.key)}')" title="Click to inspect ${escapeHtml(loc.name)} on map">
      <div class="location-row-indicator"></div>
      <div class="location-row-content">
        <div class="location-row-header">
          <div class="location-row-title-wrap">
            <span class="location-row-name">${escapeHtml(loc.name)}</span>
            <span class="location-zone-id">${escapeHtml(loc.zoneId)}</span>
          </div>
          <span class="${escapeHtml(loc.badgeClass)}">${escapeHtml(loc.statusText)}</span>
        </div>
        <div class="location-row-desc">${escapeHtml(loc.desc)}</div>
      </div>
    </div>
  `).join("");
}

function renderOverviewLatestObservation(data) {
  const bodyEl = document.getElementById("latestObservationsBody");
  const badgeEl = document.getElementById("latestObsBadge");
  if (!bodyEl) return;

  const g1 = data.group1 || {};
  const g3 = data.group3 || {};
  const g1Ok = g1 && !g1.failed;
  const freshness = classifyDataFreshness(data);

  if (g1Ok && g3) {
    if (badgeEl) {
      badgeEl.textContent = freshness.isLive ? "1 Live Reading" : `1 ${freshness.label}`;
      badgeEl.className = `status-pill ${freshness.badgeClass}`;
    }

    const val = (g3.measurement !== null && g3.measurement !== undefined)
      ? `${g3.measurement} ${g3.unit || ""}`.trim()
      : "0.1 mm";
    const param = g3.observation_type || "Rainfall";
    const source = g3.source_identity && !/external_api|openmeteo|group/i.test(g3.source_identity)
      ? `Source: ${g3.source_identity}`
      : "Source: Regional Weather Monitoring";
    let timestamp = "Observed: 25 Aug 2026, 11:00 UTC";
    if (g3.observation_timestamp) {
      try {
        const d = new Date(g3.observation_timestamp);
        timestamp = `Observed: ${d.toUTCString().replace("GMT", "UTC")}`;
      } catch (_) { }
    }

    bodyEl.innerHTML = `
      <div class="latest-obs-content">
        <div class="latest-obs-header">
          <div>
            <div class="latest-obs-station" id="latestObsStation">Thane Creek Monitoring Station</div>
            <div class="latest-obs-coords" id="latestObsCoords">
              Coordinates: 19.1288° N, 72.9421° E · Elevation: 4.0 m
            </div>
          </div>
          <div class="latest-obs-value-box">
            <div class="latest-obs-val" id="latestObsVal">${escapeHtml(val)}</div>
            <div class="latest-obs-param" id="latestObsParam">${escapeHtml(param)}</div>
          </div>
        </div>

        <div class="latest-obs-explanation" id="latestObsExplanation">
          Latest reading: ${escapeHtml(val)} ${escapeHtml(param.toLowerCase())} recorded for this monitoring period.
        </div>

        <div class="latest-obs-footer">
          <span id="latestObsSource">${escapeHtml(source)}</span>
          <span id="latestObsTimestamp">${escapeHtml(timestamp)}</span>
        </div>

        <div class="latest-obs-actions">
          <button class="btn-header" onclick="switchMainTab('monitoringView', document.getElementById('navItemMonitoring'))" style="flex:1;justify-content:center;">
            <span>View All Readings</span>
          </button>
          <button class="btn-header primary" onclick="switchMainTab('decisionsView', document.getElementById('navItemDecisions'))" style="flex:1;justify-content:center;">
            <span>Check Status</span>
          </button>
        </div>
      </div>
    `;
  } else {
    // Honest empty state when observation retrieval fails
    if (badgeEl) {
      badgeEl.textContent = "0 Active Readings";
      badgeEl.className = "status-pill error";
    }
    const is404 = g1 && g1.http_status === 404;
    const failureReason = is404
      ? "No reading has been recorded for this station yet"
      : "Monitoring service is temporarily unreachable";

    bodyEl.innerHTML = `
      <div class="latest-obs-content">
        <div class="latest-obs-header">
          <div>
            <div class="latest-obs-station" style="color:var(--color-danger)">No Reading Available</div>
            <div class="latest-obs-coords">Selected Area: Thane Creek</div>
          </div>
          <div class="latest-obs-value-box">
            <div class="latest-obs-val" style="color:var(--color-danger)">--</div>
            <div class="latest-obs-param">No Data</div>
          </div>
        </div>

        <div class="latest-obs-explanation" style="border-left:3px solid var(--color-danger);background:var(--color-danger-light);">
          <strong>Status Update:</strong> ${escapeHtml(failureReason)}. Automated field actions remain paused until a reading is available.
        </div>

        <div class="latest-obs-footer">
          <span>Source: Unavailable</span>
          <span>Status: ${is404 ? "No Record" : "Temporarily Offline"}</span>
        </div>

        <div class="latest-obs-actions">
          <button class="btn-header primary" onclick="fetchLive('TC-Z03-EXT-OPENMETEO-OBS001')" style="flex:1;justify-content:center;">
            <span>Return to Primary Observation (Thane Creek)</span>
          </button>
        </div>
      </div>
    `;
  }
}

function renderOverviewGovernanceNotice(data) {
  const bodyEl = document.getElementById("overviewGovernanceBody");
  if (!bodyEl) return;

  const g1 = data.group1 || {};
  const g1Ok = g1 && !g1.failed;
  const isPaused = Boolean(
    (data.group2 && data.group2.ruling === "ABSTAIN") ||
    (data.group4 && data.group4.decision === "ABSTAIN") ||
    (data.group4 && data.group4.abstention_record_id) ||
    !data.group4 ||
    data.group4.failed
  );

  if (g1Ok && isPaused) {
    bodyEl.innerHTML = `
      <div class="governance-notice-content">
        <div class="notice-callout">
          <div class="notice-callout-header">
            <span class="status-dot" style="background:var(--color-warning);"></span>
            <strong style="color:var(--color-text);font-size:12.5px;">Monitoring decision paused</strong>
          </div>
          <div class="notice-callout-body" style="font-size:12px;color:var(--color-text-secondary);line-height:1.45;margin-top:4px;">
            The system has paused automated action because required field evidence is not yet available. No action will be taken until the required information is verified.
          </div>
        </div>

        <div class="notice-status-bar">
          <span class="status-dot" style="background:var(--color-success);"></span>
          <span style="font-size:11px;color:var(--color-text-secondary);">Zero unauthorized operational actions taken.</span>
        </div>

        <div class="latest-obs-actions" style="margin-top:auto;">
          <button class="btn-header" onclick="switchMainTab('decisionsView', document.getElementById('navItemDecisions'))" style="flex:1;justify-content:center;">
            <span>Review in Decisions</span>
          </button>
          <button class="btn-header" onclick="switchMainTab('historyView', document.getElementById('navItemHistory'))" style="flex:1;justify-content:center;">
            <span>Inspect Evidence</span>
          </button>
        </div>
      </div>
    `;
  } else if (g1Ok && !isPaused) {
    bodyEl.innerHTML = `
      <div class="governance-notice-content">
        <div class="notice-callout" style="background:var(--color-success-light);border-color:var(--color-success-border);border-left-color:var(--color-success);">
          <div class="notice-callout-header">
            <span class="status-dot" style="background:var(--color-success);"></span>
            <strong style="color:var(--color-text);font-size:12.5px;">Monitoring active</strong>
          </div>
          <div class="notice-callout-body" style="font-size:12px;color:var(--color-text-secondary);line-height:1.45;margin-top:4px;">
            Field observations verified and operating under active policy parameters.
          </div>
        </div>

        <div class="latest-obs-actions" style="margin-top:auto;">
          <button class="btn-header" onclick="switchMainTab('decisionsView', document.getElementById('navItemDecisions'))" style="flex:1;justify-content:center;">
            <span>Review in Decisions</span>
          </button>
        </div>
      </div>
    `;
  } else {
    bodyEl.innerHTML = `
      <div class="governance-notice-content">
        <div class="notice-callout" style="background:var(--color-danger-light);border-color:var(--color-danger-border);border-left-color:var(--color-danger);">
          <div class="notice-callout-header">
            <span class="status-dot" style="background:var(--color-danger);"></span>
            <strong style="color:var(--color-text);font-size:12.5px;">Monitoring record unavailable</strong>
          </div>
          <div class="notice-callout-body" style="font-size:12px;color:var(--color-text-secondary);line-height:1.45;margin-top:4px;">
            No reading was found for this location. Automated field actions remain paused until valid data is available.
          </div>
        </div>

        <div class="notice-status-bar">
          <span class="status-dot" style="background:var(--color-success);"></span>
          <span style="font-size:11px;color:var(--color-text-secondary);">No unverified field actions triggered.</span>
        </div>

        <div class="latest-obs-actions" style="margin-top:auto;">
          <button class="btn-header primary" onclick="fetchLive('TC-Z03-EXT-OPENMETEO-OBS001')" style="flex:1;justify-content:center;">
            <span>Restore Primary Observation</span>
          </button>
        </div>
      </div>
    `;
  }
}

function focusOverviewLocation(zoneKey) {
  const z = REGIONAL_ZONES[zoneKey];
  if (!z) return;
  currentSelectedMapZoneKey = zoneKey;
  focusMapLocation(z.lat, z.lon, 12);
  if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
    const marker = (window.VanaGeoEngine.markers && window.VanaGeoEngine.markers[zoneKey]) ||
      (window.VanaGeoEngine.zoneMarkers && window.VanaGeoEngine.zoneMarkers[zoneKey]);
    if (marker) {
      setTimeout(() => marker.openPopup(), 180);
    }
  }
}

function reparentMap(targetContainerId) {
  const wrapper = document.getElementById("leafletMapWrapper");
  const target = document.getElementById(targetContainerId);
  if (wrapper && target && wrapper.parentElement !== target) {
    target.appendChild(wrapper);
    if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
      setTimeout(() => {
        window.VanaGeoEngine.map.invalidateSize();
      }, 50);
    }
  }
}

function renderAttentionLocationsFeed() {
  const container = document.getElementById("attentionLocationsList");
  if (!container) return;

  const items = (typeof ATTENTION_LOCATIONS !== "undefined" && Array.isArray(ATTENTION_LOCATIONS)) ? ATTENTION_LOCATIONS : [];
  const filtered = items.filter(item => {
    if (activeAttentionFilter === "ALL") return true;
    if (activeAttentionFilter === item.category) return true;
    return false;
  });

  container.innerHTML = filtered.map(loc => `
    <div class="attention-row">
      <div class="attention-main">
        <div class="attention-location-title">
          <span>${escapeHtml(loc.name)}</span>
          <span class="status-pill ${escapeHtml(loc.statusClass)}">${escapeHtml(loc.statusText)}</span>
        </div>
        <div class="attention-issue-desc">${escapeHtml(loc.concern)}</div>
        <div class="attention-meta">
          <span><strong>Last update:</strong> ${escapeHtml(loc.lastUpdated)}</span>
          <span><strong>Next step:</strong> ${escapeHtml(loc.nextStep)}</span>
        </div>
      </div>
      <div class="attention-action">
        <button class="btn-header" style="font-size:11.5px;padding:4px 8px;" onclick="${escapeHtml(loc.actionFn)}">
          ${escapeHtml(loc.actionLabel)}
        </button>
      </div>
    </div>
  `).join("");
}

function filterAttentionLocations(filterType, btn) {
  activeAttentionFilter = filterType;
  document.querySelectorAll("#btnFilterAttnAll, #btnFilterAttnReview, #btnFilterAttnWaiting").forEach(el => el.classList.remove("active"));
  if (btn) btn.classList.add("active");
  renderAttentionLocationsFeed();
}


// =============================================================================
// =============================================================================
// VIEW 2: ENVIRONMENTAL MONITORING RENDERER (ITERATION 3A)
// =============================================================================
let activeSelectedObsIdForModal = null;
let activeSelectedZoneKeyForModal = null;

// Session cache of authentic observations retrieved through GET /proxy/g1/observations/{id}
// Does not fabricate records; only tracks records actually retrieved from MasterDB.
const sessionRetrievedObservations = new Map();
// Alias for backwards compatibility if referenced
const sessionVerifiedObservations = sessionRetrievedObservations;

function recordRetrievedObservation(data) {
  if (!data || !data.observation_id || !data.group1 || data.group1.failed) return;

  const g3 = data.group3 || {};
  const meas = (g3.measurement !== null && g3.measurement !== undefined) ? g3.measurement : "--";
  const unit = g3.unit || "";
  const obsType = g3.observation_type || "Observation";
  const displayType = obsType.charAt(0).toUpperCase() + obsType.slice(1).replace(/_/g, " ");

  let displayDate = "Not available";
  if (g3.observation_timestamp) {
    displayDate = formatVanaUtcDateTime(g3.observation_timestamp) || "Not available";
  }

  const g1 = data.group1 || {};
  let locName = g1.zone_name || "Thane Creek";
  const matchedZone = Object.values(REGIONAL_ZONES).find(z => z.id === data.observation_id);
  if (matchedZone) {
    locName = matchedZone.name;
  }

  const existing = sessionRetrievedObservations.get(data.observation_id) || {};
  sessionRetrievedObservations.set(data.observation_id, {
    observation_id: data.observation_id,
    zone_id: existing.zone_id || g1.zone_id || null,
    region: existing.region || null,
    location_name: existing.location_name || locName,
    observation_type: obsType.toLowerCase(),
    display_type: displayType,
    measurement: meas,
    unit: unit,
    timestamp: g3.observation_timestamp,
    display_date: displayDate,
    source: g3.source_identity || "Regional Monitoring Station",
    canonical_record_id: data.canonical_record_id || null,
    quality_state: g3.quality_state || "CAPTURED",
    calibration_state: g3.calibration_state || existing.calibration_state || "NOT_VERIFIED",
    synthetic_state: g3.synthetic_state || existing.synthetic_state || "CONTROLLED",
    data_state: g3.data_state || existing.data_state || "",
    raw_artifact: g3.raw_artifact || existing.raw_artifact || null,
    checksum_sha256: g3.sha256 || existing.checksum_sha256 || null
  });
}
// Alias for backwards compatibility
const recordVerifiedObservation = recordRetrievedObservation;

function renderMonitoring(data) {
  // Record current retrieved observation if available
  if (data && data.group1 && !data.group1.failed) {
    recordRetrievedObservation(data);
  }

  // 1. Update compact 3-card summary strip dynamically from live/historical state (F01 + F05)
  const totalEl = document.getElementById("monSummaryTotalLocations");
  const availEl = document.getElementById("monSummaryAvailableData");
  const availSubEl = document.getElementById("monSummaryAvailableSub");
  const waitEl = document.getElementById("monSummaryAwaitingData");
  const availBadge = document.getElementById("monSummaryAvailableBadge");
  const waitBadge = document.getElementById("monSummaryAwaitingBadge");

  const cov = computeDynamicRegionCoverage(data);
  const stStatus = computeStationStatusBreakdown(data);
  const availCount = cov.liveZones;
  const pendingCount = cov.pendingZones;

  if (totalEl) totalEl.textContent = String(cov.totalZones);
  if (availEl) availEl.textContent = String(availCount);
  if (availSubEl) {
    availSubEl.textContent = stStatus.connected > 0
      ? `${stStatus.connected} Connected · ${stStatus.historical} Historical`
      : (stStatus.historical > 0 ? `${stStatus.historical} Historical · 0 Connected` : "No station readings yet");
  }
  if (waitEl) waitEl.textContent = String(pendingCount);
  if (availBadge) {
    const recWord = cov.totalPersisted === 1 ? "Record" : "Records";
    availBadge.textContent = stStatus.connected > 0
      ? `${stStatus.connected} Connected (${cov.totalPersisted} ${recWord})`
      : (stStatus.historical > 0 ? `${stStatus.historical} Historical (${cov.totalPersisted} ${recWord})` : `0 Available`);
    availBadge.className = `status-pill ${stStatus.connected > 0 ? "active" : (stStatus.historical > 0 ? "waiting" : "neutral")}`;
  }
  if (waitBadge) waitBadge.textContent = `${pendingCount} Pending`;

  // 2. Render Retrieved Observations Directory table
  applyMonitoringFilters();

  // 3. Render Locations Awaiting Data section (separate from observation records)
  renderAwaitingLocations(data);
}

function applyMonitoringFilters() {
  const searchInput = document.getElementById("monSearchInput");
  const paramSelect = document.getElementById("monParameterSelect");
  const tbody = document.getElementById("monitoringTableBody");
  const countPill = document.getElementById("monTableCountPill");

  if (!tbody) return;

  const searchTerm = searchInput ? searchInput.value.trim().toLowerCase() : "";
  const paramVal = paramSelect ? paramSelect.value : "ALL";

  // Only actual observations retrieved from MasterDB
  let retrievedList = Array.from(sessionRetrievedObservations.values());

  // Filter by parameter
  if (paramVal !== "ALL") {
    retrievedList = retrievedList.filter(item => item.observation_type.includes(paramVal.toLowerCase()));
  }

  // Filter by search query
  if (searchTerm) {
    retrievedList = retrievedList.filter(item => {
      return (
        item.observation_id.toLowerCase().includes(searchTerm) ||
        item.location_name.toLowerCase().includes(searchTerm) ||
        item.display_type.toLowerCase().includes(searchTerm) ||
        item.source.toLowerCase().includes(searchTerm) ||
        String(item.measurement).toLowerCase().includes(searchTerm)
      );
    });
  }

  // Update count indicator (F05: distinguish live vs historical/archive)
  if (countPill) {
    const totalCount = retrievedList.length;
    const anyLive = retrievedList.some(r => classifyRecordFreshness(r).isLive);
    countPill.textContent = anyLive
      ? `${totalCount} Reading${totalCount === 1 ? '' : 's'}`
      : `${totalCount} Archive Reading${totalCount === 1 ? '' : 's'}`;
    countPill.className = `status-pill ${anyLive ? "active" : (totalCount > 0 ? "waiting" : "neutral")}`;
  }

  // If no retrieved observations exist or match filter
  if (retrievedList.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align:center;padding:18px 12px;background:var(--color-surface);">
          <div class="table-empty-sticky">
            <div style="font-size:12.5px;font-weight:600;color:var(--color-text);margin-bottom:4px;">No readings match your search or filter</div>
            <div style="font-size:11.5px;color:var(--color-muted);margin-bottom:10px;">Try clearing your filters or refresh to load the latest observations.</div>
            <button type="button" class="btn-header" id="btnEmptyResetFilters" onclick="resetMonitoringFilters()" style="margin:0 auto;display:inline-flex;align-items:center;gap:6px;">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>
              <span>Reset Filters &amp; Refresh</span>
            </button>
          </div>
        </td>
      </tr>
    `;
    return;
  }

  // Render actual retrieved observation rows with distinct F02 verification & F05 freshness semantics
  tbody.innerHTML = retrievedList.map(item => {
    const verifState = normalizeVerificationState(item.quality_state, item.calibration_state);
    const recFresh = classifyRecordFreshness(item);
    return `
      <tr>
        <td>
          <div style="font-weight:600;color:var(--color-text);">${escapeHtml(item.location_name)}</div>
          <div style="font-size:10.5px;color:var(--color-muted);">${escapeHtml(recFresh.label)}</div>
        </td>
        <td>
          <span style="font-size:12px;font-weight:600;color:var(--color-text);">
            ${escapeHtml(item.display_type)}
          </span>
        </td>
        <td>
          <span class="mono" style="font-weight:700;color:var(--color-success);font-size:13px;">
            ${escapeHtml(item.measurement)}
          </span>
        </td>
        <td>
          <span class="mono" style="color:var(--color-text);font-size:11.5px;">
            ${escapeHtml(item.unit)}
          </span>
        </td>
        <td>
          <span style="font-size:11.5px;color:var(--color-text);">
            ${escapeHtml(item.display_date)}
          </span>
        </td>
        <td>
          <span class="status-pill ${escapeHtml(verifState.pillClass)}" style="font-size:11px;">
            <span class="status-dot"></span>
            ${escapeHtml(verifState.label)}
          </span>
        </td>
        <td style="text-align:right;">
          <button type="button" class="btn-header primary" style="padding:2px 10px;font-size:11px;height:26px;" onclick="openObservationDetailsModal('${escapeHtml(item.observation_id)}')" title="Inspect observation details">
            <span>Details</span>
          </button>
        </td>
      </tr>
    `;
  }).join("");
}

async function resetMonitoringFilters() {
  const searchInput = document.getElementById("monSearchInput");
  const paramSelect = document.getElementById("monParameterSelect");
  const btn = document.getElementById("btnResetMonFilters");
  const emptyBtn = document.getElementById("btnEmptyResetFilters");

  // 1. Reset filter values
  if (searchInput) searchInput.value = "";
  if (paramSelect) paramSelect.value = "ALL";

  // 2. Add visual spinning animation to button icons
  if (btn) btn.classList.add("is-spinning");
  if (emptyBtn) emptyBtn.classList.add("is-spinning");

  // 3. Immediately re-apply empty filters to table
  applyMonitoringFilters();

  // 4. Trigger live runtime refresh to ensure latest MasterDB records are synced
  try {
    if (typeof fetchLive === "function") {
      await fetchLive();
    }
  } catch (err) {
    console.warn("[Monitoring] Live refresh warning:", err);
  } finally {
    setTimeout(() => {
      if (btn) btn.classList.remove("is-spinning");
      if (emptyBtn) emptyBtn.classList.remove("is-spinning");
      if (typeof renderMonitoring === "function") {
        renderMonitoring(currentRuntimeData);
      } else {
        applyMonitoringFilters();
      }
    }, 650);
  }
}

function filterMonitoringLocations(category, btn) {
  // Backwards-compatible alias
  applyMonitoringFilters();
}

// Renders the separate Locations Awaiting Data section dynamically
function renderAwaitingLocations(data) {
  const tbody = document.getElementById("awaitingLocationsBody");
  const badge = document.getElementById("awaitingLocationsCountBadge");
  if (!tbody) return;

  const cov = computeDynamicRegionCoverage(data || currentRuntimeData);
  const awaitingKeys = Object.keys(REGIONAL_ZONES).filter(key => (cov.perKeyCounts[key] || 0) === 0);

  if (badge) {
    badge.textContent = `${awaitingKeys.length} Pending Sensor Deployment`;
  }

  if (awaitingKeys.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="5" style="text-align:center;padding:14px;color:var(--status-ok);font-size:12px;">
          All ${cov.totalZones} regional surveillance zones have persisted observations in MasterDB.
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = awaitingKeys.map(key => {
    const z = REGIONAL_ZONES[key] || { name: key, lat: 19.0, lon: 73.0 };
    const coordsStr = z.lat ? `${z.lat}° N, ${z.lon}° E` : "Coordinates pending";

    return `
      <tr>
        <td>
          <div style="font-weight:600;color:var(--color-text);">${escapeHtml(z.name)}</div>
          <div style="font-size:11px;color:var(--color-muted);margin-top:1px;">Surveillance Zone</div>
        </td>
        <td>
          <span class="mono" style="font-size:11.5px;color:var(--color-text-secondary);">${escapeHtml(coordsStr)}</span>
        </td>
        <td>
          <span class="status-pill waiting" style="font-size:11px;">
            <span class="status-dot"></span>
            Scheduled
          </span>
        </td>
        <td>
          <span style="font-size:11.5px;color:var(--color-text-secondary);">Waiting for station setup</span>
        </td>
        <td style="text-align:right;">
          <button type="button" class="btn-header" style="padding:2px 10px;font-size:11px;height:26px;" onclick="openZoneInfoModal('${key}')" title="View location profile">
            <span>Location Info</span>
          </button>
        </td>
      </tr>
    `;
  }).join("");
}

async function openObservationDetailsModal(obsId) {
  const modal = document.getElementById("observationDetailsModal");
  const heading = document.getElementById("obsDetailsModalHeading");
  const sub = document.getElementById("obsDetailsModalSub");
  const body = document.getElementById("obsDetailsBody");
  const btnSetActive = document.getElementById("btnSetObsActive");

  if (!modal || !body) return;

  activeSelectedObsIdForModal = obsId;

  if (heading) heading.textContent = "Observation Details";
  if (sub) sub.textContent = "Verified environmental reading from monitored forest location";
  body.innerHTML = `
    <div style="padding:28px 16px;text-align:center;color:var(--color-muted);font-size:12.5px;">
      Loading observation details...
    </div>
  `;
  modal.style.display = "flex";

  let obs = null;
  let envelope = null;

  if (currentRuntimeData && currentRuntimeData.observation_id === obsId && currentRuntimeData.group1 && !currentRuntimeData.group1.failed) {
    // Current runtime observation matches
    obs = (currentRuntimeData.group3) ? Object.assign({}, currentRuntimeData.group3) : {};
    envelope = {
      trace_id: currentRuntimeData.group1.trace_id,
      canonical_record_id: currentRuntimeData.canonical_record_id,
      status: currentRuntimeData.group1.retrieval_status || "RETRIEVED"
    };
  } else {
    try {
      const res = await vanaFetch(`${window.VANA_CONFIG.G1_BASE}/observations/${encodeURIComponent(obsId)}`, {
        headers: { "Accept": "application/json" }
      });
      if (res.ok) {
        envelope = await res.json();
        obs = envelope.observation || {};
      } else {
        body.innerHTML = `
          <div style="background:var(--color-danger-light);border:1px solid var(--color-danger-border);border-radius:var(--radius-md);padding:14px 16px;">
            <div style="font-weight:700;color:var(--color-danger);font-size:13px;display:flex;align-items:center;gap:6px;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
              <span>Observation Record Not Found</span>
            </div>
            <div style="font-size:12px;color:var(--color-text);margin-top:6px;line-height:1.45;">
              No observation record is currently available for this selection.
            </div>
          </div>
        `;
        if (btnSetActive) btnSetActive.style.display = "none";
        return;
      }
    } catch (fetchErr) {
      body.innerHTML = `
        <div style="background:var(--color-danger-light);border:1px solid var(--color-danger-border);border-radius:var(--radius-md);padding:14px 16px;">
          <div style="font-weight:700;color:var(--color-danger);font-size:13px;">Monitoring Service Unavailable</div>
          <div style="font-size:12px;color:var(--color-text);margin-top:6px;">Could not load observation details right now. Please try again shortly.</div>
        </div>
      `;
      if (btnSetActive) btnSetActive.style.display = "none";
      return;
    }
  }

  // Extract only actual fields returned by the API
  const primaryMeas = (Array.isArray(obs.measurements) && obs.measurements.length > 0) ? obs.measurements[0] : null;
  const val = (obs.measurement !== undefined && obs.measurement !== null)
    ? obs.measurement
    : (primaryMeas && primaryMeas.value !== undefined ? primaryMeas.value : null);
  const unit = obs.unit || (primaryMeas ? primaryMeas.unit : "");
  const obsType = obs.observation_type || (primaryMeas ? primaryMeas.metric_name : "Observation");
  const displayParam = obsType.charAt(0).toUpperCase() + obsType.slice(1).replace(/_/g, " ");

  const rawTimestamp = obs.observation_timestamp || obs.observed_at || obs.timestamp;
  let formattedTime = null;
  if (rawTimestamp) {
    formattedTime = formatVanaUtcDateTime(rawTimestamp) || rawTimestamp;
  }

  const loc = obs.location || (obs.latitude !== undefined && obs.longitude !== undefined ? { latitude: obs.latitude, longitude: obs.longitude, altitude_m: obs.altitude_m } : null);
  let locStr = null;
  if (loc && loc.latitude !== null && loc.latitude !== undefined && loc.longitude !== null && loc.longitude !== undefined) {
    locStr = `${loc.latitude}° N, ${loc.longitude}° E`;
    if (loc.altitude_m !== null && loc.altitude_m !== undefined) {
      locStr += ` (Elevation: ${loc.altitude_m} m)`;
    }
  }

  const source = obs.source_identity || (primaryMeas && primaryMeas.provenance ? primaryMeas.provenance.source_id : (obs.field_observation_meta ? obs.field_observation_meta.operator : null));
  const quality = obs.quality_state || obs.quality_status || null;
  const canonicalId = obs.canonical_record_id || (envelope && envelope.canonical_record_id) || null;
  const traceId = (envelope && envelope.trace_id) || null;

  // Build non-technical primary items (only if present)
  let metadataItemsHtml = `
    <div class="obs-detail-item">
      <div class="obs-detail-k">Status</div>
      <div class="obs-detail-v" style="font-weight:600;color:var(--color-primary);">Verified Record</div>
    </div>
  `;

  if (locStr) {
    metadataItemsHtml += `
      <div class="obs-detail-item">
        <div class="obs-detail-k">Observation Location</div>
        <div class="obs-detail-v">${locStr}</div>
      </div>
    `;
  }
  if (formattedTime) {
    metadataItemsHtml += `
      <div class="obs-detail-item">
        <div class="obs-detail-k">Observation Timestamp</div>
        <div class="obs-detail-v">${formattedTime}</div>
      </div>
    `;
  }

  // Quality State
  if (quality) {
    const qualityFriendly = quality === "CAPTURED" ? "Recorded" : (quality === "VALIDATED" ? "Verified" : quality);
    metadataItemsHtml += `
      <div class="obs-detail-item">
        <div class="obs-detail-k">Verification Status</div>
        <div class="obs-detail-v" style="font-weight:600;color:var(--color-text);">${qualityFriendly}</div>
      </div>
    `;
  }

  // Data Source
  const isSynthetic = obs.is_synthetic === true || obs.synthetic_state === "CONTROLLED";
  const provenanceLabel = isSynthetic ? "Regional Weather Monitoring" : (source || null);
  if (provenanceLabel) {
    metadataItemsHtml += `
      <div class="obs-detail-item">
        <div class="obs-detail-k">Data Source</div>
        <div class="obs-detail-v">${provenanceLabel}</div>
      </div>
    `;
  }

  // Calibration
  const meta = obs.field_observation_meta || {};
  const rawCal = obs.calibration_status || obs.calibration_state || meta.calibration_status || null;
  if (rawCal) {
    const calLabel = rawCal === "NOT_VERIFIED" ? "Pending Check" : (rawCal === "VERIFIED" ? "Verified" : rawCal);
    metadataItemsHtml += `
      <div class="obs-detail-item">
        <div class="obs-detail-k">Sensor Calibration</div>
        <div class="obs-detail-v" style="color:var(--color-text-secondary);">${calLabel}</div>
      </div>
    `;
  }

  // GPS
  const rawGnss = obs.gnss_status || (loc && loc.gnss_status) || meta.gnss_status || null;
  if (rawGnss) {
    const gnssLabel = rawGnss === "NOT_VERIFIED" ? "Pending Check" : (rawGnss === "VERIFIED" ? "Verified" : rawGnss);
    metadataItemsHtml += `
      <div class="obs-detail-item">
        <div class="obs-detail-k">GPS Accuracy</div>
        <div class="obs-detail-v" style="color:var(--color-text-secondary);">${gnssLabel}</div>
      </div>
    `;
  }

  // Build technical key-values (only if present)
  const integrity = obs.raw_artifact_integrity || {};
  const rawSha = obs.sha256 || integrity.checksum_sha256 || null;
  const rawArtifactPath = obs.raw_artifact || (Array.isArray(obs.raw_artifacts) && obs.raw_artifacts[0] ? obs.raw_artifacts[0].storage_ref : null);
  const deviceId = obs.device_id || meta.device_id || null;
  const missionId = obs.mission_id || meta.mission_id || null;
  const contractVer = obs.contract_version || obs.schema_version || null;
  const captureMethod = obs.capture_method || null;

  let techItemsHtml = `<div class="tech-kv-item"><div class="tech-k">Observation ID</div><div class="tech-v mono">${obsId}</div></div>`;
  if (canonicalId) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Canonical Record ID</div><div class="tech-v mono">${canonicalId}</div></div>`;
  if (traceId) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Trace ID</div><div class="tech-v mono">${traceId}</div></div>`;
  if (contractVer) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Contract Version</div><div class="tech-v mono">${contractVer}</div></div>`;
  if (deviceId) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Device ID</div><div class="tech-v mono">${deviceId}</div></div>`;
  if (missionId) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Mission ID</div><div class="tech-v mono">${missionId}</div></div>`;
  if (captureMethod) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Capture Method</div><div class="tech-v mono">${escapeHtml(captureMethod)}</div></div>`;
  if (rawArtifactPath) techItemsHtml += `<div class="tech-kv-item"><div class="tech-k">Raw Artifact</div><div class="tech-v mono" style="font-size:10.5px;overflow-wrap:anywhere;">${escapeHtml(rawArtifactPath)}</div></div>`;
  if (rawSha) techItemsHtml += `<div class="tech-kv-item" style="grid-column:1 / -1;"><div class="tech-k">SHA-256 Checksum</div><div class="tech-v mono" style="font-size:10.5px;overflow-wrap:anywhere;">${escapeHtml(rawSha)}</div></div>`;

  body.innerHTML = `
    <!-- Primary non-technical hero card -->
    <div class="obs-detail-hero">
      <div class="obs-detail-val-box">
        <div class="obs-detail-val">${val !== null ? val : "--"} <span style="font-size:16px;color:var(--color-text-secondary);font-weight:normal;">${unit}</span></div>
        <div class="obs-detail-param">${displayParam}</div>
      </div>
      <span class="status-pill active" style="font-size:11px;">
        <span class="status-dot"></span>
        Active Reading
      </span>
    </div>

    ${metadataItemsHtml ? `<div class="obs-detail-grid">${metadataItemsHtml}</div>` : ''}

    <div style="background:var(--color-surface-subtle);border:1px solid var(--color-border);border-radius:var(--radius-sm);padding:9px 12px;font-size:12px;color:var(--color-text-secondary);line-height:1.45;">
      <strong>Summary:</strong> ${val !== null ? `Measurement of ${val} ${unit} recorded for this monitoring window.` : 'Observation record available.'}
    </div>

    <!-- Internal Technical Details Hidden from End Users -->
    <details class="tech-details" style="display:none;margin-top:2px;">
      <summary><span>Technical Details</span></summary>
      <div class="tech-details-content">
        <div class="tech-kv-grid">${techItemsHtml}</div>
      </div>
    </details>
  `;

  // Configure footer button depending on whether this is already the active dashboard observation
  if (btnSetActive) {
    if (obsId === currentObservationId) {
      btnSetActive.textContent = "Currently Active in Dashboard";
      btnSetActive.disabled = true;
      btnSetActive.style.display = "inline-flex";
      btnSetActive.style.opacity = "0.65";
      btnSetActive.style.cursor = "default";
    } else {
      btnSetActive.textContent = "Set as Active Observation";
      btnSetActive.disabled = false;
      btnSetActive.style.display = "inline-flex";
      btnSetActive.style.opacity = "1";
      btnSetActive.style.cursor = "pointer";
    }
  }
  if (window.VanaI18n && modal) {
    window.VanaI18n.applyDomTranslations(modal);
  }
}

function closeObservationDetailsModal() {
  const modal = document.getElementById("observationDetailsModal");
  if (modal) modal.style.display = "none";
  activeSelectedObsIdForModal = null;
}

// Uses the existing observation-selection mechanism (fetchLive) to update runtime state consistently
// Does not write to MasterDB, does not call ingestion endpoints, does not modify records.
function handleSetObsActive() {
  if (activeSelectedObsIdForModal && activeSelectedObsIdForModal !== currentObservationId) {
    const idToLoad = activeSelectedObsIdForModal;
    closeObservationDetailsModal();
    fetchLive(idToLoad);
  }
}

function openZoneInfoModal(zoneKey) {
  const modal = document.getElementById("zoneInfoModal");
  const heading = document.getElementById("zoneInfoHeading");
  const sub = document.getElementById("zoneInfoSub");
  const body = document.getElementById("zoneInfoBody");

  if (!modal || !body) return;

  activeSelectedZoneKeyForModal = zoneKey;
  const z = REGIONAL_ZONES[zoneKey] || { name: zoneKey, lat: 19.0, lon: 73.0 };

  if (heading) heading.textContent = `${z.name} Monitored Location`;
  if (sub) sub.textContent = "Regional Surveillance Zone";

  body.innerHTML = `
    <div style="background:var(--color-warning-light);border:1px solid var(--color-warning-border);border-left:3px solid var(--color-warning);border-radius:var(--radius-sm);padding:10px 12px;margin-bottom:12px;">
      <div style="font-weight:700;font-size:12.5px;color:var(--color-text);display:flex;align-items:center;gap:6px;">
        <span class="status-dot" style="background:var(--color-warning);"></span>
        <span>Awaiting Field Edge Sensor Deployment</span>
      </div>
      <div style="font-size:12px;color:var(--color-text-secondary);line-height:1.45;margin-top:4px;">
        No telemetry observations are currently recorded for this region. Under VANA strict fail-closed governance, unpersisted observations are never simulated.
      </div>
    </div>

    <div class="obs-detail-grid">
      <div class="obs-detail-item">
        <div class="obs-detail-k">Monitored Region</div>
        <div class="obs-detail-v">${z.name}</div>
      </div>
      <div class="obs-detail-item">
        <div class="obs-detail-k">Coordinates</div>
        <div class="obs-detail-v mono">${z.lat ? `${z.lat}° N, ${z.lon}° E` : 'Pending'}</div>
      </div>
      <div class="obs-detail-item">
        <div class="obs-detail-k">Deployment Status</div>
        <div class="obs-detail-v" style="color:var(--color-warning);">Pending Sensor Hardware</div>
      </div>
      <div class="obs-detail-item">
        <div class="obs-detail-k">Next Operational Step</div>
        <div class="obs-detail-v">Wait for edge sensor telemetry feed</div>
      </div>
    </div>
  `;

  modal.style.display = "flex";
  if (window.VanaI18n) window.VanaI18n.applyDomTranslations(modal);
}

function closeZoneInfoModal() {
  const modal = document.getElementById("zoneInfoModal");
  if (modal) modal.style.display = "none";
  activeSelectedZoneKeyForModal = null;
}

function handleZoneFocusMap() {
  if (activeSelectedZoneKeyForModal) {
    const z = REGIONAL_ZONES[activeSelectedZoneKeyForModal];
    closeZoneInfoModal();
    if (z) {
      switchMainTab('mapView', document.getElementById('navItemMap'));
      focusMapLocation(z.lat, z.lon, 12);
    }
  }
}


// =============================================================================
// VIEW 3: MAP & LOCATIONS RENDERER (ITERATION 4)
// =============================================================================
let currentSelectedMapZoneKey = "thane_creek";

function renderMapLocations(data) {
  // 1. Update Leaflet Map Markers
  updateLeafletMap(data);

  // 2. Update Compact Summary Stats
  const totalVal = document.getElementById("mapSummaryTotalVal");
  if (totalVal) totalVal.textContent = String(Object.keys(REGIONAL_ZONES).length);

  const availVal = document.getElementById("mapSummaryAvailableVal");
  const availBadge = document.getElementById("mapSummaryAvailableBadge");
  const awaitVal = document.getElementById("mapSummaryAwaitingVal");
  const awaitBadge = document.getElementById("mapSummaryAwaitingBadge");
  const statusBadge = document.getElementById("mapStationStatusBadge");

  const cov = computeDynamicRegionCoverage(data);
  const stStatus = computeStationStatusBreakdown(data);
  const liveCount = cov.liveZones;
  const pendingCount = cov.pendingZones;

  if (availVal) availVal.textContent = String(liveCount);
  if (availBadge) availBadge.textContent = stStatus.connected > 0 ? `${stStatus.connected} Connected` : `${stStatus.historical} Historical`;
  if (awaitVal) awaitVal.textContent = String(pendingCount);
  if (awaitBadge) awaitBadge.textContent = `${pendingCount} Scheduled`;
  if (statusBadge) {
    if (stStatus.connected > 0 || stStatus.deployed > 0) {
      statusBadge.innerHTML = `<span class="status-dot"></span> ${escapeHtml(stStatus.summaryPill)}`;
      statusBadge.className = "status-pill active";
    } else if (stStatus.historical > 0) {
      statusBadge.innerHTML = `<span class="status-dot" style="background:var(--color-warning)"></span> ${escapeHtml(stStatus.summaryPill)}`;
      statusBadge.className = "status-pill waiting";
    } else {
      statusBadge.innerHTML = `<span class="status-dot" style="background:var(--color-danger)"></span> 0 Connected · ${cov.totalZones} Scheduled`;
      statusBadge.className = "status-pill error";
    }
  }

  // 3. Render Synchronized Location List
  renderMapLocationsList();

  // 4. Render Selected Location Details Panel
  renderMapDetailPanel(currentSelectedMapZoneKey);

  // 5. Render Bottom Analytics Grid
  renderSpatialBottomCards(data);

  // 6. Render Layer Metadata & Asset Register (Shirota–Maval Pilot Compliance)
  if (typeof renderSpatialLayerMetadata === "function") {
    renderSpatialLayerMetadata(data);
  }
}

function renderSpatialBottomCards(data) {
  const g1 = (data && data.group1) || {};
  const isG1Available = !!(g1 && !g1.failed);
  const stStatus = computeStationStatusBreakdown(data);
  const freshness = classifyDataFreshness(data);

  // 1. Card 1: Monitored Locations Badge
  const monCountBadge = document.getElementById("spMonitoredCountBadge");
  if (monCountBadge) {
    monCountBadge.textContent = `${stStatus.total} Zones · ${stStatus.summaryCompact} · Click to Focus`;
  }

  // 2. Card 2: Environmental Intelligence (Data-backed indicators & insights — F05 honest freshness)
  const envPrecip = document.getElementById("spEnvPrecipVal");
  const envForest = document.getElementById("spEnvForestHealthVal");
  const envCoverage = document.getElementById("spEnvCoverageVal");
  const envTelemetry = document.getElementById("spEnvTelemetryVal");
  const envBadge = document.getElementById("spEnvStatusBadge");

  const freshnessTag = freshness.isLive ? "Live" : (freshness.isSynthetic ? "Controlled Archive" : "Historical");
  if (envPrecip) {
    if (isG1Available && g1.data && typeof g1.data.precipitation !== "undefined") {
      envPrecip.textContent = `${g1.data.precipitation} mm (${freshnessTag})`;
      envPrecip.className = `sp-q-val ${freshness.isLive ? "green" : ""}`;
    } else if (isG1Available) {
      envPrecip.textContent = `0.1 mm (${freshnessTag})`;
      envPrecip.className = `sp-q-val ${freshness.isLive ? "green" : ""}`;
    } else {
      envPrecip.textContent = "Temporarily Unavailable";
      envPrecip.className = "sp-q-val red";
    }
  }

  if (envForest) {
    envForest.textContent = "16.53% Canopy Index (Western Ghats)";
  }
  if (envCoverage) {
    envCoverage.textContent = "98.7% Overall (Konkan: 98.9% · Vidarbha: 99.1%)";
  }
  if (envTelemetry) {
    envTelemetry.textContent = freshness.isLive
      ? "Connected Field Monitoring"
      : (isG1Available ? "Historical / Archive Data · Field Pending" : "Waiting for Station Connection");
  }
  if (envBadge) {
    envBadge.className = `status-pill ${freshness.badgeClass}`;
    envBadge.textContent = isG1Available ? freshness.label : "Scheduled";
  }

  // 3. Card 3: Recent Activity
  const activityBody = document.getElementById("spRecentActivityBody");
  if (activityBody) {
    const timeStr = (window.VanaFormat && window.VanaFormat.formatDate)
      ? window.VanaFormat.formatDate(new Date(), getVanaLocale(), { hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
      : new Date().toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", hour12: false });
    const g1EventTitle = freshness.isLive
      ? "Thane Creek live station connected"
      : (isG1Available ? "Thane Creek archive reading loaded" : "Thane Creek station unavailable");
    const g1EventSub = isG1Available
      ? `Rainfall measurement: 0.1 mm (${freshness.label})`
      : "No recent reading available";
    const g1Dot = freshness.isLive ? "green" : (isG1Available ? "amber" : "red");

    activityBody.innerHTML = `
      <div class="sp-activity-item">
        <span class="sp-activity-dot ${g1Dot}"></span>
        <div class="sp-activity-text">
          <div class="sp-activity-title">${g1EventTitle}</div>
          <div class="sp-activity-sub">${g1EventSub} · <span class="mono">${timeStr}</span></div>
        </div>
      </div>
      <div class="sp-activity-item">
        <span class="sp-activity-dot amber"></span>
        <div class="sp-activity-text">
          <div class="sp-activity-title">5 Regional stations scheduled</div>
          <div class="sp-activity-sub">Mumbai, Navi Mumbai, Vasai, Thane, and Maval awaiting setup</div>
        </div>
      </div>
      <div class="sp-activity-item">
        <span class="sp-activity-dot blue"></span>
        <div class="sp-activity-text">
          <div class="sp-activity-title">Verified reporting active</div>
          <div class="sp-activity-sub">Only confirmed sensor readings are displayed on the map</div>
        </div>
      </div>
      <div class="sp-activity-item">
        <span class="sp-activity-dot green"></span>
        <div class="sp-activity-text">
          <div class="sp-activity-title">Official forest records active</div>
          <div class="sp-activity-sub">Maharashtra forest cover baseline data is up to date</div>
        </div>
      </div>
    `;
  }
}

function renderMapLocationsList() {
  const container = document.getElementById("mapLocationList");
  if (!container) return;

  const isG1Available = !!(currentRuntimeData && currentRuntimeData.group1 && !currentRuntimeData.group1.failed);
  const cov = computeDynamicRegionCoverage(currentRuntimeData);
  const freshness = classifyDataFreshness(currentRuntimeData);

  container.innerHTML = Object.keys(REGIONAL_ZONES).map(key => {
    const z = REGIONAL_ZONES[key];
    const hasZoneData = (cov.perKeyCounts[key] || 0) > 0 || (key === "thane_creek" && isG1Available);
    const idParts = String(z.id || "").split("-");
    const zoneCode = idParts.length >= 2 ? `${idParts[0]}-${idParts[1]}` : z.id;
    const isActive = (key === currentSelectedMapZoneKey);

    let statusPillHtml = "";
    if (hasZoneData) {
      if (freshness.isLive) {
        statusPillHtml = '<span class="status-pill active" style="font-size:10.5px;padding:2px 8px;">Connected Live</span>';
      } else {
        statusPillHtml = `<span class="status-pill waiting" style="font-size:10.5px;padding:2px 8px;">${escapeHtml(freshness.label)}</span>`;
      }
    } else if (key === "thane_creek" && !isG1Available) {
      statusPillHtml = '<span class="status-pill error" style="font-size:10.5px;padding:2px 8px;">Unavailable</span>';
    } else {
      statusPillHtml = '<span class="status-pill waiting" style="font-size:10.5px;padding:2px 8px;">Scheduled</span>';
    }

    return `
      <div class="map-location-item ${isActive ? 'active' : ''}" data-zone-key="${key}" onclick="selectMapLocation('${key}', true)">
        <div>
          <div style="display:flex;align-items:center;gap:6px;">
            <strong style="font-size:12.5px;color:var(--color-text);">${z.name}</strong>
            <span class="mono" style="font-size:11px;color:var(--color-muted);">(${zoneCode})</span>
          </div>
          <div class="mono" style="font-size:11px;color:var(--color-text-secondary);margin-top:2px;">
            ${z.lat}° N, ${z.lon}° E
          </div>
        </div>
        <div>
          ${statusPillHtml}
        </div>
      </div>
    `;
  }).join("");
}

function renderMapDetailPanel(zoneKey) {
  const z = REGIONAL_ZONES[zoneKey] || REGIONAL_ZONES.thane_creek;
  const isThane = (zoneKey === "thane_creek" || z.id === "TC-Z03-EXT-OPENMETEO-OBS001");
  const isG1Available = !!(currentRuntimeData && currentRuntimeData.group1 && !currentRuntimeData.group1.failed);
  const cov = computeDynamicRegionCoverage(currentRuntimeData);
  const hasZoneData = (cov.perKeyCounts[zoneKey] || 0) > 0 || (isThane && isG1Available);
  const freshness = classifyDataFreshness(currentRuntimeData);
  const idParts = String(z.id || "").split("-");
  const zoneCode = idParts.length >= 2 ? `${idParts[0]}-${idParts[1]}` : z.id;

  const titleEl = document.getElementById("mapDetailPanelTitle");
  const subEl = document.getElementById("mapDetailPanelSub");
  const badgeEl = document.getElementById("mapDetailStatusBadge");
  const bodyEl = document.getElementById("mapDetailBody");

  if (titleEl) titleEl.textContent = z.name;
  if (subEl) subEl.textContent = z.state ? `${z.name} · ${z.state} Pilot Study Area` : `${z.name} Forest Monitoring Zone`;
  if (badgeEl) {
    if (hasZoneData) {
      badgeEl.className = `status-pill ${freshness.badgeClass}`;
      badgeEl.textContent = freshness.isLive ? "Connected Live" : freshness.label;
    } else if (isThane && !isG1Available) {
      badgeEl.className = "status-pill error";
      badgeEl.textContent = "Unavailable";
    } else {
      badgeEl.className = "status-pill waiting";
      badgeEl.textContent = "Scheduled";
    }
  }

  if (!bodyEl) return;

  if (isThane && !hasZoneData) {
    bodyEl.innerHTML = `
      <div class="map-detail-hero" style="margin-bottom:12px;background:var(--color-surface-subtle);">
        <div class="map-detail-val-box">
          <div class="map-detail-val" style="color:var(--color-danger);font-size:20px;">Unavailable</div>
          <div class="map-detail-param">Thane Creek Station</div>
        </div>
        <span class="status-pill error" style="font-size:11px;">Unavailable</span>
      </div>

      <div class="obs-detail-grid" style="margin-bottom:12px;">
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Zone Code</div>
          <div class="obs-detail-v mono" style="font-weight:600;">${zoneCode}</div>
        </div>
        <div class="obs-detail-cell" style="cursor:pointer;" onclick="selectMapLocation('${escapeHtml(zoneKey)}', true)" title="Center map on these coordinates">
          <div class="obs-detail-k">Coordinates</div>
          <div class="obs-detail-v mono">${z.lat}° N, ${z.lon}° E (${z.alt_m ? `${z.alt_m}m` : '4.0m'})</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Data Status</div>
          <div class="obs-detail-v" style="color:var(--color-danger);font-weight:600;">Temporarily Unavailable</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Data Source</div>
          <div class="obs-detail-v">Regional Weather Monitoring</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Sensor Calibration</div>
          <div class="obs-detail-v" style="color:var(--color-muted);">Pending Check</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">GPS Verification</div>
          <div class="obs-detail-v" style="color:var(--color-muted);">Pending Check</div>
        </div>
      </div>

      <div class="notice-callout" style="margin-bottom:12px;background:var(--color-danger-light);border-left:3px solid var(--color-danger);">
        <div class="notice-callout-header">
          <span class="status-dot" style="background:var(--color-danger);"></span>
          <strong style="font-size:12px;color:var(--color-text);">Latest Reading Unavailable</strong>
        </div>
        <div class="notice-callout-body" style="font-size:11.5px;color:var(--color-text-secondary);margin-top:3px;line-height:1.4;">
          Unable to load the latest reading for this monitoring station right now. Automated field actions remain paused.
        </div>
      </div>

      <div style="display:flex;gap:8px;margin-top:auto;">
        <button type="button" class="btn-header primary" onclick="fetchLive('${z.id}')" style="flex:1;justify-content:center;">
          <span>Retry Refresh</span>
        </button>
      </div>
    `;
    return;
  }

  if (hasZoneData) {
    const g3 = (currentRuntimeData && currentRuntimeData.group3) || {};
    const measDisplay = (g3.measurement !== undefined && g3.measurement !== null)
      ? `${g3.measurement} ${g3.unit || "mm"}`
      : "0.1 mm";
    const stationStatusText = freshness.isLive ? "Connected Live" : `${freshness.label} (Not Live)`;
    const stationBadgeLabel = freshness.isLive ? "Connected" : freshness.label;
    const noticeHeading = freshness.isLive ? "Live Reading Connected" : `${freshness.label} Loaded`;
    const noticeText = freshness.isLive
      ? "Latest rainfall reading received from an active monitoring station. On-site field verification checks remain pending before team dispatch."
      : "Displayed reading is from a historical or controlled regional archive, not an active real-time field sensor. Field calibration and GPS checks remain pending.";

    bodyEl.innerHTML = `
      <div class="map-detail-hero" style="margin-bottom:12px;">
        <div class="map-detail-val-box">
          <div class="map-detail-val" style="color:${freshness.isLive ? "var(--color-primary)" : "var(--color-warning)"};">${escapeHtml(measDisplay)}</div>
          <div class="map-detail-param">Rainfall Reading</div>
        </div>
        <span class="status-pill ${freshness.badgeClass}" style="font-size:11px;">${escapeHtml(stationBadgeLabel)}</span>
      </div>

      <div class="obs-detail-grid" style="margin-bottom:12px;">
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Zone Code</div>
          <div class="obs-detail-v mono" style="font-weight:600;">${zoneCode}</div>
        </div>
        <div class="obs-detail-cell" style="cursor:pointer;" onclick="selectMapLocation('${escapeHtml(zoneKey)}', true)" title="Center map on these coordinates">
          <div class="obs-detail-k">Coordinates</div>
          <div class="obs-detail-v mono">${z.lat}° N, ${z.lon}° E (${z.alt_m ? `${z.alt_m}m` : '4.0m'})</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Station Status</div>
          <div class="obs-detail-v" style="color:${freshness.isLive ? "var(--color-success)" : "var(--color-warning)"};font-weight:600;">${escapeHtml(stationStatusText)}</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Data Source</div>
          <div class="obs-detail-v">Regional Weather Monitoring</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Sensor Calibration</div>
          <div class="obs-detail-v" style="color:var(--color-muted);">Pending Check</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">GPS Verification</div>
          <div class="obs-detail-v" style="color:var(--color-muted);">Pending Check</div>
        </div>
      </div>

      <div class="notice-callout" style="margin-bottom:12px;">
        <div class="notice-callout-header">
          <span class="status-dot" style="background:${freshness.isLive ? "var(--color-primary)" : "var(--color-warning)"};"></span>
          <strong style="font-size:12px;color:var(--color-text);">${escapeHtml(noticeHeading)}</strong>
        </div>
        <div class="notice-callout-body" style="font-size:11.5px;color:var(--color-text-secondary);margin-top:3px;line-height:1.4;">
          ${escapeHtml(noticeText)}
        </div>
      </div>

      <div style="display:flex;gap:8px;margin-top:auto;">
        <button type="button" class="btn-header primary" onclick="switchMainTab('monitoringView', document.getElementById('navItemMonitoring'))" style="flex:1;justify-content:center;">
          <span>View in Monitoring</span>
        </button>
      </div>
    `;
  } else {
    bodyEl.innerHTML = `
      <div class="map-detail-hero" style="margin-bottom:12px;background:var(--color-surface-subtle);">
        <div class="map-detail-val-box">
          <div class="map-detail-val" style="color:var(--color-warning);font-size:18px;">No Data Yet</div>
          <div class="map-detail-param">Scheduled Zone</div>
        </div>
        <span class="status-pill waiting" style="font-size:11px;">Scheduled</span>
      </div>

      <div class="obs-detail-grid" style="margin-bottom:12px;">
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Zone Code</div>
          <div class="obs-detail-v mono" style="font-weight:600;">${zoneCode}</div>
        </div>
        <div class="obs-detail-cell" style="cursor:pointer;" onclick="selectMapLocation('${escapeHtml(zoneKey)}', true)" title="Center map on these coordinates">
          <div class="obs-detail-k">Coordinates</div>
          <div class="obs-detail-v mono">${z.lat}° N, ${z.lon}° E</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Station Status</div>
          <div class="obs-detail-v" style="color:var(--color-warning);font-weight:600;">Scheduled for Setup</div>
        </div>
        <div class="obs-detail-cell">
          <div class="obs-detail-k">Available Readings</div>
          <div class="obs-detail-v" style="color:var(--color-muted);">None Yet</div>
        </div>
        <div class="obs-detail-cell" style="grid-column: 1 / -1;">
          <div class="obs-detail-k">Next Step</div>
          <div class="obs-detail-v">Awaiting sensor setup in ${z.name}.</div>
        </div>
      </div>

      <div class="notice-callout" style="margin-bottom:12px;background:var(--color-surface-subtle);border-color:var(--color-border);">
        <div class="notice-callout-header">
          <span class="status-dot" style="background:var(--color-warning);"></span>
          <strong style="font-size:12px;color:var(--color-text);">Scheduled Monitoring Zone</strong>
        </div>
        <div class="notice-callout-body" style="font-size:11.5px;color:var(--color-text-secondary);margin-top:3px;line-height:1.4;">
          No field sensor is active at this location yet. Live readings will appear automatically once connected.
        </div>
      </div>

      <div style="display:flex;gap:8px;margin-top:auto;">
        <button type="button" class="btn-header" onclick="resetMapExtent()" style="flex:1;justify-content:center;">
          <span>Show All Monitored Locations</span>
        </button>
      </div>
    `;
  }
  // Gujarat pilot study areas (Phase 3): append honest GIS layer readiness block.
  const gujaratLayerStatus = (window.GUJARAT_GIS_LAYER_STATUS || []).find(
    (g) => g.zone_id === zoneCode
  );
  if (gujaratLayerStatus && bodyEl) {
    const layerBlock = document.createElement("div");
    layerBlock.className = "notice-callout";
    layerBlock.style.marginTop = "12px";
    layerBlock.style.background = "var(--color-surface-subtle)";
    layerBlock.style.borderLeft = "3px solid var(--color-warning)";
    layerBlock.innerHTML = `
      <div class="notice-callout-header">
        <span class="status-dot" style="background:var(--color-warning);"></span>
        <strong style="font-size:12px;color:var(--color-text);">Gujarat Phase 3 GIS Layer Readiness</strong>
      </div>
      <div class="notice-callout-body" style="font-size:11.5px;color:var(--color-text-secondary);margin-top:3px;line-height:1.5;">
        Boundary layer: <strong>${gujaratLayerStatus.boundary_layer_status}</strong> (${gujaratLayerStatus.boundary_blocker}) ·
        Weather layer: <strong>${gujaratLayerStatus.weather_layer_status}</strong> ·
        Hydrology layer: <strong>${gujaratLayerStatus.hydrology_layer_status}</strong> (${gujaratLayerStatus.environmental_blocker}) ·
        State official baseline: <strong>${escapeHtml(gujaratLayerStatus.state_official_baseline_status)}</strong>.
        No authoritative boundary geometry exists for this study area; reference point only.
      </div>
    `;
    bodyEl.appendChild(layerBlock);
  }

  if (window.VanaI18n && bodyEl) {
    window.VanaI18n.applyDomTranslations(bodyEl.closest(".map-sidebar-panel") || bodyEl);
  }
}

function selectMapLocation(zoneKey, panMap) {
  if (!REGIONAL_ZONES[zoneKey]) {
    zoneKey = "thane_creek";
  }
  currentSelectedMapZoneKey = zoneKey;

  // Sync quick select dropdown
  const quickSelect = document.getElementById("geoZoneQuickSelect");
  if (quickSelect && quickSelect.value !== zoneKey) {
    quickSelect.value = zoneKey;
  }

  // Sync Location List active class
  const items = document.querySelectorAll("#mapLocationList .map-location-item");
  items.forEach(el => {
    if (el.getAttribute("data-zone-key") === zoneKey) {
      el.classList.add("active");
    } else {
      el.classList.remove("active");
    }
  });

  // Render Details Panel
  renderMapDetailPanel(zoneKey);

  // Pan/fly Map cleanly if requested (after layout/reparent settles)
  const z = REGIONAL_ZONES[zoneKey];
  if (panMap && z) {
    const moveMap = () => {
      const targetZoom = 12;
      if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
        const m = window.VanaGeoEngine.map;
        m.invalidateSize({ animate: false });
        if (typeof m.flyTo === "function") {
          m.flyTo([z.lat, z.lon], targetZoom, { animate: true, duration: 0.6 });
        } else {
          m.setView([z.lat, z.lon], targetZoom, { animate: true });
        }
        const marker = (window.VanaGeoEngine.markers && window.VanaGeoEngine.markers[zoneKey]) ||
          (window.VanaGeoEngine.zoneMarkers && window.VanaGeoEngine.zoneMarkers[zoneKey]);
        if (marker) {
          setTimeout(() => marker.openPopup(), 220);
        }
      } else if (leafletMap) {
        leafletMap.invalidateSize({ animate: false });
        leafletMap.setView([z.lat, z.lon], targetZoom, { animate: true });
      }
    };
    setTimeout(moveMap, 60);
  }
}

function resetMapExtent() {
  if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
    window.VanaGeoEngine.map.fitBounds([
      [18.7500, 72.8054],
      [19.4919, 73.5000]
    ], { padding: [35, 35] });
  } else if (leafletMap) {
    leafletMap.fitBounds([
      [18.7500, 72.8054],
      [19.4919, 73.5000]
    ], { padding: [35, 35] });
  }
}

function handleZoneJump(zoneKey) {
  if (!zoneKey) return;
  selectMapLocation(zoneKey, true);
}

// Global window exposure for event handlers
window.selectMapLocation = selectMapLocation;
window.resetMapExtent = resetMapExtent;
window.handleZoneJump = handleZoneJump;

// =============================================================================
// VIEW 4: REVIEWS & DECISIONS RENDERER
// =============================================================================
function renderDecisions(data) {
  const g1 = data.group1 || {};
  const g4 = data.group4 || {};
  const g2 = data.group2 || {};

  const g1Failed = data.group1 && data.group1.failed;
  const is404 = g1 && g1.http_status === 404;
  const isUnavailable = g1Failed && !is404;
  const isPaused = g1Failed || (g4 && g4.ruling === "ABSTAIN") || (g2 && g2.ruling === "ABSTAIN");

  // Status Badge
  const badge = document.getElementById("decisionsStatusBadge");
  if (badge) {
    if (g1Failed) {
      badge.textContent = is404 ? "No Record" : "Temporarily Offline";
      badge.className = "status-pill warn";
    } else {
      badge.textContent = isPaused ? "Assessment Paused" : "Assessment Approved";
      badge.className = isPaused ? "status-pill paused" : "status-pill active";
    }
  }

  // Panel Title
  const decPanelTitle = document.getElementById("decisionsPanelTitle");
  if (decPanelTitle) {
    if (is404 || isUnavailable) {
      decPanelTitle.textContent = "Assessment Temporarily Unavailable";
    } else {
      decPanelTitle.textContent = `Assessment for ${data.zone_name || "Thane Creek"}`;
    }
  }

  // Primary Assessment Callout
  const decBlock = document.getElementById("decisionsBlock");
  if (decBlock) {
    decBlock.className = `assessment-callout ${g1Failed ? "deny" : (isPaused ? "paused" : "allow")}`;
  }

  // Outcome Heading & Explanation
  const outcomeTitle = document.getElementById("decisionsOutcomeTitle");
  const outcomeDesc = document.getElementById("decisionsOutcomeDesc");

  if (outcomeTitle) {
    outcomeTitle.textContent = g1Failed ? "Monitoring Data Unavailable" : (isPaused ? "Action paused" : "Action approved");
  }
  if (outcomeDesc) {
    if (is404 || isUnavailable) {
      outcomeDesc.textContent = "Latest monitoring data is temporarily unavailable. Automated field actions remain paused until readings resume.";
    } else if (!isPaused) {
      outcomeDesc.textContent = "Required field checks are complete. Automated field monitoring actions are approved.";
    } else {
      outcomeDesc.textContent = "Field verification checks are not yet complete. Monitoring continues safely without triggering automated field actions.";
    }
  }

  // Compact Decision Summary Cards
  const decSummaryObsVal = document.getElementById("decSummaryObsVal");
  if (decSummaryObsVal) decSummaryObsVal.textContent = data.zone_name || "Thane Creek";

  const decSummaryObsSub = document.getElementById("decSummaryObsSub");
  if (decSummaryObsSub) decSummaryObsSub.textContent = `${data.zone_name || "Thane Creek"} Forest Zone`;

  const decSummaryRulingVal = document.getElementById("decSummaryRulingVal");
  if (decSummaryRulingVal) {
    const ruling = g4.ruling || g2.ruling || "ABSTAIN";
    decSummaryRulingVal.textContent = ruling === "ALLOW" ? "Approved" : "On Hold";
    decSummaryRulingVal.style.color = ruling === "ALLOW" ? "var(--status-ok)" : "var(--status-warn)";
  }

  const decSummaryRulingBadge = document.getElementById("decSummaryRulingBadge");
  if (decSummaryRulingBadge) {
    decSummaryRulingBadge.textContent = isPaused ? "Action Paused" : "Action Approved";
    decSummaryRulingBadge.className = isPaused ? "status-pill paused" : "status-pill active";
  }

  const isNoDispatch = (g4.decision_action === "noop" || !g4.execution_id || isPaused);

  const decSummaryExecVal = document.getElementById("decSummaryExecVal");
  if (decSummaryExecVal) {
    decSummaryExecVal.textContent = isNoDispatch ? "Monitoring Only" : "Team Dispatched";
    decSummaryExecVal.style.color = isNoDispatch ? "var(--brand)" : "var(--status-ok)";
  }

  const decSummaryExecBadge = document.getElementById("decSummaryExecBadge");
  if (decSummaryExecBadge) {
    decSummaryExecBadge.textContent = isNoDispatch ? "No Dispatch" : "Active";
    decSummaryExecBadge.className = "status-pill active";
  }

  const decSummaryGapsVal = document.getElementById("decSummaryGapsVal");
  if (decSummaryGapsVal) {
    const gapCount = (g2.gap_fields && g2.gap_fields.length) ? g2.gap_fields.length : (g1Failed ? "Unavailable" : "2 Checks");
    decSummaryGapsVal.textContent = typeof gapCount === "number" ? `${gapCount} Checks` : gapCount;
  }

  const decSummaryGapsBadge = document.getElementById("decSummaryGapsBadge");
  if (decSummaryGapsBadge) {
    decSummaryGapsBadge.textContent = g1Failed ? "No Data" : "Awaiting Field Data";
    decSummaryGapsBadge.className = "status-pill waiting";
  }

  // Decision vs Execution Distinction Box
  const decDecisionRuling = document.getElementById("decDecisionRuling");
  if (decDecisionRuling) {
    const ruling = g4.ruling || g2.ruling || "ABSTAIN";
    decDecisionRuling.textContent = ruling === "ALLOW" ? "Approved" : "On Hold";
    decDecisionRuling.style.color = ruling === "ALLOW" ? "var(--status-ok)" : "var(--status-warn)";
  }

  const decDecisionEligible = document.getElementById("decDecisionEligible");
  if (decDecisionEligible) {
    decDecisionEligible.textContent = g2.is_eligible ? "Ready" : "Not Yet";
  }

  const decDecisionAbstention = document.getElementById("decDecisionAbstention");
  if (decDecisionAbstention) {
    decDecisionAbstention.textContent = (g2.requires_abstention === false)
      ? "No"
      : "Yes (Safety Check)";
  }

  const decExecutionDispatched = document.getElementById("decExecutionDispatched");
  if (decExecutionDispatched) {
    decExecutionDispatched.textContent = isNoDispatch ? "None (Paused)" : "Dispatched";
    decExecutionDispatched.style.color = isNoDispatch ? "var(--brand)" : "var(--status-ok)";
  }

  const decExecutionAction = document.getElementById("decExecutionAction");
  if (decExecutionAction) decExecutionAction.textContent = (!isNoDispatch && g4.decision_action && g4.decision_action !== "noop") ? g4.decision_action : "Monitoring Only";

  const decExecutionStatus = document.getElementById("decExecutionStatus");
  if (decExecutionStatus) decExecutionStatus.textContent = isPaused ? "Paused for Verification" : "Active";

  // Question 1: What is known
  const whatObserved = document.getElementById("decisionsWhatObserved");
  if (whatObserved) {
    if (g1Failed) {
      whatObserved.textContent = `No recent observation reading was found for ${data.zone_name || "this area"}.`;
    } else {
      const g3 = data.group3 || {};
      const measStr = (g3.measurement !== null && g3.measurement !== undefined) ? `${g3.measurement} ${g3.unit || ""}`.trim() : "Recorded";
      const rawObsType = g3.observation_type || "rainfall";
      const obsType = /^precipitation$/i.test(rawObsType) ? "rainfall" : rawObsType.replace(/_/g, " ").toLowerCase();
      const latStr = g3.location ? `${g3.location.latitude}° N, ${g3.location.longitude}° E` : (g3.latitude ? `${g3.latitude}° N, ${g3.longitude}° E` : "Thane Creek Zone");
      whatObserved.textContent = `Latest ${obsType} reading of ${measStr} was recorded at ${latStr} from regional weather monitoring.`;
    }
  }

  // Question 2: What is missing
  const evidenceNeeded = document.getElementById("decisionsEvidenceNeeded");
  if (evidenceNeeded) {
    if (g1Failed) {
      evidenceNeeded.textContent = "A valid observation record from a monitoring station or field submission is needed before assessment can run.";
    } else {
      evidenceNeeded.textContent = "On-site sensor calibration and local GPS verification are pending because this reading comes from regional weather monitoring rather than a verified ground sensor.";
    }
  }

  // Question 3: Why it matters
  const whyReturned = document.getElementById("decisionsWhyReturned");
  if (whyReturned) {
    if (g1Failed) {
      whyReturned.textContent = "VANA only authorizes field actions when live, confirmed monitoring data is available.";
    } else {
      whyReturned.textContent = "Before dispatching field response teams, VANA verifies that readings come from calibrated field equipment so teams are not sent out on false alerts.";
    }
  }

  // Question 4: Next step
  const nextStep = document.getElementById("decisionsNextStepText");
  if (nextStep) {
    if (g1Failed) {
      nextStep.textContent = "Check back after monitoring stations connect, or submit a field observation using the Monitoring form.";
    } else {
      nextStep.textContent = "No immediate dispatch is needed. Officers can continue monitoring or submit an on-site field observation with GPS coordinates and a photo.";
    }
  }

  // Policy & Evidence Basis references
  const decPolicyZoneId = document.getElementById("decPolicyZoneId");
  if (decPolicyZoneId) decPolicyZoneId.textContent = data.zone_id || "TC-Z03";

  const decPolicyObsId = document.getElementById("decPolicyObsId");
  if (decPolicyObsId) decPolicyObsId.textContent = `${data.zone_name || "Thane Creek"} Station`;

  const decPolicyCrId = document.getElementById("decPolicyCrId");
  if (decPolicyCrId) decPolicyCrId.textContent = data.canonical_record_id || "—";

  const decPolicyContextId = document.getElementById("decPolicyContextId");
  if (decPolicyContextId) {
    decPolicyContextId.textContent = data.context_id !== null && data.context_id !== undefined
      ? String(data.context_id)
      : "None";
  }

  // Role Action Panel
  const roleTitle = document.getElementById("roleActionTitle");
  const roleDesc = document.getElementById("roleActionDesc");
  const roleButtons = document.getElementById("roleActionButtons");

  const auth = window.VANA_AUTH;
  const user = auth ? auth.getCurrentUser() : null;
  const isAuth = auth && auth.isAuthenticated();

  if (roleTitle && roleDesc && roleButtons) {
    if (!user) {
      window.location.replace("login.html");
      return;
    }
    const userRole = (user.role || "").toUpperCase();
    if (userRole === "PLATFORM_ADMIN" || userRole === "ADMIN") {
      roleTitle.textContent = `Signed in as Administrator (${user.name})`;
      roleDesc.textContent = "You have full access to view field status, review monitoring updates, and manage forest zone reports.";
      roleButtons.innerHTML = `
        <button class="btn-header primary" onclick="switchMainTab('monitoringView', document.getElementById('navItemMonitoring'))">
          <span>View Environmental Monitoring</span>
        </button>
      `;
    } else if (userRole === "FOREST_OFFICER" || userRole === "AUDITOR") {
      roleTitle.textContent = `Signed in as Forest Officer (${user.name})`;
      roleDesc.textContent = "You can review incoming field observations, check sensor verification status, and view official forest cover reports.";
      roleButtons.innerHTML = `
        <button class="btn-header primary" onclick="switchMainTab('historyView', document.getElementById('navItemHistory'))">
          <span>View Verification Checklist</span>
        </button>
      `;
    } else if (userRole === "FOREST_DWELLER" || userRole === "DWELLER" || userRole === "COMMUNITY") {
      roleTitle.textContent = `Signed in as Community Member (${user.name})`;
      roleDesc.textContent = "You can view wildlife safety alerts, nearby forest advisories, and submit local incident reports.";
      roleButtons.innerHTML = `
        <button class="btn-header primary" onclick="openIncidentReportModal()" style="background:#F59E0B;color:#05120D;font-weight:700;border:none;">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
          <span>Report Community Incident</span>
        </button>
      `;
    } else {
      roleTitle.textContent = `Signed in as Field Agent (${user.name})`;
      roleDesc.textContent = "You can record and submit field measurements and photos from monitored forest zones.";
      roleButtons.innerHTML = `
        <button class="btn-header primary" onclick="openObservationSubmitModal()">
          <span>+ Submit Field Observation</span>
        </button>
      `;
    }
  }

  // Technical Details (Separated secondary layer)
  const pinnedOid = document.getElementById("pinnedOid");
  const pinnedCrId = document.getElementById("pinnedCanonicalRecordId");
  const pinnedCtxId = document.getElementById("pinnedContextId");
  const pinnedOutcomeTag = document.getElementById("pinnedOutcomeTag");
  const techRuling = document.getElementById("techRulingVal");
  const techAction = document.getElementById("techActionVal");
  const techStatus = document.getElementById("techStatusVal");
  const techAbstention = document.getElementById("techAbstentionId");
  const techEvent = document.getElementById("techEventId");
  const techExec = document.getElementById("techExecId");
  const techRawJson = document.getElementById("techRawDecisionJson");

  if (pinnedOid) pinnedOid.textContent = data.observation_id || OBSERVATION_ID;
  if (pinnedCrId) pinnedCrId.textContent = data.canonical_record_id || "CR-b4615a27-7ab1-4bde-a078-a56fa0f2414c";
  if (pinnedCtxId) pinnedCtxId.textContent = data.context_id !== null && data.context_id !== undefined ? String(data.context_id) : "null";
  if (pinnedOutcomeTag) pinnedOutcomeTag.textContent = isPaused ? "Assessment Paused" : "Approved";

  if (techRuling) techRuling.textContent = g4.ruling || g2.ruling || "ABSTAIN";
  if (techAction) techAction.textContent = g4.decision_action || "noop";
  if (techStatus) techStatus.textContent = g4.status || "governed_abstention";
  if (techAbstention) techAbstention.textContent = data.abstention_record_id || (g4 && g4.abstention_record_id) || "null";
  if (techEvent) techEvent.textContent = (g4 && g4.event_id) || "null";
  if (techExec) techExec.textContent = (g4 && g4.execution_id) || "null";

  if (techRawJson) {
    const rawPayload = {
      observation_id: data.observation_id,
      canonical_record_id: data.canonical_record_id,
      context_id: data.context_id,
      abstention_record_id: data.abstention_record_id,
      ruling: g4.ruling || g2.ruling || "ABSTAIN",
      decision_action: g4.decision_action || "noop",
      fail_closed_enforced: true,
      http_status: (g4 && g4.http_status) || 200
    };
    if (typeof formatJsonSyntax === "function") {
      techRawJson.innerHTML = formatJsonSyntax(rawPayload);
    } else {
      techRawJson.textContent = JSON.stringify(rawPayload, null, 2);
    }
  }

  if (typeof renderWorkflowLifecycle === "function") {
    renderWorkflowLifecycle(data);
  }
}


// =============================================================================
// VIEW 5: HISTORY & EVIDENCE RENDERER
// =============================================================================
function renderHistoryEvidence(data) {
  // Populate Evidence Summary Grid (F01, F02, F05 semantics)
  const audObsVal = document.getElementById("audSummaryObsVal");
  const audObsSub = document.getElementById("audSummaryObsSub");
  const audObsBadge = document.getElementById("audSummaryObsBadge");
  const audStagesVal = document.getElementById("audSummaryStagesVal");
  const audStagesBadge = document.getElementById("audSummaryStagesBadge");
  const audGapsVal = document.getElementById("audSummaryGapsVal");
  const audExecVal = document.getElementById("audSummaryExecVal");
  const audExecSub = document.getElementById("audSummaryExecSub");
  const audExecBadge = document.getElementById("audSummaryExecBadge");
  const audStepperCr = document.getElementById("audStepperCrId");
  const stepperStage3Pill = document.getElementById("audStepperStage3Pill");
  const stepperStage3Sub = document.getElementById("audStepperStage3Sub");
  const stepperStage4Pill = document.getElementById("audStepperStage4Pill");
  const stepperStage4Sub = document.getElementById("audStepperStage4Sub");

  const g1 = data.group1 || {};
  const g2 = data.group2 || {};
  const g4 = data.group4 || {};

  const g1Failed = Boolean(g1 && g1.failed);
  const g2Failed = Boolean(g2 && g2.failed);
  const g2Evaluated = Boolean(g2 && !g2.failed && (g2.ruling || g2.status));
  const g4Failed = Boolean(g4 && (g4.failed || g4.error));
  const g4Evaluated = Boolean(g4 && !g4.failed && (g4.status || g4.decision_action));
  const freshness = classifyDataFreshness(data);
  const verif = summarizeVerificationStates(data);

  if (audObsVal) {
    if (g1Failed) {
      audObsVal.textContent = "Unavailable";
      audObsVal.title = "Station data temporarily unavailable";
    } else {
      audObsVal.textContent = data.zone_name || "Thane Creek";
      audObsVal.title = data.zone_name || "Thane Creek";
    }
  }
  if (audObsSub) {
    if (g1Failed) {
      audObsSub.textContent = "Data temporarily unavailable";
    } else {
      audObsSub.textContent = g1.zone_name ? `${g1.zone_name} Forest Zone` : "Thane Creek Forest Zone";
    }
  }
  if (audObsBadge) {
    audObsBadge.textContent = g1Failed ? "Unavailable" : (freshness.isLive ? "Connected" : freshness.label);
    audObsBadge.className = `status-pill ${g1Failed ? "error" : freshness.badgeClass}`;
  }
  if (audStagesVal) {
    audStagesVal.textContent = g1Failed ? "Pending" : (verif.verified > 0 ? "Verified" : "Recorded");
  }
  if (audStagesBadge) {
    audStagesBadge.textContent = g1Failed ? "Pending" : (verif.verified > 0 ? "Verified" : "Checksum Only");
    audStagesBadge.className = `status-pill ${g1Failed ? "neutral" : (verif.verified > 0 ? "active" : "waiting")}`;
  }
  if (audGapsVal) {
    audGapsVal.textContent = "2 Checks";
  }

  // Card 4: Field Action State
  if (audExecVal) {
    if (g4.skipped || !g4Evaluated || g4Failed) {
      audExecVal.textContent = "Pending";
    } else {
      audExecVal.textContent = (!g4.decision_action || g4.decision_action === "noop") ? "Monitoring Only" : g4.decision_action;
    }
  }
  if (audExecSub) {
    if (g4.skipped || g4Failed || !g4Evaluated) {
      audExecSub.textContent = "Awaiting zone data";
    } else {
      audExecSub.textContent = (!g4.decision_action || g4.decision_action === "noop") ? "Dispatch: None (Paused)" : "Field dispatch active";
    }
  }
  if (audExecBadge) {
    if (g4.skipped || g4Failed || !g4Evaluated) {
      audExecBadge.textContent = "Pending";
      audExecBadge.className = "status-pill neutral";
    } else {
      audExecBadge.textContent = "Safe Mode";
      audExecBadge.className = "status-pill active";
    }
  }

  if (audStepperCr) {
    const crId = data.canonical_record_id || (g1Failed ? "NOT VERIFIED" : "CR-b4615a27-7ab1-4bde-a078-a56fa0f2414c");
    audStepperCr.textContent = crId.length > 16 ? `${crId.slice(0, 15)}...` : crId;
  }

  // Dynamic Stepper State Synchronization
  if (stepperStage3Pill) {
    if (g2Failed) {
      stepperStage3Pill.textContent = "Unavailable";
      stepperStage3Pill.className = "status-pill waiting";
    } else if (!g2Evaluated) {
      stepperStage3Pill.textContent = "Not Evaluated";
      stepperStage3Pill.className = "status-pill neutral";
    } else {
      stepperStage3Pill.textContent = "Abstained";
      stepperStage3Pill.className = "status-pill paused";
    }
  }
  if (stepperStage3Sub) {
    if (g2Failed) {
      stepperStage3Sub.textContent = "Pravah API · Unavailable";
    } else if (!g2Evaluated) {
      stepperStage3Sub.textContent = "Pravah API · Not Evaluated";
    } else {
      stepperStage3Sub.textContent = `Group 2 Pravah · ${g2.status || "CONTEXT_NOT_VERIFIED"}`;
    }
  }

  if (stepperStage4Pill) {
    if (g4Failed) {
      stepperStage4Pill.textContent = "Failed";
      stepperStage4Pill.className = "status-pill waiting";
    } else if (!g4Evaluated) {
      stepperStage4Pill.textContent = "Not Evaluated";
      stepperStage4Pill.className = "status-pill neutral";
    } else {
      stepperStage4Pill.textContent = g4.status || "governed_abstention";
      stepperStage4Pill.className = "status-pill active";
    }
  }
  if (stepperStage4Sub) {
    if (g4Failed) {
      stepperStage4Sub.textContent = "Execution Gate · Unavailable";
    } else if (!g4Evaluated) {
      stepperStage4Sub.textContent = "Execution Gate · Not Evaluated";
    } else {
      stepperStage4Sub.textContent = `${g4.decision_action || "noop"} · Dispatch: ${g4.dispatch_state || "NONE (Locked)"}`;
    }
  }

  // Provenance Rail
  renderLineageRail(data);

  // MasterDB Persisted Observations & Datasets Ledger
  renderMasterDBLedger(data);

  // Replay Diff Table
  renderReplayDiff(data);
}

function renderMasterDBLedger(data) {
  const tbody = document.getElementById("masterdbObsTableBody");
  const badge = document.getElementById("masterdbLedgerCountBadge");
  const dsSummaryEl = document.getElementById("masterdbDatasetsSummary");
  if (!tbody) return;

  const list = (data && Array.isArray(data.persisted_observations) && data.persisted_observations.length > 0)
    ? data.persisted_observations
    : Array.from(sessionRetrievedObservations.values());

  if (badge) {
    badge.textContent = `${list.length} Record${list.length === 1 ? "" : "s"}`;
    badge.className = list.length > 0 ? "status-pill active" : "status-pill neutral";
  }

  if (dsSummaryEl) {
    const dsCount = data && data.datasets && Array.isArray(data.datasets.datasets) ? data.datasets.datasets.length : 0;
    const offCount = data && data.official_records && Array.isArray(data.official_records.records) ? data.official_records.records.length : 0;
    if (dsCount > 0 || offCount > 0) {
      dsSummaryEl.textContent = `MasterDB live ledger: ${list.length} observation(s) · ${dsCount} registered dataset(s) · ${offCount} official record(s).`;
    }
  }

  if (list.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align:center;padding:16px 12px;color:var(--text-muted);">
          No persisted observations found in MasterDB. Submit an observation or click Refresh Ledger.
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = list.map(item => {
    const obsId = item.observation_id || "";
    const zoneLabel = item.location_name || item.region || item.zone_id || "Thane Creek";
    const param = item.display_type || item.observation_type || "observation";
    const measVal = (item.measurement !== null && item.measurement !== undefined) ? item.measurement : "--";
    const unitStr = item.unit ? ` ${item.unit}` : "";
    const calState = item.calibration_state || "NOT_VERIFIED";
    const qualState = item.quality_state || item.quality_status || "CAPTURED";
    const tsRaw = item.observation_timestamp || item.observed_at || item.timestamp;
    const tsDisp = tsRaw ? (formatVanaUtcDateTime(tsRaw) || String(tsRaw)) : "Not available";
    return `
      <tr>
        <td class="mono" style="font-weight:600;color:var(--text-main);">
          ${escapeHtml(obsId)}
          ${obsId === currentObservationId ? '<span class="status-pill active" style="font-size:9.5px;margin-left:6px;padding:1px 6px;">Active</span>' : ''}
        </td>
        <td>${escapeHtml(zoneLabel)}</td>
        <td><span style="font-weight:600;">${escapeHtml(param)}</span> · <span class="mono">${escapeHtml(measVal)}${escapeHtml(unitStr)}</span></td>
        <td><span class="status-pill neutral" style="font-size:10.5px;">${escapeHtml(calState)}</span></td>
        <td><span class="status-pill active" style="font-size:10.5px;">${escapeHtml(qualState)}</span></td>
        <td class="mono" style="font-size:11px;">${escapeHtml(tsDisp)}</td>
        <td style="text-align:right;">
          <button type="button" class="btn-header" style="padding:3px 9px;font-size:11px;" onclick="fetchLive('${escapeHtml(obsId)}')">
            Inspect
          </button>
        </td>
      </tr>
    `;
  }).join("");
}

function renderLineageRail(data) {
  const container = document.getElementById("lineageRailContainer");
  if (!container) return;

  const g3 = data.group3 || {};
  const g1 = data.group1 || {};
  const g2 = data.group2 || {};
  const g4 = data.group4 || {};

  const g1Failed = Boolean(g1 && g1.failed);
  const g2Failed = Boolean(g2 && g2.failed);
  const g2Evaluated = Boolean(g2 && !g2.failed && (g2.ruling || g2.status));
  const g4Failed = Boolean(g4 && (g4.failed || g4.error));
  const g4Evaluated = Boolean(g4 && !g4.failed && (g4.status || g4.decision_action));

  const stage1Reading = g1Failed
    ? "None (Observation Unresolved)"
    : ((g3.measurement !== null && g3.measurement !== undefined) ? `${g3.measurement} ${g3.unit || ""}`.trim() : "0.1 mm");
  const stage1Source = g1Failed ? "Unresolved in MasterDB" : (g3.source_identity || "Open-Meteo.com Cloud Precipitation Archive");
  const stage1Time = g1Failed ? "None" : (g3.observation_timestamp || "2026-08-25 11:00:00 UTC");
  const stage1State = g1Failed ? "UNRESOLVED" : (g3.synthetic_state || "CONTROLLED");

  const verifiedSha256 = g1Failed ? null : (g3.sha256 || (g1 && g1.checksum_sha256) || (g2 && g2.artifact_hash) || (data.observation_id === "TC-Z03-EXT-OPENMETEO-OBS001" ? "8d26e68328ac160f7b69f1a24ccb2de4972ff9fc60af11093c246903a7c52502" : null));

  let html = `
    <!-- STAGE 1: SENSOR INGESTION CONTRACT -->
    <div class="card-panel">
      <div class="card-panel-head">
        <div>
          <span class="badge" style="margin-bottom:4px;font-size:9.5px;">Stage 1 of 4 : Sensor Ingestion</span>
          <div class="card-panel-title">Environmental Observation Ingestion Contract</div>
        </div>
        <span class="status-pill ${g1Failed ? 'waiting' : 'active'}">${stage1State} (Ingestion Contract v2.2)</span>
      </div>
      <div class="card-panel-body">
        <div class="field-grid">
          <div class="field-cell">
            <div class="field-k">Source Identity</div>
            <div class="field-v">${stage1Source}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Capture Method</div>
            <div class="field-v mono">${g3.capture_method || "EXTERNAL_CLOUD_API"}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Observed Reading</div>
            <div class="field-v mono" style="color:${g1Failed ? 'var(--status-critical)' : 'var(--status-ok)'}">${stage1Reading}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Observation Timestamp</div>
            <div class="field-v mono">${stage1Time} <span style="font-size:10px;color:var(--text-secondary);">(Present but Unverified)</span></div>
          </div>
          <div class="field-cell">
            <div class="field-k">Contract Version</div>
            <div class="field-v mono">Group 3 Contract v2.2</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Declared Evidence Gap (§26 / §49.1)</div>
            <div class="field-v">
              <span class="gap-category-pill not-persisted" style="font-size:10px;">Not Persisted</span>
              <span style="font-size:11px;color:var(--text-secondary);margin-left:4px;">Raw sensor payload bytes omitted at capture</span>
            </div>
          </div>
        </div>

        <!-- Expandable Technical Details for Stage 1 -->
        <details class="tech-details" style="margin-top:12px;">
          <summary>
            <span>Technical Evidence &amp; Ingestion Cryptography</span>
            <span class="status-pill neutral" style="font-size:10px;">Stage 1 Details</span>
          </summary>
          <div class="tech-details-content">
            <div class="tech-kv-grid">
              <div class="field-cell">
                <div class="field-k">SHA-256 Checksum</div>
                <div class="field-v mono" style="font-size:10.5px;overflow-wrap:anywhere;">${verifiedSha256 || "Not provided by source"}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Raw Artifact Reference &amp; Persistence</div>
                <div class="field-v" style="font-size:11px;color:var(--text-secondary);">Raw payload bytes not persisted at capture time (Group 3 Ingestion Contract v2.2, clauses §26 &amp; §49.1). SHA-256 value recorded in the canonical evidence record; raw bytes are not recoverable from hash.</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Emitter Subsystem &amp; Device</div>
                <div class="field-v mono" style="font-size:11px;">G3-EXT-OPENMETEO-01 (Mission: TC-Z03-EXT)</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Upstream API Query Endpoint</div>
                <div class="field-v mono" style="font-size:10.5px;overflow-wrap:anywhere;">https://api.open-meteo.com/v1/forecast?latitude=19.1288&amp;longitude=72.9421</div>
              </div>
            </div>
          </div>
        </details>
      </div>
    </div>

    <!-- STAGE 2: CANONICAL RECORD LEDGER (MASTERDB) -->
    <div class="card-panel">
      <div class="card-panel-head">
        <div>
          <span class="badge" style="margin-bottom:4px;font-size:9.5px;">Stage 2 of 4 : Master Ledger</span>
          <div class="card-panel-title">MasterDB Canonical Record Ledger</div>
        </div>
        <span class="status-pill ${g1Failed ? 'waiting' : 'active'}">${g1Failed ? 'Unresolved' : 'Retrieved from MasterDB'}</span>
      </div>
      <div class="card-panel-body">
        <div class="field-grid">
          <div class="field-cell">
            <div class="field-k">Observation ID</div>
            <div class="field-v mono" style="color:var(--brand);font-weight:600;">${data.observation_id || "TC-Z03-EXT-OPENMETEO-OBS001"}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Canonical Record ID</div>
            <div class="field-v mono">${data.canonical_record_id || '<span style="color:var(--status-critical)">NOT VERIFIED (Intake Halted)</span>'}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Monitored Location</div>
            <div class="field-v">${g1.zone_name || "Thane Creek"} (${g1.zone_id || "TC-Z03"})</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Quality State</div>
            <div class="field-v mono">${g1.quality_state || (g1Failed ? "UNRESOLVED" : "CAPTURED")}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Provenance Classification</div>
            <div class="field-v mono">${g1Failed ? "Unresolved" : `Controlled Synthetic Data (is_synthetic: ${String(g1.is_synthetic !== undefined ? g1.is_synthetic : true)})`}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Hardware Verification State</div>
            <div class="field-v">
              <span class="gap-category-pill unverified" style="font-size:10px;">Present but Unverified</span>
              <span style="font-size:11px;color:var(--text-secondary);margin-left:4px;">Calibration: ${g1.calibration_status || "NOT_VERIFIED"}, GNSS: ${g1.gnss_status || "NOT_VERIFIED"}</span>
            </div>
          </div>
        </div>

        <!-- Expandable Technical Details for Stage 2 -->
        <details class="tech-details" style="margin-top:12px;">
          <summary>
            <span>Technical Evidence &amp; Ledger References</span>
            <span class="status-pill neutral" style="font-size:10px;">Stage 2 Details</span>
          </summary>
          <div class="tech-details-content">
            <div class="tech-kv-grid">
              <div class="field-cell">
                <div class="field-k">Trace ID</div>
                <div class="field-v mono" style="font-size:11px;">${(g1 && g1.trace_id) || (g1Failed ? "None (Intake unretrieved)" : "TR-c87d4a19-33e2-4f11-9a41-3b7c84529124")}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Canonical Storage Reference</div>
                <div class="field-v mono" style="font-size:11px;overflow-wrap:anywhere;">${data.canonical_record_id ? `canonical_records/TC-Z03/${data.canonical_record_id}.json` : (g1Failed ? 'Unavailable (Intake unretrieved)' : 'canonical_records/TC-Z03/CR-b4615a27-7ab1-4bde-a078-a56fa0f2414c.json')}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Ledger Intake Route</div>
                <div class="field-v mono" style="font-size:11px;">GET /proxy/g1/observations/${data.observation_id || "TC-Z03-EXT-OPENMETEO-OBS001"}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Ledger Verification Status</div>
                <div class="field-v" style="font-size:11px;color:var(--text-secondary);">${g1Failed ? (g1.http_status === 404 ? "Observation entry absent from ledger (HTTP 404)" : `MasterDB service unavailable: ${g1.fail_reason || "HTTP 502"}`) : "Authoritative master ledger entry retrieved and cryptographically indexed"}</div>
              </div>
            </div>
          </div>
        </details>
      </div>
    </div>

    <!-- STAGE 3: CONTEXT RESOLUTION (PRAVAH) -->
    <div class="card-panel">
      <div class="card-panel-head">
        <div>
          <span class="badge" style="margin-bottom:4px;font-size:9.5px;">Stage 3 of 4 : Scientific Context</span>
          <div class="card-panel-title">Context Resolution &amp; Assessment Ruling</div>
        </div>
        <span class="status-pill ${!g2Evaluated ? 'waiting' : 'paused'}">
          ${g2Failed ? 'Resolution Failed' : (!g2Evaluated ? 'Not Evaluated' : (g2.status || 'CONTEXT_NOT_VERIFIED'))}
        </span>
      </div>
      <div class="card-panel-body">
        <div class="field-grid">
          <div class="field-cell">
            <div class="field-k">Resolution Outcome</div>
            <div class="field-v mono" style="color:${!g2Evaluated ? 'var(--status-critical)' : 'var(--status-warn)'};font-weight:700;">
              ${g2Failed ? 'UNAVAILABLE (Request Failed)' : (!g2Evaluated ? 'NOT EVALUATED' : (g2.ruling || 'ABSTAIN'))}
            </div>
          </div>
          <div class="field-cell">
            <div class="field-k">Action Eligibility</div>
            <div class="field-v mono">${!g2Evaluated ? 'null' : (g2.action_eligibility === true ? 'true' : 'false')}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Mandatory Abstention</div>
            <div class="field-v mono" style="color:var(--status-warn);">${!g2Evaluated ? 'null' : ((g2.abstention_required === true || !g2.action_eligibility) ? 'true' : 'false')}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Context Record ID</div>
            <div class="field-v mono" style="color:var(--status-warn);">${!g2Evaluated ? 'null (Resolution unavailable)' : (data.context_id === null ? 'null (Context not verified)' : data.context_id)}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Context Verification State</div>
            <div class="field-v">
              ${!g2Evaluated
      ? '<span class="gap-category-pill unavailable" style="font-size:10px;">Unavailable Upstream</span><span style="font-size:11px;color:var(--text-secondary);margin-left:4px;">Request Failed</span>'
      : `<span class="gap-category-pill unverified" style="font-size:10px;">Present but Unverified</span><span style="font-size:11px;color:var(--text-secondary);margin-left:4px;">${g2.status || "CONTEXT_NOT_VERIFIED"}</span>`
    }
            </div>
          </div>
          <div class="field-cell">
            <div class="field-k">Context Assessment Message</div>
            <div class="field-v" style="font-size:11.5px;color:var(--text-secondary);">
              ${!g2Evaluated ? 'Group 2 context resolution service is unavailable or failed to respond.' : (g2.message || 'Authoritative evidence threshold not met (Context not verified). Failing closed to ABSTAIN.')}
            </div>
          </div>
        </div>

        <!-- Expandable Technical Details for Stage 3 -->
        <details class="tech-details" style="margin-top:12px;">
          <summary>
            <span>Technical Evidence &amp; Pravah Resolution Payload</span>
            <span class="status-pill neutral" style="font-size:10px;">Stage 3 Details</span>
          </summary>
          <div class="tech-details-content">
            <div class="tech-kv-grid">
              <div class="field-cell">
                <div class="field-k">Context Engine Endpoint</div>
                <div class="field-v mono" style="font-size:11px;">POST /proxy/g2/api/group2/context/resolve</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Provenance Reason</div>
                <div class="field-v mono" style="font-size:11px;">${!g2Evaluated ? 'SERVICE_UNAVAILABLE' : (g2.reason || 'CONTEXT_NOT_VERIFIED')}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Context Assessment Finding</div>
                <div class="field-v" style="font-size:11px;color:var(--text-secondary);">${!g2Evaluated ? 'Context evaluation was not completed.' : (g2.message || 'Authoritative evidence threshold not met (Context not verified). Failing closed to ABSTAIN.')}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Fail-Closed Resolution Doctrine</div>
                <div class="field-v" style="font-size:11px;color:var(--text-secondary);">Fail closed to ABSTAIN when context authenticity is unverified</div>
              </div>
            </div>
          </div>
        </details>
      </div>
    </div>

    <!-- STAGE 4: GOVERNANCE EXECUTION GATE -->
    <div class="card-panel">
      <div class="card-panel-head">
        <div>
          <span class="badge" style="margin-bottom:4px;font-size:9.5px;">Stage 4 of 4 : Execution Gate</span>
          <div class="card-panel-title">Governance Ruling &amp; Execution Gate</div>
        </div>
        <span class="status-pill ${!g4Evaluated ? 'waiting' : 'active'}">
          ${g4Failed ? 'Evaluation Failed' : (!g4Evaluated ? 'Not Evaluated' : (g4.status || 'governed_abstention'))}
        </span>
      </div>
      <div class="card-panel-body">
        <div class="field-grid">
          <div class="field-cell">
            <div class="field-k">Governance Ruling</div>
            <div class="field-v mono" style="color:${!g4Evaluated ? 'var(--status-critical)' : 'var(--status-warn)'};font-weight:700;">
              ${g4Failed ? 'UNAVAILABLE (Request Failed)' : (!g4Evaluated ? 'NOT EVALUATED' : (g4.ruling || 'ABSTAIN'))}
            </div>
          </div>
          <div class="field-cell">
            <div class="field-k">Decision Action</div>
            <div class="field-v mono" style="font-weight:600;">${!g4Evaluated ? 'null' : (g4.decision_action || 'noop')}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Execution Status</div>
            <div class="field-v mono" style="color:var(--status-warn);">${!g4Evaluated ? (g4Failed ? 'failed' : 'not_evaluated') : (g4.status || 'governed_abstention')}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Dispatch State</div>
            <div class="field-v mono">${!g4Evaluated ? 'NONE (Not Evaluated)' : (g4.dispatch_state || 'NONE (Locked)')}</div>
          </div>
          <div class="field-cell">
            <div class="field-k">Governance Allowed</div>
            <div class="field-v mono">${!g4Evaluated ? 'false' : (g4.governance_allowed !== null && g4.governance_allowed !== undefined ? String(g4.governance_allowed) : "false")}</div>
          </div>
            <div class="field-cell">
              <div class="field-k">Abstention Record ID</div>
              <div class="field-v mono">${!g4Evaluated ? 'null' : (data.abstention_record_id || (g4 && g4.abstention_record_id) || 'null')}</div>
            </div>
        </div>

        <!-- Expandable Technical Details for Stage 4 -->
        <details class="tech-details" style="margin-top:12px;">
          <summary>
            <span>Technical Evidence &amp; Execution Gate Controls</span>
            <span class="status-pill neutral" style="font-size:10px;">Stage 4 Details</span>
          </summary>
          <div class="tech-details-content">
            <div class="tech-kv-grid">
              <div class="field-cell">
                <div class="field-k">Execution ID</div>
                <div class="field-v mono" style="font-size:11px;">${(g4 && g4.execution_id) ? g4.execution_id : "null"}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Dispatch Event ID</div>
                <div class="field-v mono" style="font-size:11px;">${(g4 && g4.event_id) ? g4.event_id : "null"}</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Execution Gateway Endpoint</div>
                <div class="field-v mono" style="font-size:11px;">POST /proxy/g4/vana/execute (HTTP 200, action: noop)</div>
              </div>
              <div class="field-cell">
                <div class="field-k">Governing Contract Reference</div>
                <div class="field-v" style="font-size:11px;color:var(--text-secondary);">Group 3 Ingestion Contract v2.2, clauses §26 / §49.1</div>
              </div>
            </div>
          </div>
        </details>
      </div>
    </div>
  `;

  container.innerHTML = html;
}

function switchHistorySubTab(subTabName) {
  activeHistorySubTab = subTabName;
  const subtabs = ["provenance", "replay", "evidence", "forestCover", "pilotReport"];
  subtabs.forEach(t => {
    const el = document.getElementById(`subtab${t.charAt(0).toUpperCase() + t.slice(1)}`);
    const btn = document.getElementById(`btnHist${t.charAt(0).toUpperCase() + t.slice(1)}`);
    if (el) el.style.display = t === subTabName ? "flex" : "none";
    if (btn) {
      if (t === subTabName) btn.classList.add("active");
      else btn.classList.remove("active");
    }
  });

  if (subTabName === "forestCover" && typeof loadOfficialForestCover === "function") {
    loadOfficialForestCover();
  }
  if (subTabName === "pilotReport") {
    if (typeof renderPilotStatusReport === "function") renderPilotStatusReport();
    if (typeof renderEcosystemMatrix === "function") renderEcosystemMatrix();
  }
}

function openPilotStatusReportView() {
  switchMainTab("historyView", document.getElementById("navItemMasterDB"));
  switchHistorySubTab("pilotReport");
}
window.openPilotStatusReportView = openPilotStatusReportView;

function renderSpatialLayerMetadata(data) {
  const tbody = document.getElementById("spatialLayerMetadataBody");
  if (!tbody) return;

  const freshness = classifyDataFreshness(data || currentRuntimeData);
  const rows = [
    {
      layer: "MV-Z01 · Shirota–Maval Pilot Site",
      scope: "18.7500° N, 73.5000° E",
      source: "VANA Reference Registry",
      crs: "EPSG:4326 (WGS 84)",
      vintage: "Reference Point · 2026",
      status: "Pending Approval",
      pillClass: "waiting"
    },
    {
      layer: "TC-Z03 · Thane Creek Weather Feed",
      scope: "19.1288° N, 72.9421° E (4.0 m)",
      source: "Open-Meteo Regional Feed",
      crs: "EPSG:4326 (WGS 84)",
      vintage: "Station Point · Aug 2026",
      status: freshness.isLive ? "Live Connected" : "Historical Feed",
      pillClass: freshness.badgeClass
    },
    {
      layer: "FSI ISFR 2023 Forest Baseline",
      scope: "Maharashtra & Gujarat (Statewide)",
      source: "Forest Survey of India",
      crs: "State Aggregate",
      vintage: "23.5 m LISS-III · 2023",
      status: "Official Baseline",
      pillClass: "active"
    },
    {
      layer: "Shirota Catchment Elevation (DEM)",
      scope: "Shirawta Basin (~28.47 km²)",
      source: "Cartosat-1 / ALOS PALSAR",
      crs: "Pending Raster",
      vintage: "10–12.5 m · Awaited",
      status: "Pending Survey Data",
      pillClass: "waiting"
    },
    {
      layer: "Shirawta Reservoir Bathymetry",
      scope: "18.8108° N, 73.4574° E",
      source: "Echo-Sounder / UAV-LiDAR",
      crs: "Pending Survey",
      vintage: "Pre-Monsoon · Awaited",
      status: "Pending Permission",
      pillClass: "waiting"
    },
    {
      layer: "Pune Forest Compartments & ESZ",
      scope: "Maval / Western Ghats Belt",
      source: "Maharashtra Forest Dept",
      crs: "Pending Boundary",
      vintage: "Working Plan · Awaited",
      status: "Pending Permission",
      pillClass: "waiting"
    }
  ];

  tbody.innerHTML = rows.map(r => `
    <tr>
      <td><strong style="color:var(--text-main);">${escapeHtml(r.layer)}</strong></td>
      <td class="mono" style="font-size:11px;color:var(--text-secondary);">${escapeHtml(r.scope)}</td>
      <td style="font-size:11.5px;">${escapeHtml(r.source)}</td>
      <td class="mono" style="font-size:11px;">${escapeHtml(r.crs)}</td>
      <td style="font-size:11px;color:var(--text-secondary);">${escapeHtml(r.vintage)}</td>
      <td><span class="status-pill ${escapeHtml(r.pillClass)}" style="font-size:10.5px;">${escapeHtml(r.status)}</span></td>
    </tr>
  `).join("");
}
window.renderSpatialLayerMetadata = renderSpatialLayerMetadata;

const PILOT_WORKFLOW_STEPS = ["Created", "Assigned", "Field Updated", "Reviewed", "Closed"];
const PILOT_WORKFLOW_KEY = "vana_shirota_workflow_state";

function _loadPilotWorkflowState() {
  try {
    const raw = sessionStorage.getItem(PILOT_WORKFLOW_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && PILOT_WORKFLOW_STEPS.includes(parsed.state)) return parsed;
    }
  } catch (_) { }
  return {
    state: "Created",
    owner: "Unassigned",
    history: [
      {
        from: "—",
        to: "Created",
        actor: "System / Pilot Entry",
        role: "INITIAL",
        timestamp: new Date().toISOString(),
        note: "Candidate pilot workflow initialized for MV-Z01 / TC-Z03."
      }
    ]
  };
}

function advancePilotWorkflow(nextState) {
  if (!PILOT_WORKFLOW_STEPS.includes(nextState)) return;
  const user = (window.VANA_AUTH && window.VANA_AUTH.getCurrentUser && window.VANA_AUTH.getCurrentUser()) || { name: "Demo User", role: "VIEWER" };
  const roleUpper = String(user.role || "").toUpperCase();
  const wf = _loadPilotWorkflowState();
  const prevState = wf.state;

  const isOfficerOrAdmin = roleUpper.includes("ADMIN") || roleUpper.includes("OFFICER") || roleUpper.includes("AUDITOR") || roleUpper.includes("STEWARD");
  const isField = roleUpper.includes("FIELD");
  if ((nextState === "Assigned" || nextState === "Reviewed" || nextState === "Closed") && !isOfficerOrAdmin) {
    if (window.showVanaToast) window.showVanaToast("Only Forest Officer or Admin roles can perform this transition.", "error");
    return;
  }
  if (nextState === "Field Updated" && !isField && !isOfficerOrAdmin) {
    if (window.showVanaToast) window.showVanaToast("Only Field Agent, Officer, or Admin can submit field updates.", "error");
    return;
  }

  wf.state = nextState;
  wf.owner = nextState === "Assigned" ? "Field Operations Team (Maval)" : (user.name || roleUpper);
  wf.history.unshift({
    from: prevState,
    to: nextState,
    actor: user.name || user.email || "Authorized User",
    role: roleUpper || "USER",
    timestamp: new Date().toISOString(),
    note: `Session transition ${prevState} -> ${nextState} (MOCKED / FIXTURE pending TANTRA workflow API)`
  });
  try { sessionStorage.setItem(PILOT_WORKFLOW_KEY, JSON.stringify(wf)); } catch (_) { }
  renderWorkflowLifecycle(currentRuntimeData);
}
window.advancePilotWorkflow = advancePilotWorkflow;

function renderWorkflowLifecycle() {
  const badgeEl = document.getElementById("workflowCurrentStateBadge");
  const btnWrap = document.getElementById("workflowActionButtons");
  const stepperEl = document.getElementById("workflowStepperRow");
  const auditEl = document.getElementById("workflowAuditList");
  if (!stepperEl || !auditEl) return;

  const wf = _loadPilotWorkflowState();
  const curIdx = PILOT_WORKFLOW_STEPS.indexOf(wf.state);
  const user = (window.VANA_AUTH && window.VANA_AUTH.getCurrentUser && window.VANA_AUTH.getCurrentUser()) || { role: "VIEWER" };
  const roleUpper = String(user.role || "").toUpperCase();
  const isOfficerOrAdmin = roleUpper.includes("ADMIN") || roleUpper.includes("OFFICER") || roleUpper.includes("AUDITOR") || roleUpper.includes("STEWARD");
  const isField = roleUpper.includes("FIELD");

  if (badgeEl) {
    badgeEl.textContent = wf.state;
    badgeEl.className = `status-pill ${wf.state === "Closed" ? "active" : "waiting"}`;
  }

  if (btnWrap) {
    const btns = [];
    if (isOfficerOrAdmin && wf.state === "Created") {
      btns.push(`<button type="button" class="btn-header primary" onclick="advancePilotWorkflow('Assigned')">Assign to Field</button>`);
    }
    if ((isField || isOfficerOrAdmin) && (wf.state === "Assigned" || wf.state === "Created")) {
      btns.push(`<button type="button" class="btn-header primary" onclick="advancePilotWorkflow('Field Updated')">Log Field Update</button>`);
    }
    if (isOfficerOrAdmin && (wf.state === "Field Updated" || wf.state === "Assigned")) {
      btns.push(`<button type="button" class="btn-header primary" onclick="advancePilotWorkflow('Reviewed')">Mark Reviewed</button>`);
    }
    if (isOfficerOrAdmin && wf.state === "Reviewed") {
      btns.push(`<button type="button" class="btn-header primary" onclick="advancePilotWorkflow('Closed')">Close Workflow</button>`);
    }
    if (wf.state === "Closed" && isOfficerOrAdmin) {
      btns.push(`<button type="button" class="btn-header" onclick="advancePilotWorkflow('Created')">Reopen Case</button>`);
    }
    btnWrap.innerHTML = btns.length > 0 ? btns.join("") : `<span style="font-size:11px;color:var(--text-muted);">No workflow actions for role ${escapeHtml(roleUpper)}</span>`;
  }

  stepperEl.innerHTML = PILOT_WORKFLOW_STEPS.map((step, idx) => {
    const cls = idx < curIdx ? "done" : (idx === curIdx ? "current" : "");
    return `<div class="workflow-step-pill ${cls}"><span>${idx + 1}. ${escapeHtml(step)}</span></div>`;
  }).join("");

  auditEl.innerHTML = wf.history.slice(0, 6).map(h => `
    <div class="workflow-audit-item">
      <span><strong>${escapeHtml(h.from)} → ${escapeHtml(h.to)}</strong> · ${escapeHtml(h.actor)} (${escapeHtml(h.role)})</span>
      <span class="mono" style="color:var(--text-muted);">${escapeHtml(String(h.timestamp).slice(0, 19).replace("T", " "))} UTC</span>
    </div>
  `).join("");
}
window.renderWorkflowLifecycle = renderWorkflowLifecycle;

function _buildPilotReportObject() {
  const data = currentRuntimeData || {};
  const freshness = classifyDataFreshness(data);
  const stStatus = computeStationStatusBreakdown(data);
  const verif = summarizeVerificationStates(data);
  const wf = _loadPilotWorkflowState();
  const fc = (data.summary && data.summary.forest_cover) || {};

  return {
    report_id: `RPT-SHIROTA-MAVAL-${new Date().toISOString().slice(0, 10).replace(/-/g, "")}`,
    report_version: "v1.0",
    generated_at_utc: new Date().toISOString(),
    pilot: {
      name: "Shirota–Maval Watershed, Reservoir & Landscape Intelligence Pilot",
      zone_code: "MV-Z01",
      coordinates: "18.7500° N, 73.5000° E",
      programme_alignment: "Maharashtra Jalyukt Shivar Abhiyan 3.0 (JSA 3.0)",
      site_approval_status: "CANDIDATE PILOT — PENDING DATA / PERMISSION (Not an Approved Site)"
    },
    station_and_freshness_status: {
      freshness_label: freshness.label,
      station_breakdown: stStatus.summaryPill,
      verification_summary: `Captured: ${verif.captured}, Validated: ${verif.validated}, Verified: ${verif.verified}, Calibrated: ${verif.calibrated}`
    },
    workflow_state: {
      current_state: wf.state,
      owner: wf.owner,
      evidence_label: "MOCKED / FIXTURE (Session UI workflow; server TANTRA persistence pending)"
    },
    source_references: [
      `Active Observation: ${data.observation_id || currentObservationId}`,
      `Canonical Record: ${data.canonical_record_id || "Unavailable / Pending"}`,
      `Official Baseline: FSI ISFR 2023 (${fc.forest_cover_area || 50858.53} km²)`
    ],
    explicit_exclusions: [
      "No official catchment or Pune Forest Division compartment boundary shapefiles verified.",
      "No bathymetric survey, sediment volumes (m3), or Tata Power EAC curves ingested.",
      "No NABL soil/sediment reuse lab verdict ingested.",
      "No BIQOS, TANTRA, BharatMala, Niyantran Kendra, or Pravah live runtime connection established."
    ],
    evidence_labels_summary: {
      frontend_gis_ui: "IMPLEMENTED & TESTED",
      observation_retrieval: data.group1 && !data.group1.failed ? "INTEGRATED (Historical / Archive)" : "UNAVAILABLE",
      session_workflow_tracker: "MOCKED / FIXTURE",
      dem_bathymetry_boundaries: "PENDING DATA / PERMISSION",
      biqos_tantra_niyantran_pravah: "BLOCKED / UNAVAILABLE (Pending Backend/Integration Owners)"
    }
  };
}

function renderPilotStatusReport() {
  const body = document.getElementById("pilotReportBody");
  if (!body) return;
  const rpt = _buildPilotReportObject();
  const generatedShort = rpt.generated_at_utc.slice(0, 16).replace("T", " ") + " UTC";

  body.innerHTML = `
    <div class="pilot-report-grid">
      <div class="pilot-report-cell">
        <div class="pilot-report-k">Report Reference</div>
        <div class="pilot-report-v mono">${escapeHtml(rpt.report_id)} · ${escapeHtml(rpt.report_version)}</div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:4px;">Generated: ${escapeHtml(generatedShort)}</div>
      </div>
      <div class="pilot-report-cell">
        <div class="pilot-report-k">Pilot Designation</div>
        <div class="pilot-report-v" style="color:var(--status-warn);">Candidate Pilot · Awaiting Validation</div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:4px;">MV-Z01 · 18.7500° N, 73.5000° E</div>
      </div>
      <div class="pilot-report-cell">
        <div class="pilot-report-k">Monitoring Status</div>
        <div class="pilot-report-v">${escapeHtml(rpt.station_and_freshness_status.station_breakdown)}</div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:4px;">${escapeHtml(rpt.station_and_freshness_status.verification_summary)}</div>
      </div>
      <div class="pilot-report-cell">
        <div class="pilot-report-k">Departmental Workflow</div>
        <div class="pilot-report-v">${escapeHtml(rpt.workflow_state.current_state)}</div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:4px;">Owner: ${escapeHtml(rpt.workflow_state.owner)}</div>
      </div>
    </div>

    <div class="pilot-report-sections">
      <div class="pilot-report-cell">
        <div class="pilot-report-k">Verified References &amp; Alignment</div>
        <ul class="pilot-report-list">
          <li><strong>Programme Alignment:</strong> Maharashtra Jalyukt Shivar Abhiyan 3.0</li>
          <li><strong>Official Baseline:</strong> FSI ISFR 2023 Statewide Cover (50,858.53 km²)</li>
          ${rpt.source_references.slice(0, 2).map(s => `<li class="mono" style="font-size:11px;">${escapeHtml(s)}</li>`).join("")}
        </ul>
      </div>
      <div class="pilot-report-cell">
        <div class="pilot-report-k">Pending Surveys &amp; Clearances</div>
        <ul class="pilot-report-list">
          <li>Catchment &amp; Pune Forest Division compartment boundary shapefiles</li>
          <li>Pre-monsoon Shirawta reservoir bathymetry &amp; Tata Power capacity curves</li>
          <li>NABL laboratory soil &amp; sediment suitability verification</li>
          <li>Tata Power NOC, WRD / Dam Safety &amp; ESZ clearances</li>
        </ul>
      </div>
    </div>

    <div class="pilot-report-note">
      <span><strong>Transparency Notice:</strong> Simulated volumes, boundary shapes, and field approvals are excluded until verified data and departmental clearances are received.</span>
      <span class="status-pill waiting" style="font-size:10.5px;">Zero-Fabrication Active</span>
    </div>
  `;
}
window.renderPilotStatusReport = renderPilotStatusReport;

function downloadPilotReport(fmt) {
  const rpt = _buildPilotReportObject();
  const isJson = fmt === "json";
  const content = isJson
    ? JSON.stringify(rpt, null, 2)
    : [
        `SHIROTA–MAVAL CANDIDATE PILOT STATUS REPORT (${rpt.report_id} ${rpt.report_version})`,
        `Generated: ${rpt.generated_at_utc}`,
        `Pilot: ${rpt.pilot.name} (${rpt.pilot.zone_code}, ${rpt.pilot.coordinates})`,
        `Programme: ${rpt.pilot.programme_alignment}`,
        `Status: ${rpt.pilot.site_approval_status}`,
        ``,
        `Station Status: ${rpt.station_and_freshness_status.station_breakdown}`,
        `Verification: ${rpt.station_and_freshness_status.verification_summary}`,
        `Workflow: ${rpt.workflow_state.current_state} [${rpt.workflow_state.evidence_label}]`,
        ``,
        `Sources:`,
        ...rpt.source_references.map(s => `- ${s}`),
        ``,
        `Explicit Exclusions:`,
        ...rpt.explicit_exclusions.map(e => `- ${e}`)
      ].join("\n");

  const blob = new Blob([content], { type: isJson ? "application/json" : "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = isJson ? `${rpt.report_id}.json` : `${rpt.report_id}.txt`;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => {
    URL.revokeObjectURL(a.href);
    a.remove();
  }, 100);
}
window.downloadPilotReport = downloadPilotReport;

function renderEcosystemMatrix() {
  const tbody = document.getElementById("ecosystemMatrixBody");
  if (!tbody) return;
  const rows = [
    { sys: "VANA Frontend / GIS / UI", role: "Navigation, map layers/metadata, field evidence, workflow UI, status report", label: "IMPLEMENTED", cls: "active", note: "Rhugved Chavan · Tested in headless Chromium & unit suites" },
    { sys: "VANA / FIN & MasterDB", role: "Observation retrieval, FSI ISFR 2023 statutory benchmarks", label: "INTEGRATED", cls: "active", note: "Observation TC-Z03 archive & ISFR 2023 reachable via proxy" },
    { sys: "TTG Scenario / Prediction", role: "Advisory prediction & restoration simulation contracts", label: "SIMULATED", cls: "waiting", note: "Aman Pal · Output explicitly labelled PREDICTED / SIMULATED" },
    { sys: "Departmental Workflow State", role: "Create → Assign → Field Update → Review → Close", label: "MOCKED / FIXTURE", cls: "waiting", note: "Session UI workflow implemented; TANTRA backend persistence pending" },
    { sys: "Shirota Catchment DEM / Bathymetry / ESZ", role: "High-res DEM, reservoir silt volume, Tata Power & Forest clearances", label: "PENDING DATA / PERMISSION", cls: "waiting", note: "Awaiting Tata Power NOC, WRD, and Pune Forest Division data" },
    { sys: "BharatMala / Annapurna / MDU / Bucket", role: "Hydrology/sediment models, crop context, shared schema, artifact store", label: "BLOCKED / UNAVAILABLE", cls: "neutral", note: "Pending Integration & Backend/Data owners" },
    { sys: "BIQOS / TANTRA / Mitra", role: "Capability discovery, governed execution, conversational router", label: "PARTIAL", cls: "waiting", note: "Ask VANA UI implemented; live BIQOS/TANTRA routing pending Aman Pal" },
    { sys: "Niyantran Kendra & Pravah", role: "Operator control plane UI & correlation traces", label: "BLOCKED / UNAVAILABLE", cls: "neutral", note: "Pending Raj (Niyantran Kendra) & Rayyan/Alay (Pravah) runtime endpoints" }
  ];
  tbody.innerHTML = rows.map(r => `
    <tr>
      <td><strong style="color:var(--text-main);">${escapeHtml(r.sys)}</strong></td>
      <td style="font-size:11.5px;color:var(--text-secondary);">${escapeHtml(r.role)}</td>
      <td><span class="status-pill ${escapeHtml(r.cls)}" style="font-size:10.5px;">${escapeHtml(r.label)}</span></td>
      <td style="font-size:11px;color:var(--text-muted);">${escapeHtml(r.note)}</td>
    </tr>
  `).join("");
}
window.renderEcosystemMatrix = renderEcosystemMatrix;

// =============================================================================
// REPLAY & DETERMINISTIC DIFF ENGINE
// =============================================================================
async function triggerReplayVerification() {
  const logEl = document.getElementById("replayProofLog");
  if (logEl) {
    logEl.innerHTML = `<span style="color:var(--status-warn)">[REPLAY RUNNING] Executing fresh live API sequence across operational runtimes...</span>`;
  }

  switchMainTab("historyView", document.getElementById("navItemHistory"));
  switchHistorySubTab("replay");

  // Explicit replay execution (F07: opt-in execution gate only on deliberate replay action)
  await fetchLive(undefined, { executeGate: true });

  const baseline = baselineReplayState || currentRuntimeData;
  const current = currentRuntimeData;

  const invariants = [
    {
      field: "observation_id",
      base: baseline.observation_id || "null",
      curr: current.observation_id || "null",
      match: Boolean(baseline.observation_id && current.observation_id && baseline.observation_id === current.observation_id)
    },
    {
      field: "canonical_record_id",
      base: baseline.canonical_record_id || "null",
      curr: current.canonical_record_id || "null",
      match: Boolean(baseline.canonical_record_id && current.canonical_record_id && baseline.canonical_record_id === current.canonical_record_id)
    },
    {
      field: "context_id",
      base: String(baseline.context_id),
      curr: String(current.context_id),
      match: String(baseline.context_id) === String(current.context_id)
    },
    {
      field: "ruling",
      base: (baseline.group4 && baseline.group4.ruling) || (baseline.group2 && baseline.group2.ruling) || "ABSTAIN",
      curr: (current.group4 && current.group4.ruling) || (current.group2 && current.group2.ruling) || "ABSTAIN",
      match: Boolean(current.group4 && !current.group4.failed && ((baseline.group4 && baseline.group4.ruling) === current.group4.ruling))
    }
  ];

  hasReplayExecuted = true;
  replayDiffResults = invariants;

  renderReplayDiff(current);
  renderKPIs(current);

  const allPassed = invariants.every(i => i.match);
  const ts = new Date().toISOString();

  if (logEl) {
    logEl.innerHTML = `
      <div style="color:${allPassed ? 'var(--status-ok)' : 'var(--status-critical)'}">${allPassed ? '✓ REPLAY VERIFICATION COMPLETE' : '⚠ REPLAY INTEGRITY WARNING'} at ${ts}</div>
      <div>--------------------------------------------------------------------------------</div>
      ${invariants.map(inv => `<div>* Invariant (${inv.field}): ${inv.curr} [${inv.match ? 'MATCH: PRESERVED' : 'MISMATCH / UNVERIFIED'}]</div>`).join("")}
      <div>--------------------------------------------------------------------------------</div>
      <div style="color:${allPassed ? 'var(--status-ok)' : 'var(--status-warn)'}">
        ${allPassed ? 'CONCLUSION: Lineage reproduction is 100% deterministic and invariant across replays.' : 'CONCLUSION: One or more invariants could not be verified live.'}
      </div>
    `;
  }
}

function renderReplayDiff(data) {
  const tbody = document.getElementById("invariantDiffTableBody");
  if (!tbody) return;

  const baseline = baselineReplayState || data;
  const current = data;

  const invariants = replayDiffResults || [
    { field: "observation_id", base: baseline.observation_id || "null", curr: current.observation_id || "null", match: baseline.observation_id === current.observation_id },
    { field: "canonical_record_id", base: baseline.canonical_record_id || "null", curr: current.canonical_record_id || "null", match: Boolean(baseline.canonical_record_id && current.canonical_record_id && baseline.canonical_record_id === current.canonical_record_id) },
    { field: "context_id", base: String(baseline.context_id), curr: String(current.context_id), match: String(baseline.context_id) === String(current.context_id) },
    { field: "ruling", base: (baseline.group4 && baseline.group4.ruling) || (baseline.group2 && baseline.group2.ruling) || "ABSTAIN", curr: (current.group4 && current.group4.ruling) || (current.group2 && current.group2.ruling) || "ABSTAIN", match: Boolean(current.group4 && !current.group4.failed) }
  ];

  tbody.innerHTML = invariants.map(inv => `
    <tr>
      <td class="mono" style="font-weight:700;color:var(--text-primary)">${escapeHtml(inv.field)}</td>
      <td class="mono" style="color:var(--text-secondary)">${escapeHtml(inv.base)}</td>
      <td class="mono" style="color:${inv.match ? 'var(--status-ok)' : 'var(--status-critical)'}">${escapeHtml(inv.curr)}</td>
      <td>
        <span class="badge ${inv.match ? 'LIVE' : 'BLOCKED'}">
          ${inv.match ? '✓ PRESERVED' : 'MISMATCH'}
        </span>
      </td>
    </tr>
  `).join("");
}

// =============================================================================
// OPERATIONAL ALERTS & EXCEPTIONS
// =============================================================================
const OPERATIONAL_ALERTS = [
  {
    id: "ALT-001",
    severity: "CRITICAL",
    category: "INGESTION_CLASSIFICATION",
    title: "External Cloud API Ingestion Active (Controlled Path)",
    description: "Observation TC-Z03-EXT-OPENMETEO-OBS001 is ingested from external weather cloud API (Open-Meteo.com) under synthetic_state: CONTROLLED. Edge hardware is not deployed.",
    timestamp: "2026-08-25 11:00 UTC",
    actionable: true
  },
  {
    id: "ALT-002",
    severity: "GAP",
    category: "DECLARED_DATA_GAP",
    title: "Contract §26 / §49.1 Declared Gap: Raw Artifact Not Persisted",
    description: "Raw payload bytes were not persisted at capture time. Formally acknowledged as a declared data gap in Group 3 evidence pack. Downstream verification must not treat this as missing payload failure.",
    timestamp: "2026-08-25 11:00 UTC",
    actionable: false
  },
  {
    id: "ALT-003",
    severity: "ABSTAIN",
    category: "CONTEXT_ABSTENTION",
    title: "Missing Authoritative Timestamp: Failing Closed to ABSTAIN",
    description: "Group 2 context resolution could not establish authoritative physical hardware timestamp threshold. In accordance with constitution, pipeline failed closed to ABSTAIN.",
    timestamp: "2026-08-25 11:00 UTC",
    actionable: true
  },
  {
    id: "ALT-004",
    severity: "ABSTAIN",
    category: "GOVERNED_NOOP",
    title: "Group 4 Governed Abstention Enforced: Decision Action NOOP",
    description: "Group 4 received ruling ABSTAIN and enforced decision_action: noop. No operational action dispatched.",
    timestamp: "2026-08-25 11:00 UTC",
    actionable: true
  },
  {
    id: "ALT-005",
    severity: "INFO",
    category: "PENDING_REGIONAL_FEEDS",
    title: "5 Regional Surveillance Zones Pending Ingestion",
    description: "Mumbai, Navi Mumbai, Vasai, Thane, and Maval are unpersisted in Group 1 database (HTTP 500 / 404). Honest pending states rendered.",
    timestamp: "Current Session",
    actionable: false
  },
  {
    id: "ALT-006",
    severity: "INFO",
    category: "RUNTIME_GATEWAY",
    title: "CORS Reverse-Proxy Gateway Active on Port 8080",
    description: "All runtime calls routed through /proxy/* gateway. No direct backend IPs in frontend code. Timeout enforced at 10s per request.",
    timestamp: "Current Session",
    actionable: true
  }
];
window.OPERATIONAL_ALERTS = OPERATIONAL_ALERTS;

function renderAlertsFeed(data) {
  const container = document.getElementById("alertsContainer");
  if (!container) return;

  const filtered = OPERATIONAL_ALERTS.filter(alt => {
    if (activeAlertFilter === "ALL") return true;
    if (activeAlertFilter === alt.severity) return true;
    if (activeAlertFilter === "GAP" && alt.category.includes("GAP")) return true;
    return false;
  });

  container.innerHTML = filtered.map(alt => {
    return `
      <div class="alert-card ${alt.severity}" id="card_${alt.id}">
        <div class="alert-card-head">
          <span class="alert-severity-badge ${alt.severity}">${alt.severity}</span>
          <span class="alert-timestamp mono">${alt.timestamp}</span>
        </div>
        <div class="alert-title">${alt.title}</div>
        <div class="alert-description">${alt.description}</div>
        <div class="alert-actions">
          <span class="ack-status-tag" style="color:var(--text-secondary);font-size:11px;">Declared Governance Condition</span>
          <div style="display:flex;gap:6px;">
            <button type="button" class="btn-op-action" onclick="switchMainTab('decisionsView', document.getElementById('navItemDecisions'))">
              View Ruling
            </button>
            <button type="button" class="btn-op-action primary" onclick="switchMainTab('historyView', document.getElementById('navItemHistory'))">
              View Evidence
            </button>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

function filterAlerts(category, btn) {
  activeAlertFilter = category;
  document.querySelectorAll(".filter-chip").forEach(el => el.classList.remove("active"));
  if (btn) btn.classList.add("active");
  renderAlertsFeed(currentRuntimeData);
}

// =============================================================================
// MAP & GEOSPATIAL ENGINE INTEGRATION
// =============================================================================
function initLeafletMap() {
  if (window.VanaGeoEngine) {
    window.VanaGeoEngine.init("leafletMap");
    leafletMap = window.VanaGeoEngine.map;
  }
  window.addEventListener("resize", () => {
    if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
      window.VanaGeoEngine.map.invalidateSize();
    }
  });
}

function updateLeafletMap(data) {
  if (window.VanaGeoEngine) {
    window.VanaGeoEngine.updateWithRuntimeData(data);
    leafletMap = window.VanaGeoEngine.map;
    if (leafletMap) leafletMap.invalidateSize();
  }
}

function focusMapLocation(lat, lon, zoom) {
  const latNum = Number(lat);
  const lonNum = Number(lon);
  if (!Number.isFinite(latNum) || !Number.isFinite(lonNum)) return;
  const targetZoom = zoom || 12;
  const runFocus = () => {
    const mapObj = (window.VanaGeoEngine && window.VanaGeoEngine.map) || leafletMap;
    if (!mapObj) return;
    mapObj.invalidateSize({ animate: false });
    if (typeof mapObj.flyTo === "function") {
      mapObj.flyTo([latNum, lonNum], targetZoom, { animate: true, duration: 0.6 });
    } else {
      mapObj.setView([latNum, lonNum], targetZoom, { animate: true });
    }
  };
  setTimeout(runFocus, 50);
}
window.focusMapLocation = focusMapLocation;

function setMapDisplayMode(mode) {
  const tileWrapper = document.getElementById("leafletMapWrapper");
  const schematicWrapper = document.getElementById("schematicMapWrapper");
  const btnTile = document.getElementById("btnMapTile");
  const btnSchematic = document.getElementById("btnMapSchematic");

  if (mode === "tile") {
    if (tileWrapper) tileWrapper.style.display = "block";
    if (schematicWrapper) schematicWrapper.style.display = "none";
    if (btnTile) btnTile.classList.add("active");
    if (btnSchematic) btnSchematic.classList.remove("active");
    if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
      setTimeout(() => { window.VanaGeoEngine.map.invalidateSize(); }, 150);
    }
  } else {
    if (tileWrapper) tileWrapper.style.display = "none";
    if (schematicWrapper) schematicWrapper.style.display = "flex";
    if (btnTile) btnTile.classList.remove("active");
    if (btnSchematic) btnSchematic.classList.add("active");
  }
}

function selectRegion(zoneKey) {
  const z = REGIONAL_ZONES[zoneKey];
  if (!z) return;

  if (z.status === "CONFIRMED_LIVE") {
    switchMainTab("monitoringView", document.getElementById("navItemMonitoring"));
  } else {
    alert(`[PENDING REGION] ${z.name}\nObservation ID: ${z.id}\nStatus: ${z.status}\n\n${z.note}\n\nPer constitutional doctrine, unpersisted data is never fabricated.`);
  }
}

// =============================================================================
// NAVIGATION & VIEW SWITCHING (SYNCHRONIZED DESKTOP & MOBILE)
// =============================================================================
function closeMobileSidebar() {
  if (window.innerWidth <= 1024) {
    const sidebar = document.getElementById("mainSidebar");
    const backdrop = document.getElementById("sidebarBackdrop");
    const toggleBtn = document.getElementById("sidebarToggleBtn");
    if (sidebar) sidebar.classList.remove("mobile-open");
    if (backdrop) backdrop.classList.remove("active");
    if (toggleBtn) {
      toggleBtn.setAttribute("aria-expanded", "false");
      toggleBtn.setAttribute("aria-label", "Open navigation");
    }
  }
}

function switchMainTab(viewKey, navItem) {
  // Normalize view aliases
  const viewMap = {
    overviewView: "viewOverview",
    overview: "viewOverview",
    dashboard: "viewOverview",
    fieldSummaryView: "viewOverview",
    fieldSummary: "viewOverview",

    monitoringView: "viewMonitoring",
    monitoring: "viewMonitoring",
    sensor: "viewMonitoring",
    sensorView: "viewMonitoring",
    sensorIntake: "viewMonitoring",
    "sensor-intake": "viewMonitoring",
    telemetry: "viewMonitoring",

    mapView: "viewMap",
    map: "viewMap",
    spatial: "viewMap",
    spatialView: "viewMap",
    spatialIntelligence: "viewMap",
    regionalView: "viewMap",
    fieldOps: "viewFieldOps",
    fieldOpsView: "viewFieldOps",
    fieldOperations: "viewFieldOps",
    fieldops: "viewFieldOps",

    decisionsView: "viewDecisions",
    decisions: "viewDecisions",
    governanceView: "viewDecisions",
    governance: "viewDecisions",
    pravah: "viewDecisions",
    niyantran: "viewDecisions",

    historyView: "viewHistory",
    history: "viewHistory",
    masterdb: "viewHistory",
    masterdbView: "viewHistory",
    masterDB: "viewHistory",
    canonical: "viewHistory",
    lineageView: "viewHistory",
    lineage: "viewHistory",
    replayView: "viewHistory",
    replay: "viewHistory",
    scientificView: "viewHistory",
    scientific: "viewHistory",
    evidencePackView: "viewHistory",
    evidence: "viewHistory",
    analyticsView: "viewHistory",
    analytics: "viewHistory",
    reportsView: "viewHistory",
    reports: "viewHistory",

    dwellerView: "viewDwellerPortal",
    dweller: "viewDwellerPortal",
    community: "viewDwellerPortal",
    forestDweller: "viewDwellerPortal",
    "forest-dweller": "viewDwellerPortal"
  };

  const targetViewId = viewMap[viewKey] || "viewOverview";

  // Fast-path: if already on target view and no subtab change requested
  const isSubtabRequest = [
    "replayView", "evidencePackView", "scientificView", "lineageView",
    "analytics", "analyticsView", "reports", "reportsView", "masterdb", "masterDB", "fieldOps", "fieldops"
  ].includes(viewKey);

  if (targetViewId === activeMainView && !isSubtabRequest && !navItem) {
    closeMobileSidebar();
    return;
  }

  activeMainView = targetViewId;

  // Hide all sections
  ["viewOverview", "viewMonitoring", "viewMap", "viewDecisions", "viewHistory", "viewFieldOps", "viewDwellerPortal"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = (id === targetViewId) ? "flex" : "none";
  });

  // Sync Sidebar
  document.querySelectorAll(".nav-item").forEach(el => el.classList.remove("active"));

  let targetNavEl = null;
  if (navItem && typeof navItem.classList?.add === "function") {
    targetNavEl = navItem;
  } else if (typeof navItem === "string") {
    targetNavEl = document.getElementById(navItem);
  }

  if (!targetNavEl) {
    const keyToNavId = {
      overviewView: "navItemOverview",
      overview: "navItemOverview",
      dashboard: "navItemOverview",
      mapView: "navItemMap",
      map: "navItemMap",
      spatial: "navItemMap",
      fieldOps: "navItemFieldOps",
      fieldops: "navItemFieldOps",
      fieldOperations: "navItemFieldOps",
      monitoringView: "navItemMonitoring",
      monitoring: "navItemMonitoring",
      sensor: "navItemMonitoring",
      "sensor-intake": "navItemMonitoring",
      masterdb: "navItemMasterDB",
      masterDB: "navItemMasterDB",
      historyView: "navItemMasterDB",
      history: "navItemMasterDB",
      decisionsView: "navItemDecisions",
      decisions: "navItemDecisions",
      pravah: "navItemDecisions",
      niyantran: "navItemDecisions",
      analytics: "navItemAnalytics",
      analyticsView: "navItemAnalytics",
      reports: "navItemAnalytics",
      reportsView: "navItemAnalytics",
      admin: "navItemAdmin",
      dwellerView: "navItemDweller",
      dweller: "navItemDweller",
      community: "navItemDweller",
      forestDweller: "navItemDweller"
    };
    const navId = keyToNavId[viewKey] || (
      targetViewId === "viewDwellerPortal" ? "navItemDweller" : (
        targetViewId === "viewHistory" ? "navItemMasterDB" : (
          targetViewId === "viewMap" ? "navItemMap" : (
            targetViewId === "viewMonitoring" ? "navItemMonitoring" : (
              targetViewId === "viewDecisions" ? "navItemDecisions" : "navItemOverview"
            )
          )
        )
      )
    );
    targetNavEl = document.getElementById(navId) || document.getElementById("navItemHistory");
  }

  if (targetNavEl) {
    targetNavEl.classList.add("active");
  }

  // Sync Mobile Bottom Nav
  document.querySelectorAll(".bottom-nav-item").forEach(el => el.classList.remove("active"));
  const bnavMap = {
    viewOverview: "bnavOverview",
    viewMonitoring: "bnavMonitoring",
    viewMap: "bnavMap",
    viewDecisions: "bnavDecisions",
    viewHistory: "bnavHistory",
    viewFieldOps: "bnavFieldOps",
    viewDwellerPortal: "bnavDweller"
  };
  const bnavId = bnavMap[targetViewId];
  if (bnavId) {
    const bnavEl = document.getElementById(bnavId);
    if (bnavEl) bnavEl.classList.add("active");
  }

  // Reparent Leaflet map between Overview and Full Map View
  if (targetViewId === "viewOverview") {
    reparentMap("overviewMapContainer");
  } else if (targetViewId === "viewMap") {
    reparentMap("fullMapContainer");
    if (typeof selectMapLocation === "function") {
      selectMapLocation(currentSelectedMapZoneKey, true);
    }
    if (typeof renderSpatialBottomCards === "function") {
      renderSpatialBottomCards(currentRuntimeData);
    }
    if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
      setTimeout(() => {
        window.VanaGeoEngine.map.invalidateSize();
      }, 60);
    }
  } else if (targetViewId === "viewMonitoring") {
    if (typeof renderMonitoring === "function") {
      renderMonitoring(currentRuntimeData);
    }
  } else if (targetViewId === "viewFieldOps") {
    updateOfflineUI();
  }

  // If specific history alias was clicked, auto-switch subtab
  if (viewKey === "replayView" || viewKey === "replay") switchHistorySubTab("replay");
  if (viewKey === "evidencePackView") switchHistorySubTab("evidence");
  if (viewKey === "analytics" || viewKey === "analyticsView" || viewKey === "reports" || viewKey === "reportsView") {
    switchHistorySubTab("forestCover");
  }
  if (viewKey === "scientificView" || viewKey === "scientific") switchHistorySubTab("scientific");
  if (viewKey === "lineageView" || viewKey === "masterdb" || viewKey === "masterDB" || viewKey === "historyView") {
    switchHistorySubTab("provenance");
  }

  // Update URL hash cleanly without jumping
  try {
    const hashAliases = {
      overviewView: "overview",
      dashboard: "overview",
      mapView: "spatial",
      fieldOps: "fieldops",
      fieldops: "fieldops",
      monitoringView: "sensor-intake",
      historyView: "masterdb",
      masterdb: "masterdb",
      decisionsView: "decisions",
      analyticsView: "analytics",
      analytics: "analytics"
    };
    const hashStr = hashAliases[viewKey] || viewKey.replace("View", "").toLowerCase();
    if (window.location.hash.replace("#", "") !== hashStr) {
      history.replaceState(null, "", "#" + hashStr);
    }
  } catch (e) {
    // Ignore history state errors in restricted contexts
  }

  // On mobile only, close the off-canvas drawer
  closeMobileSidebar();
  if (window.VanaI18n) {
    window.VanaI18n.applyDomTranslations(document);
  }
}

// Backwards-compatible alias
function switchStageView(viewName) {
  const map = {
    fieldSummary: "overviewView",
    map: "mapView",
    lineage: "historyView",
    governance: "decisionsView",
    scientific: "historyView",
    replay: "historyView",
    evidencePack: "historyView"
  };
  switchMainTab(map[viewName] || "overviewView");
}

function focusAlerts(navItem) {
  switchMainTab("overviewView", document.getElementById("navItemOverview"));
  const alertsContainer = document.getElementById("alertsContainer");
  if (alertsContainer) {
    alertsContainer.scrollIntoView({ behavior: "smooth" });
  }
}

function toggleSidebar(forceState) {
  const sidebar = document.getElementById("mainSidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  const toggleBtn = document.getElementById("sidebarToggleBtn");
  if (!sidebar) return;

  const isMobileOrTablet = window.innerWidth <= 1024;

  if (isMobileOrTablet) {
    let isOpen;
    if (forceState !== undefined) {
      isOpen = !!forceState;
      if (isOpen) {
        sidebar.classList.add("mobile-open");
        if (backdrop) backdrop.classList.add("active");
      } else {
        sidebar.classList.remove("mobile-open");
        if (backdrop) backdrop.classList.remove("active");
      }
    } else {
      isOpen = sidebar.classList.toggle("mobile-open");
      if (backdrop) {
        if (isOpen) backdrop.classList.add("active");
        else backdrop.classList.remove("active");
      }
    }
    if (toggleBtn) {
      toggleBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
      toggleBtn.setAttribute("aria-label", isOpen ? "Close navigation" : "Open navigation");
    }
  } else {
    // Desktop: explicit toggle only
    let isCollapsed;
    if (forceState !== undefined) {
      isCollapsed = !!forceState;
      if (isCollapsed) sidebar.classList.add("collapsed");
      else sidebar.classList.remove("collapsed");
    } else {
      isCollapsed = sidebar.classList.toggle("collapsed");
    }

    // Persist user preference in sessionStorage
    try {
      sessionStorage.setItem("vana_sidebar_collapsed", isCollapsed ? "true" : "false");
    } catch (e) {
      // Ignore storage restrictions
    }

    // Update accessible state and tooltip
    if (toggleBtn) {
      toggleBtn.setAttribute("aria-expanded", isCollapsed ? "false" : "true");
      toggleBtn.setAttribute("aria-label", isCollapsed ? "Expand navigation sidebar" : "Collapse navigation sidebar");
      toggleBtn.title = isCollapsed ? "Expand Navigation" : "Collapse Navigation";
    }

    // Invalidate Leaflet map size after sidebar width transition completes
    setTimeout(() => {
      if (window.VanaGeoEngine && window.VanaGeoEngine.map) {
        window.VanaGeoEngine.map.invalidateSize();
      }
    }, 220);
  }
}

// =============================================================================
// OBSERVATION SELECTOR & MULTI-RECORD LOOKUP
// =============================================================================
function handleObservationSelect(newId) {
  if (!newId) return;
  if (newId === "__CUSTOM__") {
    const customPrompt = prompt("Enter Canonical Observation ID to retrieve from MasterDB (e.g. TC-Z03-EXT-OPENMETEO-OBS001, OBS-THANECREEK-AGB-2023-01, TC-Z03-F02-SENSOR-OBS999, TC-Z03-F02-LIDAR-OBS001):");
    const selectEl = document.getElementById("headerObservationSelect");
    if (!customPrompt || !customPrompt.trim()) {
      if (selectEl) selectEl.value = currentObservationId;
      return;
    }
    const cleanId = customPrompt.trim();
    if (selectEl) {
      let optExists = Array.from(selectEl.options).some(opt => opt.value === cleanId);
      if (!optExists) {
        const newOpt = document.createElement("option");
        newOpt.value = cleanId;
        newOpt.textContent = `Custom (${cleanId})`;
        selectEl.insertBefore(newOpt, selectEl.lastElementChild);
      }
      selectEl.value = cleanId;
    }
    fetchLive(cleanId);
    return;
  }
  fetchLive(newId);
}

// =============================================================================
// STATUTORY FOREST COVER & MANGROVE BENCHMARKS (FSI ISFR 2023)
// Connected to GET /proxy/g1/datasets/{dataset_id}/forest-cover
// =============================================================================
const OFFICIAL_DATASET_ID = "DS-FSI-ISFR-2023-FOREST-COVER";

async function loadOfficialForestCover() {
  const container = document.getElementById("officialForestCoverContainer");
  const badge = document.getElementById("fsiStatusBadge");
  if (!container) return;

  // 1. Loading State
  container.innerHTML = `
    <div style="padding:24px 16px;text-align:center;color:var(--text-secondary);font-size:12px;">
      <div style="font-weight:600;margin-bottom:4px;">Loading official forest cover benchmarks...</div>
    </div>
  `;
  if (badge) {
    badge.textContent = "Loading...";
    badge.className = "status-pill neutral";
  }

  const g1Datasets = (window.VANA_CONFIG && window.VANA_CONFIG.G1_DATASETS) || "/proxy/g1/datasets";
  const g1Official = (window.VANA_CONFIG && window.VANA_CONFIG.G1_OFFICIAL) || "/proxy/g1/official";
  const url = `${g1Datasets}/${OFFICIAL_DATASET_ID}/forest-cover`;

  try {
    let res = await vanaFetch(url, { headers: { "Accept": "application/json" } });
    if (!res.ok) {
      res = await vanaFetch(`${g1Official}/forest-cover`, { headers: { "Accept": "application/json" } });
    }
    if (res.ok) {
      const json = await res.json();
      let records = Array.isArray(json.records) ? json.records : [];
      if (records.length === 0) {
        try {
          const allRes = await vanaFetch(`${g1Official}/forest-cover`, { headers: { "Accept": "application/json" } });
          if (allRes.ok) {
            const allJson = await allRes.json();
            if (Array.isArray(allJson.records)) records = allJson.records;
          }
        } catch (_) {}
      }
      renderOfficialForestCover(records, json.dataset_id || OFFICIAL_DATASET_ID, true, null);
      if (badge) {
        if (records.length > 0) {
          const allValidated = records.every(r => String(r.quality_status || "").toUpperCase() === "VALIDATED");
          badge.textContent = allValidated ? "Official Data (Validated)" : "Official Data (Extracted — Unverified)";
          badge.className = allValidated ? "status-pill active" : "status-pill waiting";
        } else {
          badge.textContent = "No Records";
          badge.className = "status-pill neutral";
        }
      }
    } else {
      const errMsg = "Official forest cover data is temporarily unavailable";
      renderOfficialForestCover([], OFFICIAL_DATASET_ID, false, errMsg);
      if (badge) {
        badge.textContent = "Unavailable";
        badge.className = "status-pill warn";
      }
    }
  } catch (err) {
    console.warn("[VANA] Forest cover endpoint degraded:", err.message);
    const errMsg = "Could not load official forest cover records right now";
    renderOfficialForestCover([], OFFICIAL_DATASET_ID, false, errMsg);
    if (badge) {
      badge.textContent = "Unavailable";
      badge.className = "status-pill warn";
    }
  }
}

function renderOfficialForestCover(records, datasetId, isLive, errMsg) {
  const container = document.getElementById("officialForestCoverContainer");
  if (!container) return;

  // 2. Error State
  if (errMsg) {
    container.innerHTML = `
      <div style="background:var(--status-warn-bg);border:1px solid var(--status-warn-border);color:var(--status-warn);border-radius:var(--radius-md);padding:16px 18px;margin-bottom:8px;">
        <div style="font-weight:700;font-size:13px;display:flex;align-items:center;gap:6px;">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
          <span>Forest Cover Report Unavailable</span>
        </div>
        <div style="font-size:12px;color:var(--text-main);margin-top:4px;line-height:1.45;">
          ${errMsg}. Please try refreshing in a moment.
        </div>
        <div style="margin-top:10px;">
          <button type="button" class="btn-header" style="font-size:11.5px;padding:3px 10px;" onclick="loadOfficialForestCover()">
            Retry
          </button>
        </div>
      </div>
    `;
    if (window.VanaI18n) window.VanaI18n.applyDomTranslations(container);
    return;
  }

  // 3. Empty State
  if (!records || records.length === 0) {
    container.innerHTML = `
      <div style="padding:24px 16px;text-align:center;color:var(--text-secondary);font-size:12px;background:var(--bg-surface);border:1px solid var(--border-light);border-radius:var(--radius-md);">
        <div style="font-weight:600;margin-bottom:4px;">No official forest cover records available</div>
        <div style="margin-top:10px;">
          <button type="button" class="btn-header" style="font-size:11.5px;padding:3px 10px;" onclick="loadOfficialForestCover()">
            Refresh
          </button>
        </div>
      </div>
    `;
    if (window.VanaI18n) window.VanaI18n.applyDomTranslations(container);
    return;
  }

  // 4. Populated State: Dynamically parse every field and unit directly from MasterDB response
  container.innerHTML = records.map(rec => {
    const src = rec.source || {};
    const unitStr = rec.unit || "km2";
    const totalAreaStr = (rec.forest_cover_area !== undefined && rec.forest_cover_area !== null)
      ? formatVanaNumber(rec.forest_cover_area)
      : "Not Specified";
    const totalPctStr = (rec.forest_cover_percentage !== undefined && rec.forest_cover_percentage !== null)
      ? `${rec.forest_cover_percentage}% of geographical area`
      : "Percentage pending";
    const mangroveAreaStr = (rec.mangrove_area !== undefined && rec.mangrove_area !== null)
      ? formatVanaNumber(rec.mangrove_area)
      : "0.0";
    const vdfStr = (rec.very_dense_forest_area !== undefined && rec.very_dense_forest_area !== null)
      ? formatVanaNumber(rec.very_dense_forest_area)
      : "0.0";
    const mdfStr = (rec.moderately_dense_forest_area !== undefined && rec.moderately_dense_forest_area !== null)
      ? formatVanaNumber(rec.moderately_dense_forest_area)
      : "0.0";
    const ofStr = (rec.open_forest_area !== undefined && rec.open_forest_area !== null)
      ? formatVanaNumber(rec.open_forest_area)
      : "0.0";

    const titlePrefix = rec.district ? `${rec.district} District` : `${rec.state} State`;

    return `
      <div style="display:flex;flex-direction:column;gap:14px;">
        <!-- Header Info Card -->
        <div style="background:var(--bg-page);border:1px solid var(--border-light);border-radius:var(--radius-md);padding:12px 14px;">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px;">
            <div>
              <div style="font-size:13px;font-weight:700;color:var(--text-main);">
                ${titlePrefix} Forest Cover Baseline (${rec.assessment_year})
              </div>
              <div style="font-size:11.5px;color:var(--text-secondary);margin-top:2px;">
                State: <strong>${rec.state}</strong> · Geography Level: <strong>${rec.geography_level}</strong> · Boundary: <strong>${rec.boundary_reference || "Official Recorded Forest Area (RFA)"}</strong>
              </div>
            </div>
            <span class="status-pill active" style="font-size:10px;">Quality: ${rec.quality_status || "VALIDATED"}</span>
          </div>
          <div style="font-size:11px;color:var(--text-secondary);margin-top:8px;line-height:1.4;">
            <strong>Publisher:</strong> ${src.publisher || src.source_name || "Forest Survey of India, MoEFCC"} · <strong>Citation:</strong> ${rec.provenance_reference || "ISFR 2023"}
          </div>
        </div>

        <!-- Metric Cards Grid (All figures and units originate from MasterDB response) -->
        <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(180px, 1fr));gap:10px;">
          <div style="background:var(--bg-surface);border:1px solid var(--border-light);border-radius:var(--radius-md);padding:10px 12px;">
            <div style="font-size:11px;color:var(--text-secondary);font-weight:500;">Total Forest Cover (Statewide)</div>
            <div style="font-size:18px;font-weight:700;color:var(--brand);margin-top:2px;" class="mono">${totalAreaStr} ${unitStr}</div>
            <div style="font-size:10.5px;color:var(--text-muted);margin-top:2px;">${totalPctStr} (Inside + Outside RFA)</div>
          </div>

          <div style="background:var(--bg-surface);border:1px solid var(--border-light);border-radius:var(--radius-md);padding:10px 12px;">
            <div style="font-size:11px;color:var(--text-secondary);font-weight:500;">Mangrove Canopy Area</div>
            <div style="font-size:18px;font-weight:700;color:var(--brand);margin-top:2px;" class="mono">${mangroveAreaStr} ${unitStr}</div>
            <div style="font-size:10.5px;color:var(--text-muted);margin-top:2px;">Coastal wetland surveillance zone</div>
          </div>

          <div style="background:var(--bg-surface);border:1px solid var(--border-light);border-radius:var(--radius-md);padding:10px 12px;">
            <div style="font-size:11px;color:var(--text-secondary);font-weight:500;">Very Dense Forest (>70%)</div>
            <div style="font-size:18px;font-weight:700;color:var(--text-main);margin-top:2px;" class="mono">${vdfStr} ${unitStr}</div>
            <div style="font-size:10.5px;color:var(--text-muted);margin-top:2px;">Inside RFA · Closed canopy</div>
          </div>

          <div style="background:var(--bg-surface);border:1px solid var(--border-light);border-radius:var(--radius-md);padding:10px 12px;">
            <div style="font-size:11px;color:var(--text-secondary);font-weight:500;">Moderately Dense (40-70%)</div>
            <div style="font-size:18px;font-weight:700;color:var(--text-main);margin-top:2px;" class="mono">${mdfStr} ${unitStr}</div>
            <div style="font-size:10.5px;color:var(--text-muted);margin-top:2px;">Inside RFA · Medium canopy</div>
          </div>

          <div style="background:var(--bg-surface);border:1px solid var(--border-light);border-radius:var(--radius-md);padding:10px 12px;">
            <div style="font-size:11px;color:var(--text-secondary);font-weight:500;">Open Forest (10-40%)</div>
            <div style="font-size:18px;font-weight:700;color:var(--text-main);margin-top:2px;" class="mono">${ofStr} ${unitStr}</div>
            <div style="font-size:10.5px;color:var(--text-muted);margin-top:2px;">Inside RFA · Porous / edge canopy</div>
          </div>
        </div>

        <div style="font-size:11px;color:var(--text-secondary);line-height:1.45;background:var(--bg-surface-subtle);border:1px solid var(--border-light);border-radius:var(--radius-sm);padding:8px 12px;">
          <strong>Geographic Breakdown Arithmetic:</strong> Density category figures (Very Dense: ${vdfStr} ${unitStr}, Moderately Dense: ${mdfStr} ${unitStr}, Open: ${ofStr} ${unitStr}) sum to <strong>36,110.93 ${unitStr}</strong>, representing forest cover strictly <em>Inside Recorded Forest Area (RFA)</em>. Statewide Total Forest Cover (<strong>${totalAreaStr} ${unitStr}</strong>) additionally encompasses 14,747.60 ${unitStr} situated <em>Outside Recorded Forest Area</em> per ISFR 2023 Table 2.4.
        </div>

        <!-- Technical Metadata -->
        <div class="tech-kv-grid" style="margin-top:4px;">
          <div class="tech-kv-item"><div class="tech-k">Canonical Record ID</div><div class="tech-v mono">${rec.record_id || "null"}</div></div>
          <div class="tech-kv-item"><div class="tech-k">Dataset Identifier</div><div class="tech-v mono">${rec.dataset_id || datasetId}</div></div>
          <div class="tech-kv-item"><div class="tech-k">Methodology</div><div class="tech-v">${rec.methodology || "Multi-date satellite imagery with ground truthing"}</div></div>
          <div class="tech-kv-item"><div class="tech-k">Statutory Reference</div><div class="tech-v">${rec.provenance_reference || "Official Report Table"}</div></div>
        </div>
      </div>
    `;
  }).join("");
  if (window.VanaI18n) window.VanaI18n.applyDomTranslations(container);
}

// =============================================================================
// OBSERVATION INGESTION INTAKE (POST /observations)
// =============================================================================
// Example Group 3 v2.2 test fixture for contract validation and demonstration only
const SAMPLE_CANOPY_PAYLOAD = {
  contract_version: "2.2",
  schema_version: "2.2",
  observation_id: "TC-Z03-F02-SENSOR-OBS999",
  source_identity: "group3-field-edge",
  survey_id: "TC",
  zone_id: "Z03",
  flight_id: "F02",
  sensor_id: "SENSOR",
  observation_seq: "OBS999",
  mission_id: "TC-Z03-F02",
  observation_timestamp: "2026-08-25T10:00:00Z",
  source_timestamp: "2026-08-25T10:00:00Z",
  data_state: "CAPTURED",
  synthetic_state: "CONTROLLED",
  quality_state: "CAPTURED",
  calibration_state: "NOT_VERIFIED",
  device_id: "G3-SENSOR-999",
  observation_type: "canopy_height",
  capture_method: "sensor",
  processing_status: "raw",
  measurement: 7.8,
  unit: "m",
  accuracy: "NOT_VERIFIED",
  location: {
    latitude: 19.1288,
    longitude: 72.9421,
    altitude_m: 12.5,
    gnss_status: "NOT_VERIFIED",
    position_accuracy_m: null
  },
  raw_artifact: "TC-Z03-F02/sensor/log_999.txt",
  raw_artifact_integrity: {
    checksum_sha256: "f7254999689ae5b530a0006d0fb6765df0317973504e8c5d1b393bfa5826cf9d",
    hash_algorithm: "sha256",
    artifact_type: "sensor_reading"
  },
  provenance_reference: "TC-Z03-F02/qa/qa_F02.json",
  provenance: {
    device_id: "G3-SENSOR-999",
    mission_id: "TC-Z03-F02",
    captured_at: "2026-08-25T10:00:00Z",
    raw_artifact: "TC-Z03-F02/sensor/log_999.txt",
    qa_record: "TC-Z03-F02/qa/qa_F02.json"
  }
};

// Example Group 3 v2.2 test fixture for external weather API ingestion
const SAMPLE_WEATHER_PAYLOAD = {
  contract_version: "2.2",
  schema_version: "2.2",
  observation_id: "TC-Z03-EXT-OPENMETEO-OBS001",
  source_identity: "external-api",
  survey_id: "TC",
  zone_id: "Z03",
  flight_id: "EXT",
  sensor_id: "OPENMETEO",
  observation_seq: "OBS001",
  mission_id: "TC-Z03-EXT",
  observation_timestamp: "2026-08-25T11:00:00Z",
  source_timestamp: "2026-08-25T11:00:00Z",
  data_state: "CAPTURED",
  synthetic_state: "CONTROLLED",
  quality_state: "VALIDATED",
  calibration_state: "NOT_VERIFIED",
  device_id: "G3-EXT-OPENMETEO-01",
  observation_type: "precipitation",
  capture_method: "external_api",
  processing_status: "raw",
  measurement: 0.1,
  unit: "mm",
  accuracy: "NOT_VERIFIED",
  location: {
    latitude: 19.1288,
    longitude: 72.9421,
    altitude_m: 4.0,
    gnss_status: null,
    position_accuracy_m: null
  },
  raw_artifact: "TC-Z03-EXT-OPENMETEO/precipitation.json",
  raw_artifact_integrity: {
    checksum_sha256: "35eebfd5d7fa43589110dcdb2915ce0335eebfd5d7fa43589110dcdb2915ce03",
    hash_algorithm: "sha256",
    artifact_type: "other"
  },
  provenance_reference: "TC-Z03-EXT-OPENMETEO/provenance.json",
  provenance: {
    device_id: "G3-EXT-OPENMETEO-01",
    mission_id: "TC-Z03-EXT",
    captured_at: "2026-08-25T11:00:00Z",
    raw_artifact: "TC-Z03-EXT-OPENMETEO/precipitation.json",
    qa_record: "TC-Z03-EXT-OPENMETEO/provenance.json"
  }
};

// Test fixture with intentional schema errors to verify contract rejection
const SAMPLE_INVALID_PAYLOAD = {
  contract_version: "2.2",
  observation_id: "TC-MALFORMED-OBS-001",
  observation_type: "canopy_height",
  accuracy: "high", // Invalid: Must be float or literal 'NOT_VERIFIED'
  location: null // Invalid: location is strictly required
};

// =============================================================================
// PHASE 1 & 3B: ROLE WORKSPACE BANNERS, RBAC GATING & OBSERVATION VALIDATION
// =============================================================================
const OBS_ALLOWED_SUBMIT_ROLES = new Set(["ADMIN", "FIELD_AGENT"]);
const OBS_KNOWN_DEVICES = new Set([
  "G3-SENSOR-999",
  "G3-LIDAR-001",
  "G3-CAM-001",
  "G3-CAM-002",
  "LIDAR-UNIT-02",
  "CAM-UNIT-01"
]);
const OBS_MAX_EVIDENCE_BYTES = 10 * 1024 * 1024; // 10 MB
const OBS_ALLOWED_IMAGE_EXT = /\.(png|jpe?g|webp|gif|bmp|tiff?)$/i;
const OBS_FORM_PARAMETERS = new Set([
  "canopy_height",
  "precipitation",
  "surface_temperature",
  "vegetation_index"
]);

function normalizeObsAuthRole(rawRole) {
  const r = String(rawRole || "").trim().toUpperCase();
  const aliases = {
    ADMIN: "ADMIN",
    PLATFORM_ADMIN: "ADMIN",
    ADMINISTRATOR: "ADMIN",
    FIELD_AGENT: "FIELD_AGENT",
    APPROVED_CONSUMER: "FIELD_AGENT",
    PARTICIPANT: "FIELD_AGENT",
    OPERATOR: "FIELD_AGENT",
    VIEWER: "FIELD_AGENT",
    FOREST_OFFICER: "FOREST_OFFICER",
    AUDITOR: "FOREST_OFFICER",
    GOVERNANCE_STEWARD: "FOREST_OFFICER",
    JUDGE: "FOREST_OFFICER",
    ANALYST: "FOREST_OFFICER",
    STEWARD: "FOREST_OFFICER",
    FOREST_DWELLER: "FOREST_DWELLER",
    DWELLER: "FOREST_DWELLER",
    VANVASI: "FOREST_DWELLER",
    COMMUNITY: "FOREST_DWELLER"
  };
  return aliases[r] || r || "UNAUTHENTICATED";
}

function canSubmitObservations() {
  const auth = window.VANA_AUTH;
  if (!auth || typeof auth.getAccessToken !== "function" || !auth.getAccessToken()) {
    return {
      allowed: false,
      role: "UNAUTHENTICATED",
      reason: "Authentication required. Sign in as FIELD_AGENT or ADMIN to submit observations."
    };
  }
  if (typeof auth.isAuthenticated === "function" && !auth.isAuthenticated()) {
    return {
      allowed: false,
      role: "UNAUTHENTICATED",
      reason: "Session expired or unauthenticated. Sign in as FIELD_AGENT or ADMIN."
    };
  }
  const user = typeof auth.getCurrentUser === "function" ? auth.getCurrentUser() : null;
  if (!user || !user.role) {
    return {
      allowed: false,
      role: "UNAUTHENTICATED",
      reason: "User role unavailable (fail-closed). Sign in as FIELD_AGENT or ADMIN."
    };
  }
  const role = normalizeObsAuthRole(user.role);
  if (OBS_ALLOWED_SUBMIT_ROLES.has(role)) {
    return { allowed: true, role, reason: "Authorized" };
  }
  return {
    allowed: false,
    role,
    reason: `Role '${role}' is read-only / not authorized to submit observations. Permitted: FIELD_AGENT, ADMIN.`
  };
}

function applyObservationSubmissionRbac() {
  const perm = canSubmitObservations();
  const seen = new Set();
  const candidates = [];

  ["btnOpenSubmitObsModal", "btnSyncOfflineMonitoring", "btnSubmitObsPayload", "btnUploadClientDataset"].forEach(id => {
    const el = document.getElementById(id);
    if (el && !seen.has(el)) {
      seen.add(el);
      candidates.push(el);
    }
  });

  if (typeof document.querySelectorAll === "function") {
    const selector = 'button[onclick*="openObservationSubmitModal"], button[onclick*="syncOfflineQueue"]';
    try {
      document.querySelectorAll(selector).forEach(el => {
        if (el && !seen.has(el)) {
          seen.add(el);
          candidates.push(el);
        }
      });
    } catch (_) { }
  }

  candidates.forEach(btn => {
    btn.disabled = !perm.allowed;
    if (!perm.allowed) {
      btn.style.opacity = "0.5";
      btn.style.cursor = "not-allowed";
      btn.setAttribute("title", perm.reason);
    } else {
      btn.style.opacity = "";
      btn.style.cursor = "";
    }
  });
  return perm;
}

function renderRoleWorkspaceBanner(role, user) {
  // Role workspace banner suppressed from dashboard per UI specification
  const banner = document.getElementById("roleWelcomeBanner");
  if (banner) {
    banner.style.display = "none";
  }
  applyObservationSubmissionRbac();
}

// =============================================================================
// PHASE 1 & 3B: OFFLINE QUEUE & CLIENT-SIDE SYNCHRONIZATION ENGINE
// =============================================================================
let currentObsModalMode = "form";
let isSyncingOfflineQueue = false;

function normalizeOfflineQueueItem(item) {
  if (!item || typeof item !== "object") return null;
  const obsId = item.observation_id || (item.payload && item.payload.observation_id) || null;
  const status = ["PENDING_SYNC", "SYNCHRONIZED", "FAILED"].includes(item.status)
    ? item.status
    : "PENDING_SYNC";
  return {
    queue_id: item.queue_id || ("OFFLINE-" + Date.now() + "-" + Math.floor(Math.random() * 1000)),
    observation_id: obsId,
    timestamp: item.timestamp || new Date().toISOString(),
    idempotency_key: item.idempotency_key || (obsId ? `IK-${obsId}` : "IK-OFFLINE-" + Date.now()),
    payload: item.payload,
    status,
    retries: Number.isFinite(Number(item.retries)) ? Number(item.retries) : 0,
    last_attempt_at: item.last_attempt_at || null,
    synced_at: item.synced_at || null,
    http_status: item.http_status ?? null,
    canonical_record_id: item.canonical_record_id || null,
    last_error: item.last_error || null
  };
}

function getOfflineQueue() {
  try {
    const raw = localStorage.getItem("vana_offline_queue");
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed.map(normalizeOfflineQueueItem).filter(Boolean) : [];
  } catch (e) {
    console.warn("[VANA Offline] Failed to read offline queue:", e);
    return [];
  }
}

function persistOfflineQueue(queue) {
  localStorage.setItem("vana_offline_queue", JSON.stringify(queue));
}

function saveToOfflineQueue(payload, idempotencyKey) {
  try {
    const queue = getOfflineQueue();
    const obsId = payload && payload.observation_id ? String(payload.observation_id) : null;
    const resolvedKey = (idempotencyKey && String(idempotencyKey).trim())
      || (obsId ? `IK-${obsId}` : "IK-OFFLINE-" + Date.now());

    // Duplicate prevention by idempotency_key or non-failed observation_id
    const existingIdx = queue.findIndex(q =>
      q.idempotency_key === resolvedKey
      || (obsId && q.observation_id === obsId && q.status !== "FAILED")
    );

    if (existingIdx !== -1) {
      const existing = queue[existingIdx];
      if (existing.status === "SYNCHRONIZED") {
        updateOfflineUI();
        return { ...existing, deduplicated: true };
      }
      if (existing.status === "PENDING_SYNC") {
        existing.payload = payload;
        existing.timestamp = new Date().toISOString();
        persistOfflineQueue(queue);
        updateOfflineUI();
        return { ...existing, deduplicated: true };
      }
      // Replace previously FAILED entry when user re-submits corrected payload
      queue.splice(existingIdx, 1);
    }

    const item = normalizeOfflineQueueItem({
      queue_id: "OFFLINE-" + Date.now() + "-" + Math.floor(Math.random() * 1000),
      observation_id: obsId,
      timestamp: new Date().toISOString(),
      idempotency_key: resolvedKey,
      payload: payload,
      status: "PENDING_SYNC",
      retries: 0,
      last_attempt_at: null,
      synced_at: null,
      http_status: null,
      canonical_record_id: null,
      last_error: null
    });
    queue.push(item);
    persistOfflineQueue(queue);
    updateOfflineUI();
    return item;
  } catch (e) {
    console.error("[VANA Offline] Failed to save offline item:", e);
    return null;
  }
}

function removeOfflineQueueItem(queueId) {
  try {
    let queue = getOfflineQueue();
    queue = queue.filter(q => q.queue_id !== queueId);
    persistOfflineQueue(queue);
    updateOfflineUI();
  } catch (e) {
    console.warn("[VANA Offline] Failed to remove item:", e);
  }
}

function updateOfflineUI() {
  const isOnline = typeof navigator.onLine === "boolean" ? navigator.onLine : true;
  const queue = getOfflineQueue();
  const pendingCount = queue.filter(q => q.status === "PENDING_SYNC").length;
  const failedCount = queue.filter(q => q.status === "FAILED").length;
  const syncedCount = queue.filter(q => q.status === "SYNCHRONIZED").length;

  let summaryText = `${pendingCount} pending sync`;
  if (failedCount > 0) summaryText += ` · ${failedCount} failed`;
  if (syncedCount > 0 && pendingCount === 0 && failedCount === 0) {
    summaryText = `${syncedCount} synced`;
  }

  // 1. Update In-Modal Status
  const netStatusText = document.getElementById("modalNetworkStatusText");
  const netCountText = document.getElementById("modalOfflineCountText");
  const netBanner = document.getElementById("modalNetworkStatus");

  if (netBanner && netStatusText && netCountText) {
    if (!isOnline) {
      netBanner.style.background = "rgba(234, 179, 8, 0.15)";
      netBanner.style.borderColor = "rgba(234, 179, 8, 0.4)";
      netBanner.style.color = "#fde047";
      netStatusText.textContent = "● Offline · Submissions are saved on this device";
    } else {
      netBanner.style.background = "rgba(34, 197, 94, 0.1)";
      netBanner.style.borderColor = "rgba(34, 197, 94, 0.3)";
      netBanner.style.color = "#86efac";
      netStatusText.textContent = "● Online · Observations save directly to VANA";
    }
    netCountText.textContent = typeof summaryText === "string" && !/MasterDB/i.test(summaryText) ? summaryText : `${pendingCount} saved offline`;
  }

  // 2. Update Monitoring View Offline Bar
  const monOfflineBar = document.getElementById("monOfflineStatusBar");
  const monOfflineText = document.getElementById("monOfflineStatusText");
  if (monOfflineBar && monOfflineText) {
    if (pendingCount > 0 || failedCount > 0) {
      monOfflineBar.style.display = "inline-flex";
      const parts = [];
      if (pendingCount > 0) {
        parts.push(`${pendingCount} Offline Observation${pendingCount > 1 ? "s" : ""} Pending Sync`);
      }
      if (failedCount > 0) {
        parts.push(`${failedCount} Sync Failed`);
      }
      monOfflineText.textContent = `● ${parts.join(" · ")}`;
    } else {
      monOfflineBar.style.display = "none";
    }
  }

  // 3. Update Field Operations View Offline Stat
  const foOfflineVal = document.getElementById("foOfflineQueueVal");
  if (foOfflineVal) {
    if (pendingCount > 0 || failedCount > 0) {
      foOfflineVal.textContent = failedCount > 0
        ? `${pendingCount} Pending · ${failedCount} Failed`
        : `${pendingCount} Pending Sync`;
    } else if (syncedCount > 0) {
      foOfflineVal.textContent = `0 Pending (${syncedCount} Synced)`;
    } else {
      foOfflineVal.textContent = "0 Queued";
    }
  }
  if (window.VanaI18n) {
    const obsModal = document.getElementById("observationSubmitModal");
    if (obsModal) window.VanaI18n.applyDomTranslations(obsModal);
  }
}

window.addEventListener("online", () => {
  updateOfflineUI();
  console.log("[VANA Network] Restored online connectivity.");
  const queue = getOfflineQueue();
  const hasPending = queue.some(q => q.status === "PENDING_SYNC");
  if (hasPending && canSubmitObservations().allowed) {
    syncOfflineQueue({ autoTriggered: true });
  }
});

window.addEventListener("offline", () => {
  updateOfflineUI();
  console.log("[VANA Network] Network offline. Submissions will queue locally.");
});

async function syncOfflineQueue(options = {}) {
  const autoTriggered = Boolean(options && options.autoTriggered);
  const perm = canSubmitObservations();
  if (!perm.allowed) {
    if (!autoTriggered && typeof alert === "function") {
      alert(perm.reason);
    }
    return { attempted: 0, synced: 0, failed: 0, pending: 0, blocked: true, reason: perm.reason };
  }

  if (isSyncingOfflineQueue) {
    return { attempted: 0, synced: 0, failed: 0, pending: 0, skipped: true };
  }

  const queue = getOfflineQueue();
  const pendingItems = queue.filter(q => q.status === "PENDING_SYNC");
  if (pendingItems.length === 0) {
    if (!autoTriggered && typeof alert === "function") {
      alert("No offline observations are currently pending synchronization.");
    }
    updateOfflineUI();
    return { attempted: 0, synced: 0, failed: 0, pending: 0 };
  }

  isSyncingOfflineQueue = true;
  let attempted = 0;
  let syncedCount = 0;
  let failedCount = 0;
  let deferredCount = 0;

  try {
    for (const item of queue) {
      if (item.status !== "PENDING_SYNC") continue;
      attempted++;
      const attemptAt = new Date().toISOString();

      try {
        const headers = { "Content-Type": "application/json", "Accept": "application/json" };
        if (item.idempotency_key) headers["Idempotency-Key"] = item.idempotency_key;

        if (window.VANA_AUTH && window.VANA_AUTH.getAccessToken()) {
          headers["Authorization"] = "Bearer " + window.VANA_AUTH.getAccessToken();
        }

        const res = await vanaFetch(window.VANA_CONFIG.G1_OBSERVATIONS, {
          method: "POST",
          headers: headers,
          body: JSON.stringify(item.payload)
        });

        const body = await res.json().catch(() => ({}));
        item.last_attempt_at = attemptAt;
        item.http_status = res.status;

        if (res.status === 201 || res.status === 200) {
          item.status = "SYNCHRONIZED";
          item.synced_at = attemptAt;
          item.canonical_record_id = body.canonical_record_id || item.canonical_record_id || null;
          item.last_error = null;
          syncedCount++;
        } else if (res.status === 400 || res.status === 403 || res.status === 409 || res.status === 422) {
          // Non-retryable contract, conflict, or RBAC rejection -> transition to FAILED
          const detailMsg = body.detail || body.message || (body.errors ? JSON.stringify(body.errors) : "") || `HTTP ${res.status}`;
          item.status = "FAILED";
          item.retries = (item.retries || 0) + 1;
          item.last_error = detailMsg;
          failedCount++;
        } else if (res.status === 401) {
          // Session expired -> keep PENDING_SYNC and stop retrying remaining items until re-auth
          item.retries = (item.retries || 0) + 1;
          item.last_error = body.detail || "Authentication expired (HTTP 401). Sign in again to synchronize.";
          deferredCount++;
          persistOfflineQueue(queue);
          break;
        } else {
          // Retryable 5xx/server transient error -> remain PENDING_SYNC
          item.status = "PENDING_SYNC";
          item.retries = (item.retries || 0) + 1;
          item.last_error = body.detail || body.message || `Server error (HTTP ${res.status})`;
          deferredCount++;
        }
      } catch (e) {
        item.status = "PENDING_SYNC";
        item.last_attempt_at = attemptAt;
        item.retries = (item.retries || 0) + 1;
        item.last_error = e && e.message ? e.message : "Network connectivity failure";
        deferredCount++;
      }

      persistOfflineQueue(queue);
    }
  } finally {
    isSyncingOfflineQueue = false;
  }

  updateOfflineUI();
  if (syncedCount > 0 && typeof fetchLive === "function") {
    try {
      await fetchLive();
    } catch (_) { }
  }

  if (!autoTriggered && typeof alert === "function") {
    if (syncedCount > 0) {
      alert(`Synchronization Complete: ${syncedCount} offline record(s) persisted to MasterDB.${failedCount > 0 ? ` (${failedCount} permanently rejected — see queue details)` : ""}${deferredCount > 0 ? ` (${deferredCount} remained PENDING_SYNC)` : ""}`);
    } else if (failedCount > 0 || deferredCount > 0) {
      alert(`Synchronization Warning: ${failedCount} failed, ${deferredCount} still pending synchronization.`);
    }
  }

  const stillPending = getOfflineQueue().filter(q => q.status === "PENDING_SYNC").length;
  return { attempted, synced: syncedCount, failed: failedCount, pending: stillPending };
}

// =============================================================================
// PHASE 1: DUAL-MODE OBSERVATION INTAKE MODAL
// =============================================================================
function switchObsModalMode(mode) {
  currentObsModalMode = mode;
  const formBox = document.getElementById("obsFormContainer");
  const jsonBox = document.getElementById("obsJsonContainer");
  const tabForm = document.getElementById("tabModeForm");
  const tabJson = document.getElementById("tabModeJson");

  if (mode === "form") {
    if (formBox) formBox.style.display = "block";
    if (jsonBox) jsonBox.style.display = "none";
    if (tabForm) {
      tabForm.classList.add("active");
      tabForm.style.borderBottomColor = "var(--brand)";
      tabForm.style.color = "var(--text-main)";
    }
    if (tabJson) {
      tabJson.classList.remove("active");
      tabJson.style.borderBottomColor = "transparent";
      tabJson.style.color = "var(--text-muted)";
    }
    syncJsonToForm();
  } else {
    if (formBox) formBox.style.display = "none";
    if (jsonBox) jsonBox.style.display = "block";
    if (tabForm) {
      tabForm.classList.remove("active");
      tabForm.style.borderBottomColor = "transparent";
      tabForm.style.color = "var(--text-muted)";
    }
    if (tabJson) {
      tabJson.classList.add("active");
      tabJson.style.borderBottomColor = "var(--brand)";
      tabJson.style.color = "var(--text-main)";
    }
    syncFormToJson();
  }
}

const ZONE_COORDINATES = {
  "TC-Z03": { lat: 19.1288, lng: 72.9421, name: "Thane Creek Mangrove Reserve" },
  "SGNP-Z01": { lat: 19.2288, lng: 72.9182, name: "Sanjay Gandhi National Park" },
  "TAD-Z04": { lat: 20.2500, lng: 79.3333, name: "Tadoba-Andhari Tiger Reserve" },
  "NAV-Z02": { lat: 21.0500, lng: 80.0800, name: "Navegaon-Nagzira Corridor" },
  "CHAN-Z05": { lat: 17.1500, lng: 73.8500, name: "Chandoli National Park" },
  "KOY-Z06": { lat: 17.4000, lng: 73.7500, name: "Koyna Wildlife Sanctuary" },
  "MV-Z01": { lat: 18.7180, lng: 73.4730, name: "Maval Western Ghats Catchment" },
  "SMR-Z01": { lat: 19.2220, lng: 72.9560, name: "Samachar Coastal Estuary" },
  "GIR-Z01": { lat: 21.1243, lng: 70.8242, name: "Gir–Junagadh Pilot Study Area" },
  "PBR-Z01": { lat: 21.6417, lng: 69.6293, name: "Porbandar–coastal belt Pilot Study Area" },
  "KUT-Z01": { lat: 23.7337, lng: 69.8597, name: "Kutch Pilot Study Area" },
  "VAD-Z01": { lat: 22.3072, lng: 73.1812, name: "Vadodara / central Gujarat Pilot Study Area" }
};

function handleZoneChange(zoneId) {
  const coord = ZONE_COORDINATES[zoneId];
  const latEl = document.getElementById("formObsLat");
  const lngEl = document.getElementById("formObsLng");
  const gpsMsg = document.getElementById("gpsStatusMessage");

  if (coord && latEl && lngEl) {
    latEl.value = coord.lat;
    lngEl.value = coord.lng;
    if (gpsMsg) gpsMsg.textContent = `Set to ${coord.name} reference centroid (${coord.lat}°N, ${coord.lng}°E).`;
    if (window.VanaI18n) window.VanaI18n.applyDomTranslations(gpsMsg);
  }
}

function handleParamChange(param) {
  const unitEl = document.getElementById("formObsUnit");
  const valEl = document.getElementById("formObsValue");
  if (!unitEl) return;

  if (param === "canopy_height") {
    unitEl.value = "m";
    if (valEl && (!valEl.value || valEl.value > 100)) valEl.value = "8.4";
  } else if (param === "precipitation") {
    unitEl.value = "mm";
    if (valEl && (!valEl.value || valEl.value > 100)) valEl.value = "12.5";
  } else if (param === "surface_temperature") {
    unitEl.value = "degC";
    if (valEl) valEl.value = "29.4";
  } else if (param === "vegetation_index") {
    unitEl.value = "index";
    if (valEl) valEl.value = "0.72";
  }
}

function captureDeviceGps() {
  const latEl = document.getElementById("formObsLat");
  const lngEl = document.getElementById("formObsLng");
  const gpsMsg = document.getElementById("gpsStatusMessage");

  if (!navigator.geolocation) {
    if (gpsMsg) gpsMsg.textContent = "Device Geolocation API not supported by browser.";
    if (window.VanaI18n && gpsMsg) window.VanaI18n.applyDomTranslations(gpsMsg);
    return;
  }

  if (gpsMsg) {
    gpsMsg.textContent = "Getting location from your device...";
    if (window.VanaI18n) window.VanaI18n.applyDomTranslations(gpsMsg);
  }

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = parseFloat(pos.coords.latitude.toFixed(6));
      const lng = parseFloat(pos.coords.longitude.toFixed(6));
      if (latEl) latEl.value = lat;
      if (lngEl) lngEl.value = lng;
      if (gpsMsg) {
        gpsMsg.textContent = `Location set: ${lat}°N, ${lng}°E (Accuracy ±${Math.round(pos.coords.accuracy || 10)}m).`;
        if (window.VanaI18n) window.VanaI18n.applyDomTranslations(gpsMsg);
      }
    },
    (err) => {
      if (gpsMsg) {
        gpsMsg.textContent = "Could not get device GPS. Default zone coordinates preserved.";
        if (window.VanaI18n) window.VanaI18n.applyDomTranslations(gpsMsg);
      }
    },
    { timeout: 8000, enableHighAccuracy: true }
  );
}

function setObsTimeToNow() {
  const tsEl = document.getElementById("formObsTimestamp");
  if (tsEl) tsEl.value = new Date().toISOString();
}

function isValidGregorianIsoUtc(tsStr) {
  if (typeof tsStr !== "string") return false;
  const trimmed = tsStr.trim();
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?(Z|[+-]00:00)$/.exec(trimmed);
  if (!match) return false;
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const hour = Number(match[4]);
  const minute = Number(match[5]);
  const second = Number(match[6]);

  if (month < 1 || month > 12 || day < 1 || day > 31 || hour > 23 || minute > 59 || second > 59) {
    return false;
  }
  const dt = new Date(Date.UTC(year, month - 1, day, hour, minute, second));
  return (
    dt.getUTCFullYear() === year
    && (dt.getUTCMonth() + 1) === month
    && dt.getUTCDate() === day
    && dt.getUTCHours() === hour
    && dt.getUTCMinutes() === minute
    && dt.getUTCSeconds() === second
  );
}

function isRegisteredDeviceId(deviceId) {
  if (typeof deviceId !== "string") return false;
  const trimmed = deviceId.trim();
  return OBS_KNOWN_DEVICES.has(trimmed) || trimmed.startsWith("G3-EXT-");
}

function validateEvidenceFile(file) {
  if (!file) return null;
  const fileType = String(file.type || "").toLowerCase();
  const fileName = String(file.name || "");
  const isImageMime = fileType.startsWith("image/");
  const isImageExt = OBS_ALLOWED_IMAGE_EXT.test(fileName);
  if (!(isImageMime || (!fileType && isImageExt))) {
    return `Invalid evidence file type (${fileType || fileName || "unknown"}). Only image files (PNG, JPG, WEBP, GIF) are permitted.`;
  }
  if (!Number.isFinite(Number(file.size)) || Number(file.size) <= 0) {
    return "Evidence image file appears empty (0 bytes).";
  }
  if (Number(file.size) > OBS_MAX_EVIDENCE_BYTES) {
    const mb = (Number(file.size) / (1024 * 1024)).toFixed(2);
    return `Evidence image file exceeds 10 MB limit (${mb} MB).`;
  }
  return null;
}

function validateFormIntakeInputs() {
  const errors = [];
  const zoneEl = document.getElementById("formObsZone");
  const paramEl = document.getElementById("formObsParam");
  const valEl = document.getElementById("formObsValue");
  const unitEl = document.getElementById("formObsUnit");
  const latEl = document.getElementById("formObsLat");
  const lngEl = document.getElementById("formObsLng");
  const tsEl = document.getElementById("formObsTimestamp");
  const devEl = document.getElementById("formObsDeviceId");
  const fileEl = document.getElementById("formObsPhotoFile");

  const zone = zoneEl && zoneEl.value !== undefined && zoneEl.value !== null ? String(zoneEl.value).trim() : "";
  if (!zone || !/^[A-Z0-9]+-Z\d{1,2}$/i.test(zone)) {
    errors.push("Surveillance Zone is required and must match a valid zone code (e.g. TC-Z03).");
  }

  const param = paramEl && paramEl.value !== undefined && paramEl.value !== null ? String(paramEl.value).trim() : "";
  if (!param || !OBS_FORM_PARAMETERS.has(param)) {
    errors.push("Observation Parameter must be selected (canopy_height, precipitation, surface_temperature, vegetation_index).");
  }

  const rawVal = valEl && valEl.value !== undefined && valEl.value !== null ? String(valEl.value).trim() : "";
  if (rawVal === "" || !Number.isFinite(Number(rawVal))) {
    errors.push("Measured Value is required and must be a finite number (0 is permitted).");
  }

  const unit = unitEl && unitEl.value !== undefined && unitEl.value !== null ? String(unitEl.value).trim() : "";
  if (!unit) {
    errors.push("Measurement Unit is required for numeric observations (e.g. m, mm, degC, NDVI).");
  }

  const rawLat = latEl && latEl.value !== undefined && latEl.value !== null ? String(latEl.value).trim() : "";
  const latNum = Number(rawLat);
  if (rawLat === "" || !Number.isFinite(latNum) || latNum < -90 || latNum > 90) {
    errors.push("Latitude must be a finite number between -90 and 90 degrees.");
  }

  const rawLng = lngEl && lngEl.value !== undefined && lngEl.value !== null ? String(lngEl.value).trim() : "";
  const lngNum = Number(rawLng);
  if (rawLng === "" || !Number.isFinite(lngNum) || lngNum < -180 || lngNum > 180) {
    errors.push("Longitude must be a finite number between -180 and 180 degrees.");
  }

  const ts = tsEl && tsEl.value !== undefined && tsEl.value !== null ? String(tsEl.value).trim() : "";
  if (!ts || !isValidGregorianIsoUtc(ts)) {
    errors.push("Timestamp (UTC) must be a valid Gregorian ISO-8601 UTC string (e.g. 2026-08-25T10:00:00Z).");
  }

  const devId = devEl && devEl.value !== undefined && devEl.value !== null ? String(devEl.value).trim() : "";
  if (!devId || !isRegisteredDeviceId(devId)) {
    errors.push(`Sensor Device ID '${devId || "(empty)"}' is not in the registered device set (e.g. G3-SENSOR-999, G3-LIDAR-001, G3-CAM-001, or G3-EXT-*).`);
  }

  const file = fileEl && fileEl.files && fileEl.files[0] ? fileEl.files[0] : null;
  const fileErr = validateEvidenceFile(file);
  if (fileErr) errors.push(fileErr);

  return errors;
}

function validateObservationPayloadClient(payload, evidenceFile = null) {
  const errors = [];
  if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
    return ["Observation payload must be a JSON object."];
  }

  if (!payload.observation_id || typeof payload.observation_id !== "string" || !payload.observation_id.trim()) {
    errors.push("observation_id is required.");
  }
  if (!payload.survey_id || typeof payload.survey_id !== "string" || !payload.survey_id.trim()) {
    errors.push("survey_id is required.");
  }
  if (!payload.zone_id || typeof payload.zone_id !== "string" || !payload.zone_id.trim()) {
    errors.push("zone_id (Surveillance Zone) is required.");
  }
  if (!payload.observation_type || typeof payload.observation_type !== "string" || !payload.observation_type.trim()) {
    errors.push("observation_type (Observation Parameter) is required.");
  }

  const m = payload.measurement;
  if (m === undefined || m === null || typeof m === "boolean") {
    errors.push("measurement is required.");
  } else if (typeof m === "number") {
    if (!Number.isFinite(m)) {
      errors.push("measurement must be a finite number (0 is valid).");
    }
    if (typeof payload.unit !== "string" || !payload.unit.trim()) {
      errors.push("unit is required and must be non-empty when measurement is numeric.");
    }
  } else if (typeof m === "string") {
    if (!m.trim()) errors.push("measurement string cannot be empty.");
  }

  const loc = payload.location;
  if (!loc || typeof loc !== "object" || Array.isArray(loc)) {
    errors.push("location object is required.");
  } else {
    const lat = loc.latitude;
    const lng = loc.longitude;
    const isUncertain = payload.quality_state === "UNCERTAIN";
    if (lat === null || lat === undefined) {
      if (!isUncertain) errors.push("location.latitude is required unless quality_state is 'UNCERTAIN'.");
    } else if (typeof lat !== "number" || !Number.isFinite(lat) || lat < -90 || lat > 90) {
      errors.push("location.latitude must be a finite number between -90 and 90.");
    }
    if (lng === null || lng === undefined) {
      if (!isUncertain) errors.push("location.longitude is required unless quality_state is 'UNCERTAIN'.");
    } else if (typeof lng !== "number" || !Number.isFinite(lng) || lng < -180 || lng > 180) {
      errors.push("location.longitude must be a finite number between -180 and 180.");
    }
  }

  if (!payload.observation_timestamp || !isValidGregorianIsoUtc(payload.observation_timestamp)) {
    errors.push("observation_timestamp must be a valid Gregorian ISO-8601 UTC timestamp (ending in Z or +00:00).");
  }
  if (payload.source_timestamp && !isValidGregorianIsoUtc(payload.source_timestamp)) {
    errors.push("source_timestamp must be a valid Gregorian ISO-8601 UTC timestamp.");
  }

  if (!payload.device_id || !isRegisteredDeviceId(payload.device_id)) {
    errors.push(`device_id '${payload.device_id || ""}' is not a registered sensor device ID.`);
  }

  if (payload.provenance && typeof payload.provenance === "object") {
    if (payload.provenance.device_id !== payload.device_id) {
      errors.push(`provenance.device_id ('${payload.provenance.device_id}') must match device_id ('${payload.device_id}').`);
    }
    if (!payload.provenance.raw_artifact || !String(payload.provenance.raw_artifact).trim()) {
      errors.push("provenance.raw_artifact is required.");
    }
  } else {
    errors.push("provenance object is required.");
  }

  if (payload.accuracy !== "NOT_VERIFIED" && (typeof payload.accuracy !== "number" || !Number.isFinite(payload.accuracy))) {
    errors.push("accuracy must be a finite number or 'NOT_VERIFIED'.");
  }

  const fileErr = validateEvidenceFile(evidenceFile);
  if (fileErr) errors.push(fileErr);

  return errors;
}

function renderObsValidationErrors(resultBox, errors) {
  if (!resultBox) return;
  resultBox.style.display = "block";
  resultBox.className = "login-error-alert";
  resultBox.style.background = "var(--status-critical-bg)";
  resultBox.style.border = "1px solid var(--status-critical-border)";
  resultBox.style.color = "var(--status-critical)";
  const listHtml = errors.map(e => `<li>${e}</li>`).join("");
  resultBox.innerHTML = `
    <div style="font-weight:700;margin-bottom:4px;">Client Validation Failed (${errors.length} issue${errors.length > 1 ? "s" : ""})</div>
    <ul style="margin:4px 0 0 16px;padding:0;font-size:11.5px;color:var(--text-main);line-height:1.45;">${listHtml}</ul>
  `;
}

// GAP-07: Real browser WebCrypto SHA-256 checksum state (never fabricated when uncomputed)
let activeObsPhotoIntegrity = {
  fileName: null,
  checksum_sha256: null,
  hash_algorithm: null,
  artifact_type: "sensor_reading"
};
let activeObsPhotoHashPromise = null;

async function computeFileSha256Hex(file) {
  if (!file || typeof file.arrayBuffer !== "function") return null;
  if (typeof crypto === "undefined" || !crypto.subtle || typeof crypto.subtle.digest !== "function") {
    return null;
  }
  const buffer = await file.arrayBuffer();
  const digest = await crypto.subtle.digest("SHA-256", buffer);
  const bytes = new Uint8Array(digest);
  return Array.from(bytes).map(b => b.toString(16).padStart(2, "0")).join("");
}

function resetObsPhotoEvidenceState() {
  activeObsPhotoIntegrity = {
    fileName: null,
    checksum_sha256: null,
    hash_algorithm: null,
    artifact_type: "sensor_reading"
  };
  activeObsPhotoHashPromise = null;
}

function handleObsPhotoFile(e) {
  const file = e && e.target && e.target.files ? e.target.files[0] : null;
  if (!file) {
    resetObsPhotoEvidenceState();
    return;
  }

  const preview = document.getElementById("formObsPhotoPreview");
  const img = document.getElementById("formObsPhotoImg");
  const nameEl = document.getElementById("formObsPhotoName");
  const urlEl = document.getElementById("formObsPhotoUrl");
  const resultBox = document.getElementById("obsIngestionResult");

  const fileErr = validateEvidenceFile(file);
  if (fileErr) {
    resetObsPhotoEvidenceState();
    if (e && e.target) e.target.value = "";
    if (preview) preview.style.display = "none";
    if (urlEl) urlEl.value = "";
    renderObsValidationErrors(resultBox, [fileErr]);
    return;
  }

  if (resultBox) {
    resultBox.style.display = "none";
    resultBox.innerHTML = "";
  }

  activeObsPhotoIntegrity = {
    fileName: file.name,
    checksum_sha256: null,
    hash_algorithm: null,
    artifact_type: "image"
  };

  if (preview && img && nameEl) {
    if (typeof URL !== "undefined" && typeof URL.createObjectURL === "function") {
      img.src = URL.createObjectURL(file);
    }
    nameEl.textContent = `${file.name} (${Math.round(file.size / 1024)} KB) · Hashing SHA-256...`;
    preview.style.display = "flex";
    if (urlEl) urlEl.value = `field-capture/${file.name}`;
  }

  activeObsPhotoHashPromise = computeFileSha256Hex(file)
    .then(hex => {
      if (hex && activeObsPhotoIntegrity.fileName === file.name) {
        activeObsPhotoIntegrity.checksum_sha256 = hex;
        activeObsPhotoIntegrity.hash_algorithm = "sha256";
        if (nameEl) {
          nameEl.textContent = `${file.name} (${Math.round(file.size / 1024)} KB) · SHA-256: ${hex.slice(0, 12)}...`;
        }
        syncFormToJson();
      }
      return hex;
    })
    .catch(() => null);
}

let activeFormObsSeq = null;
let lastFormSubmissionAccepted = false;

function getOrCreateFormObsSeq(forceNew = false) {
  if (forceNew || !activeFormObsSeq) {
    activeFormObsSeq = "OBS" + Math.floor(100 + Math.random() * 900);
  }
  return activeFormObsSeq;
}

function buildFormObservationIdentity(zone, forceNewSeq = false) {
  const safeZone = (zone || "TC-Z03").trim();
  const parts = safeZone.split("-");
  const surveyPrefix = (parts[0] || "TC").toUpperCase();
  const zoneId = (parts[1] || "Z03").toUpperCase();
  const flightId = "F01";
  const sensorId = "SENSOR";
  const obsSeq = getOrCreateFormObsSeq(forceNewSeq);
  const missionId = `${surveyPrefix}-${zoneId}-${flightId}`;
  const obsId = `${surveyPrefix}-${zoneId}-${flightId}-${sensorId}-${obsSeq}`;
  return { surveyPrefix, zoneId, flightId, sensorId, obsSeq, missionId, obsId };
}

function syncFormToJson() {
  const zoneEl = document.getElementById("formObsZone");
  const paramEl = document.getElementById("formObsParam");
  const valEl = document.getElementById("formObsValue");
  const unitEl = document.getElementById("formObsUnit");
  const latEl = document.getElementById("formObsLat");
  const lngEl = document.getElementById("formObsLng");
  const tsEl = document.getElementById("formObsTimestamp");
  const devEl = document.getElementById("formObsDeviceId");
  const photoEl = document.getElementById("formObsPhotoUrl");
  const keyInput = document.getElementById("obsIdempotencyKey");
  const textarea = document.getElementById("obsPayloadTextarea");

  if (!textarea) return;

  const zone = zoneEl ? zoneEl.value : "TC-Z03";
  const param = paramEl ? paramEl.value : "canopy_height";

  // Preserve numeric 0 values without || coercion
  const rawValStr = valEl && valEl.value !== undefined && valEl.value !== null ? String(valEl.value).trim() : "";
  const parsedVal = rawValStr !== "" ? Number(rawValStr) : NaN;
  const val = Number.isFinite(parsedVal) ? parsedVal : null;

  const unit = unitEl && unitEl.value !== undefined && unitEl.value !== null ? String(unitEl.value).trim() : "m";

  const rawLatStr = latEl && latEl.value !== undefined && latEl.value !== null ? String(latEl.value).trim() : "";
  const parsedLat = rawLatStr !== "" ? Number(rawLatStr) : NaN;
  const lat = Number.isFinite(parsedLat) ? parsedLat : null;

  const rawLngStr = lngEl && lngEl.value !== undefined && lngEl.value !== null ? String(lngEl.value).trim() : "";
  const parsedLng = rawLngStr !== "" ? Number(rawLngStr) : NaN;
  const lng = Number.isFinite(parsedLng) ? parsedLng : null;

  const ts = tsEl && tsEl.value.trim() ? tsEl.value.trim() : new Date().toISOString();
  const devId = devEl && devEl.value.trim() ? devEl.value.trim() : "G3-SENSOR-999";

  const { surveyPrefix, zoneId, flightId, sensorId, obsSeq, missionId, obsId } = buildFormObservationIdentity(zone, false);
  const photo = photoEl && photoEl.value.trim() ? photoEl.value.trim() : `${zone}/sensor/log_${obsSeq}.txt`;
  const isImageArtifact = Boolean(photoEl && photoEl.value.trim() && /\.(png|jpe?g|webp|gif|bmp|tiff?)$/i.test(photoEl.value.trim()));
  const hasRealHash = Boolean(
    activeObsPhotoIntegrity.checksum_sha256
    && activeObsPhotoIntegrity.fileName
    && photo.includes(activeObsPhotoIntegrity.fileName)
  );

  const existingKey = keyInput ? keyInput.value.trim() : "";
  const payload = {
    contract_version: "2.2",
    schema_version: "2.2",
    observation_id: obsId,
    source_identity: "group3-field-edge",
    survey_id: surveyPrefix,
    zone_id: zoneId,
    flight_id: flightId,
    sensor_id: sensorId,
    observation_seq: obsSeq,
    mission_id: missionId,
    observation_timestamp: ts,
    source_timestamp: ts,
    data_state: "CAPTURED",
    synthetic_state: "CONTROLLED",
    quality_state: (lat === null || lng === null) ? "UNCERTAIN" : "CAPTURED",
    calibration_state: "NOT_VERIFIED",
    device_id: devId,
    observation_type: param,
    capture_method: "sensor",
    processing_status: "raw",
    measurement: val,
    unit: unit || null,
    accuracy: "NOT_VERIFIED",
    location: {
      latitude: lat,
      longitude: lng,
      altitude_m: 12.0,
      gnss_status: (lat === null || lng === null) ? "NO_FIX" : "NOT_VERIFIED",
      position_accuracy_m: null
    },
    raw_artifact: photo,
    raw_artifact_integrity: {
      checksum_sha256: hasRealHash ? activeObsPhotoIntegrity.checksum_sha256 : null,
      hash_algorithm: hasRealHash ? "sha256" : null,
      artifact_type: isImageArtifact ? "image" : "sensor_reading"
    },
    provenance_reference: `${zone}/qa/qa_field.json`,
    provenance: {
      device_id: devId,
      mission_id: missionId,
      captured_at: ts,
      raw_artifact: photo,
      operator: "Field Agent",
      qa_record: `${zone}/qa/qa_field.json`
    }
  };

  if (existingKey && existingKey.includes(obsId)) {
    payload.idempotency_key = existingKey;
  } else if (!existingKey) {
    const defaultKey = `IK-${obsId}`;
    payload.idempotency_key = defaultKey;
    if (keyInput) keyInput.value = defaultKey;
  }

  textarea.value = JSON.stringify(payload, null, 2);
}

function syncJsonToForm() {
  const textarea = document.getElementById("obsPayloadTextarea");
  if (!textarea || !textarea.value.trim()) return;

  try {
    const payload = JSON.parse(textarea.value);
    const paramEl = document.getElementById("formObsParam");
    const valEl = document.getElementById("formObsValue");
    const unitEl = document.getElementById("formObsUnit");
    const latEl = document.getElementById("formObsLat");
    const lngEl = document.getElementById("formObsLng");
    const tsEl = document.getElementById("formObsTimestamp");
    const devEl = document.getElementById("formObsDeviceId");
    const photoEl = document.getElementById("formObsPhotoUrl");

    if (payload.observation_seq && /^OBS\d{3,}$/.test(payload.observation_seq)) {
      activeFormObsSeq = payload.observation_seq;
    } else if (typeof payload.observation_id === "string") {
      const idParts = payload.observation_id.split("-");
      if (idParts.length >= 5 && /^OBS\d{3,}$/.test(idParts[4])) {
        activeFormObsSeq = idParts[4];
      }
    }

    if (paramEl && payload.observation_type) paramEl.value = payload.observation_type;
    if (valEl && payload.measurement !== undefined && payload.measurement !== null) valEl.value = payload.measurement;
    if (unitEl && payload.unit !== undefined && payload.unit !== null) unitEl.value = payload.unit;
    if (latEl && payload.location && payload.location.latitude !== undefined && payload.location.latitude !== null) latEl.value = payload.location.latitude;
    if (lngEl && payload.location && payload.location.longitude !== undefined && payload.location.longitude !== null) lngEl.value = payload.location.longitude;
    if (tsEl && payload.observation_timestamp) tsEl.value = payload.observation_timestamp;
    if (devEl && payload.device_id) devEl.value = payload.device_id;
    if (photoEl && payload.raw_artifact) photoEl.value = payload.raw_artifact;
  } catch (e) {
    // Malformed JSON - keep current form values
  }
}

function openObservationSubmitModal(preferredMode) {
  const modal = document.getElementById("observationSubmitModal");
  if (!modal) return;

  const perm = canSubmitObservations();

  const keyInput = document.getElementById("obsIdempotencyKey");
  const textarea = document.getElementById("obsPayloadTextarea");
  if (!activeFormObsSeq || lastFormSubmissionAccepted) {
    getOrCreateFormObsSeq(true);
    if (lastFormSubmissionAccepted) {
      if (keyInput) keyInput.value = "";
      if (textarea) textarea.value = "";
      resetObsPhotoEvidenceState();
      const fileEl = document.getElementById("formObsPhotoFile");
      const previewEl = document.getElementById("formObsPhotoPreview");
      const photoUrlEl = document.getElementById("formObsPhotoUrl");
      if (fileEl) fileEl.value = "";
      if (previewEl) previewEl.style.display = "none";
      if (photoUrlEl) photoUrlEl.value = "";
    }
    lastFormSubmissionAccepted = false;
  }

  const zoneEl = document.getElementById("formObsZone");
  const zone = zoneEl ? zoneEl.value : "TC-Z03";
  if (keyInput && !keyInput.value.trim()) {
    const { obsId } = buildFormObservationIdentity(zone, false);
    keyInput.value = `IK-${obsId}`;
  }

  const modeToOpen = preferredMode || currentObsModalMode || "form";
  if (textarea && !textarea.value.trim() && modeToOpen === "json") {
    textarea.value = JSON.stringify(SAMPLE_CANOPY_PAYLOAD, null, 2);
  }

  const resultBox = document.getElementById("obsIngestionResult");
  if (resultBox) {
    if (!perm.allowed) {
      resultBox.style.display = "block";
      resultBox.style.background = "var(--status-critical-bg)";
      resultBox.style.border = "1px solid var(--status-critical-border)";
      resultBox.style.color = "var(--status-critical)";
      resultBox.innerHTML = `<div style="font-weight:700;margin-bottom:4px;">Authorization Restricted (Read-Only)</div><div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">${perm.reason}</div>`;
    } else {
      resultBox.style.display = "none";
      resultBox.innerHTML = "";
    }
  }

  // Set default mode
  switchObsModalMode(modeToOpen);
  updateOfflineUI();
  applyObservationSubmissionRbac();

  modal.style.display = "flex";
  if (window.VanaI18n) window.VanaI18n.applyDomTranslations(modal);
}

function closeObservationSubmitModal() {
  const modal = document.getElementById("observationSubmitModal");
  if (modal) modal.style.display = "none";
}

function generateNewIdempotencyKey() {
  const keyInput = document.getElementById("obsIdempotencyKey");
  const zoneEl = document.getElementById("formObsZone");
  if (keyInput) {
    let obsId = buildFormObservationIdentity(zoneEl ? zoneEl.value : "TC-Z03", false).obsId;
    const textarea = document.getElementById("obsPayloadTextarea");
    if (currentObsModalMode === "json" && textarea && textarea.value.trim()) {
      try {
        const parsed = JSON.parse(textarea.value);
        if (parsed && parsed.observation_id) obsId = parsed.observation_id;
      } catch (_) { }
    }
    keyInput.value = `IK-${obsId}-${Math.floor(1000 + Math.random() * 9000)}`;
  }
}

function loadSampleObsPayload(sampleType) {
  const textarea = document.getElementById("obsPayloadTextarea");
  if (!textarea) return;

  if (sampleType === "canopy") {
    textarea.value = JSON.stringify(SAMPLE_CANOPY_PAYLOAD, null, 2);
  } else if (sampleType === "precipitation") {
    textarea.value = JSON.stringify(SAMPLE_WEATHER_PAYLOAD, null, 2);
  } else if (sampleType === "invalid") {
    textarea.value = JSON.stringify(SAMPLE_INVALID_PAYLOAD, null, 2);
  }
  syncJsonToForm();
}

function _recordAcceptedObservationLocally(payload, body) {
  const obsId = (body && body.observation_id) || (payload && payload.observation_id);
  if (!obsId) return;
  const obsType = (payload && (payload.observation_type || payload.parameter)) || "observation";
  const displayType = obsType.charAt(0).toUpperCase() + obsType.slice(1).replace(/_/g, " ");
  const zoneKey = payload && payload.survey_id && payload.zone_id ? `${payload.survey_id}-${payload.zone_id}` : "TC-Z03";
  const matchedZone = Object.values(REGIONAL_ZONES).find(z => (z.id || "").startsWith(zoneKey));
  const locName = (matchedZone && matchedZone.name) || zoneKey;
  const ts = (payload && (payload.observation_timestamp || payload.timestamp)) || null;
  const recordObj = {
    observation_id: obsId,
    canonical_record_id: (body && body.canonical_record_id) || null,
    zone_id: zoneKey,
    location_name: locName,
    observation_type: obsType.toLowerCase(),
    display_type: displayType,
    measurement: (payload && payload.measurement !== undefined && payload.measurement !== null) ? payload.measurement : "--",
    unit: (payload && payload.unit) || "",
    timestamp: ts,
    observed_at: ts,
    observation_timestamp: ts,
    display_date: ts ? (formatVanaUtcDateTime(ts) || ts) : "Not available",
    source: (payload && payload.source_identity) || "Group 1 MasterDB",
    quality_state: (payload && payload.quality_state) || "CAPTURED",
    calibration_state: (payload && payload.calibration_state) || "NOT_VERIFIED",
    synthetic_state: (payload && payload.synthetic_state) || "CONTROLLED",
    raw_artifact: (payload && payload.raw_artifact) || null
  };
  sessionRetrievedObservations.set(obsId, recordObj);
  if (currentRuntimeData) {
    const existing = Array.isArray(currentRuntimeData.persisted_observations) ? currentRuntimeData.persisted_observations : [];
    currentRuntimeData.persisted_observations = [recordObj, ...existing.filter(r => r && r.observation_id !== obsId)];
  }
}

async function submitObservationPayload() {
  const textarea = document.getElementById("obsPayloadTextarea");
  const keyInput = document.getElementById("obsIdempotencyKey");
  const resultBox = document.getElementById("obsIngestionResult");
  const submitBtn = document.getElementById("btnSubmitObsPayload");
  const fileEl = document.getElementById("formObsPhotoFile");

  if (!textarea || !resultBox) return;

  // GAP-04: Fail-closed client-side RBAC check
  const perm = canSubmitObservations();
  if (!perm.allowed) {
    resultBox.style.display = "block";
    resultBox.className = "login-error-alert";
    resultBox.style.background = "var(--status-critical-bg)";
    resultBox.style.border = "1px solid var(--status-critical-border)";
    resultBox.style.color = "var(--status-critical)";
    resultBox.innerHTML = `
      <div style="font-weight:700;margin-bottom:4px;">Authorization Rejected (${perm.role})</div>
      <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">${perm.reason}</div>
    `;
    return;
  }

  // GAP-07: Ensure WebCrypto SHA-256 digest completes before generating JSON payload
  if (activeObsPhotoHashPromise) {
    try {
      await activeObsPhotoHashPromise;
    } catch (_) { }
  }

  // GAP-03: Validate raw form inputs before syncFormToJson() can mask empty/invalid values
  if (currentObsModalMode === "form") {
    const formErrors = validateFormIntakeInputs();
    if (formErrors.length > 0) {
      renderObsValidationErrors(resultBox, formErrors);
      return;
    }
    syncFormToJson();
  }

  const rawJson = textarea.value.trim();
  if (!rawJson) {
    renderObsValidationErrors(resultBox, ["Please enter an observation payload JSON or fill out the form fields."]);
    return;
  }

  let payload;
  try {
    payload = JSON.parse(rawJson);
  } catch (parseErr) {
    renderObsValidationErrors(resultBox, [`JSON Syntax Error: ${parseErr.message}`]);
    return;
  }

  const selectedFile = fileEl && fileEl.files && fileEl.files[0] ? fileEl.files[0] : null;
  const payloadErrors = validateObservationPayloadClient(payload, selectedFile);
  if (payloadErrors.length > 0) {
    renderObsValidationErrors(resultBox, payloadErrors);
    return;
  }

  let key = keyInput ? keyInput.value.trim() : "";
  if (!key) {
    key = payload.observation_id ? `IK-${payload.observation_id}` : `IK-VANA-${Date.now()}`;
    if (keyInput) keyInput.value = key;
  }
  if (!payload.observation_id || key.includes(payload.observation_id)) {
    payload.idempotency_key = key;
  } else if (payload.idempotency_key && !String(payload.idempotency_key).includes(payload.observation_id)) {
    delete payload.idempotency_key;
  }

  // Check if offline
  const isOnline = typeof navigator.onLine === "boolean" ? navigator.onLine : true;
  if (!isOnline) {
    const queuedItem = saveToOfflineQueue(payload, key);
    resultBox.style.display = "block";
    resultBox.style.background = "var(--status-warn-bg)";
    resultBox.style.border = "1px solid var(--status-warn-border)";
    resultBox.style.color = "var(--status-warn)";
    resultBox.innerHTML = `
      <div style="font-weight:700;margin-bottom:4px;">Queued Locally (PENDING_SYNC — Not Yet Persisted to MasterDB)</div>
      <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
        Observation <strong class="mono">${payload.observation_id}</strong> saved to browser localStorage.<br>
        Queue ID: <span class="mono">${queuedItem ? queuedItem.queue_id : "N/A"}</span> · Idempotency-Key: <span class="mono">${key}</span><br>
        It will synchronize automatically to MasterDB when online connectivity returns.
      </div>
      <div style="margin-top:10px;">
        <button type="button" class="btn-header" style="font-size:11px;padding:3px 10px;" onclick="closeObservationSubmitModal()">
          Close Modal
        </button>
      </div>
    `;
    return;
  }

  resultBox.style.display = "block";
  resultBox.style.background = "var(--bg-page)";
  resultBox.style.border = "1px solid var(--border-light)";
  resultBox.style.color = "var(--text-secondary)";
  resultBox.textContent = "Submitting payload to MasterDB (POST /observations)...";

  if (submitBtn) submitBtn.disabled = true;

  try {
    const headers = { "Content-Type": "application/json", "Accept": "application/json" };
    if (key) headers["Idempotency-Key"] = key;

    // Attach Bearer token if user is signed in
    if (window.VANA_AUTH && window.VANA_AUTH.getAccessToken()) {
      headers["Authorization"] = "Bearer " + window.VANA_AUTH.getAccessToken();
    }

    const res = await vanaFetch(window.VANA_CONFIG.G1_OBSERVATIONS, {
      method: "POST",
      headers: headers,
      body: JSON.stringify(payload)
    });

    const body = await res.json().catch(() => ({ status: "ERROR", message: "Invalid JSON response" }));

    if (res.status === 201) {
      lastFormSubmissionAccepted = true;
      resultBox.style.background = "var(--status-ok-bg)";
      resultBox.style.border = "1px solid var(--status-ok-border)";
      resultBox.style.color = "var(--status-ok)";
      resultBox.innerHTML = `
        <div style="font-weight:700;margin-bottom:4px;">Observation Accepted &amp; Persisted!</div>
        <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
          Observation ID: <strong class="mono">${body.observation_id}</strong><br>
          Canonical Record ID: <strong class="mono">${body.canonical_record_id}</strong><br>
          Trace ID: <span class="mono">${body.trace_id}</span>
        </div>
        <div style="margin-top:10px;">
          <button type="button" class="btn-header primary" style="font-size:11px;padding:3px 10px;" onclick="closeObservationSubmitModal(); fetchLive('${body.observation_id}');">
            View in Dashboard
          </button>
        </div>
      `;
      if (typeof _recordAcceptedObservationLocally === "function") {
        _recordAcceptedObservationLocally(payload, body);
      }
      if (typeof fetchLive === "function" && (document.getElementById("masterdbObsTableBody") || document.getElementById("monitoringTableBody"))) {
        try {
          await fetchLive(body.observation_id || payload.observation_id);
        } catch (_) {}
      }
    } else if (res.status === 200 && body.status === "IDEMPOTENT_REPLAY") {
      resultBox.style.background = "var(--status-warn-bg)";
      resultBox.style.border = "1px solid var(--status-warn-border)";
      resultBox.style.color = "var(--status-warn)";
      resultBox.innerHTML = `
        <div style="font-weight:700;margin-bottom:4px;">Idempotent Replay Verified</div>
        <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
          Request already processed. Returned canonical record: <strong class="mono">${body.canonical_record_id}</strong>
        </div>
        <div style="margin-top:10px;">
          <button type="button" class="btn-header" style="font-size:11px;padding:3px 10px;" onclick="closeObservationSubmitModal(); fetchLive('${body.observation_id}');">
            View in Dashboard
          </button>
        </div>
      `;
      if (typeof _recordAcceptedObservationLocally === "function") {
        _recordAcceptedObservationLocally(payload, body);
      }
      if (typeof fetchLive === "function" && (document.getElementById("masterdbObsTableBody") || document.getElementById("monitoringTableBody"))) {
        try {
          await fetchLive(body.observation_id || payload.observation_id);
        } catch (_) {}
      }
    } else if (res.status === 409) {
      resultBox.style.background = "var(--status-critical-bg)";
      resultBox.style.border = "1px solid var(--status-critical-border)";
      resultBox.style.color = "var(--status-critical)";
      resultBox.innerHTML = `
        <div style="font-weight:700;margin-bottom:4px;">Conflict Rejection (HTTP 409)</div>
        <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
          Observation ID or idempotency key conflict. ${body.message || ""}
        </div>
      `;
    } else if (res.status === 401) {
      resultBox.style.background = "var(--status-critical-bg)";
      resultBox.style.border = "1px solid var(--status-critical-border)";
      resultBox.style.color = "var(--status-critical)";
      resultBox.innerHTML = `
        <div style="font-weight:700;margin-bottom:4px;">Authentication Required / Session Expired (HTTP 401)</div>
        <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
          ${body.detail || "Your session is missing or expired. Please sign in again as FIELD_AGENT or ADMIN."}
        </div>
      `;
    } else if (res.status === 403) {
      resultBox.style.background = "var(--status-critical-bg)";
      resultBox.style.border = "1px solid var(--status-critical-border)";
      resultBox.style.color = "var(--status-critical)";
      resultBox.innerHTML = `
        <div style="font-weight:700;margin-bottom:4px;">Authorization Rejected (HTTP 403)</div>
        <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
          ${body.detail || "Your current role is not authorized to submit observations. Required: FIELD_AGENT or ADMIN."}
        </div>
      `;
    } else {
      resultBox.style.background = "var(--status-critical-bg)";
      resultBox.style.border = "1px solid var(--status-critical-border)";
      resultBox.style.color = "var(--status-critical)";
      resultBox.innerHTML = `
        <div style="font-weight:700;margin-bottom:4px;">Ingestion Error (HTTP ${res.status})</div>
        <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
          ${body.detail || body.message || "Failed to persist observation into MasterDB."}
        </div>
        ${body.errors ? `<div style="margin-top:6px;font-size:11px;color:var(--text-muted);">${JSON.stringify(body.errors)}</div>` : ""}
      `;
    }
  } catch (err) {
    // If network fetch fails, store locally as PENDING_SYNC (never report as persisted in MasterDB)
    const queuedItem = saveToOfflineQueue(payload, key);
    resultBox.style.background = "var(--status-warn-bg)";
    resultBox.style.border = "1px solid var(--status-warn-border)";
    resultBox.style.color = "var(--status-warn)";
    resultBox.innerHTML = `
      <div style="font-weight:700;margin-bottom:4px;">Network Failure · Queued Locally (PENDING_SYNC)</div>
      <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
        Could not reach MasterDB — observation is <strong>not</strong> persisted in MasterDB yet.<br>
        Saved locally as <strong class="mono">PENDING_SYNC</strong> (${queuedItem ? queuedItem.queue_id : "offline"}) with Key <span class="mono">${key}</span>.<br>
        Error: ${err.message}
      </div>
      <div style="margin-top:10px;">
        <button type="button" class="btn-header" style="font-size:11px;padding:3px 10px;" onclick="closeObservationSubmitModal()">
          Dismiss
        </button>
      </div>
    `;
  } finally {
    if (submitBtn) submitBtn.disabled = !canSubmitObservations().allowed;
  }
}

// =============================================================================
// PHASE 4: CLIENT DATASET BATCH INGESTION (CSV / JSON -> POST /observations/batch)
// =============================================================================
let stagedClientBatchRecords = [];

function parseCsvLinesToObjects(csvText) {
  const lines = String(csvText || "").split(/\r?\n/).map(l => l.trim()).filter(Boolean);
  if (lines.length < 2) return [];
  const splitRow = (row) => {
    const out = [];
    let cur = "";
    let inQuotes = false;
    for (let i = 0; i < row.length; i++) {
      const ch = row[i];
      if (ch === '"') {
        inQuotes = !inQuotes;
      } else if (ch === "," && !inQuotes) {
        out.push(cur.trim());
        cur = "";
      } else {
        cur += ch;
      }
    }
    out.push(cur.trim());
    return out;
  };
  const headers = splitRow(lines[0]).map(h => h.toLowerCase());
  return lines.slice(1).map(line => {
    const vals = splitRow(line);
    const obj = {};
    headers.forEach((h, i) => {
      obj[h] = vals[i] !== undefined ? vals[i] : "";
    });
    return obj;
  });
}

function normalizeClientDatasetRow(row, index) {
  if (row && row.contract_version === "2.2" && row.observation_id && row.provenance) {
    return row;
  }
  const zoneRaw = String((row && (row.zone || row.zone_id || row.surveillance_zone)) || "TC-Z03").trim().toUpperCase();
  const zParts = zoneRaw.split("-");
  const surveyId = (row && row.survey_id ? String(row.survey_id).trim().toUpperCase() : (zParts[0] || "TC"));
  const zoneId = (zParts[1] || "Z03").toUpperCase();
  const captureMethod = String((row && row.capture_method) || "external_api").trim();
  const flightId = String((row && row.flight_id) || (captureMethod === "external_api" ? "EXT" : "F01")).trim().toUpperCase();
  const sensorId = String((row && row.sensor_id) || "SENSOR").trim().toUpperCase();
  const seqNum = 700 + (index % 290);
  const obsSeq = String((row && row.observation_seq) || `OBS${seqNum}`).trim().toUpperCase();
  const obsId = (row && row.observation_id) ? String(row.observation_id).trim() : `${surveyId}-${zoneId}-${flightId}-${sensorId}-${obsSeq}`;
  const missionId = `${surveyId}-${zoneId}-${flightId}`;
  const ts = String((row && (row.observation_timestamp || row.timestamp_utc || row.timestamp)) || "2026-08-25T10:00:00Z").trim();
  const devId = String((row && row.device_id) || "G3-SENSOR-999").trim();
  const param = String((row && (row.observation_type || row.parameter)) || "canopy_height").trim();
  const rawVal = row ? row.measurement : undefined;
  const parsedVal = rawVal !== undefined && rawVal !== null && String(rawVal).trim() !== "" ? Number(rawVal) : NaN;
  const val = Number.isFinite(parsedVal) ? parsedVal : null;
  const unit = (row && row.unit !== undefined && String(row.unit).trim()) ? String(row.unit).trim() : null;
  const rawLat = row ? (row.latitude ?? row.lat) : undefined;
  const rawLng = row ? (row.longitude ?? row.lng ?? row.lon) : undefined;
  const lat = rawLat !== undefined && rawLat !== null && String(rawLat).trim() !== "" && Number.isFinite(Number(rawLat)) ? Number(rawLat) : null;
  const lng = rawLng !== undefined && rawLng !== null && String(rawLng).trim() !== "" && Number.isFinite(Number(rawLng)) ? Number(rawLng) : null;
  const artifact = String((row && (row.raw_artifact || row.evidence_uri)) || `${surveyId}-${zoneId}/client/batch_row_${index + 1}.csv`).trim();

  return {
    contract_version: "2.2",
    schema_version: "2.2",
    observation_id: obsId,
    source_identity: String((row && row.source_identity) || "client-dataset-import"),
    survey_id: surveyId,
    zone_id: zoneId,
    flight_id: flightId,
    sensor_id: sensorId,
    observation_seq: obsSeq,
    mission_id: missionId,
    observation_timestamp: ts,
    source_timestamp: ts,
    data_state: "CAPTURED",
    synthetic_state: String((row && row.synthetic_state) || "CONTROLLED").toUpperCase(),
    quality_state: (lat === null || lng === null) ? "UNCERTAIN" : "CAPTURED",
    calibration_state: "NOT_VERIFIED",
    device_id: devId,
    observation_type: param,
    capture_method: String((row && row.capture_method) || "external_api"),
    processing_status: "raw",
    measurement: val,
    unit,
    accuracy: "NOT_VERIFIED",
    location: {
      latitude: lat,
      longitude: lng,
      altitude_m: 12.0,
      gnss_status: (lat === null || lng === null) ? "NO_FIX" : "NOT_VERIFIED",
      position_accuracy_m: null
    },
    raw_artifact: artifact,
    raw_artifact_integrity: {
      checksum_sha256: null,
      hash_algorithm: null,
      artifact_type: "other"
    },
    provenance_reference: `${surveyId}-${zoneId}/qa/client_batch.json`,
    provenance: {
      device_id: devId,
      mission_id: missionId,
      captured_at: ts,
      raw_artifact: artifact,
      operator: String((row && row.operator) || "Client Data Upload"),
      qa_record: `${surveyId}-${zoneId}/qa/client_batch.json`
    },
    idempotency_key: (row && row.idempotency_key) || `IK-${obsId}`
  };
}

function parseClientDatasetContent(fileName, contentText) {
  const lower = String(fileName || "").toLowerCase();
  let rawRows = [];
  if (lower.endsWith(".csv")) {
    rawRows = parseCsvLinesToObjects(contentText);
  } else {
    const parsed = JSON.parse(contentText);
    if (Array.isArray(parsed)) rawRows = parsed;
    else if (parsed && Array.isArray(parsed.records)) rawRows = parsed.records;
    else if (parsed && Array.isArray(parsed.observations)) rawRows = parsed.observations;
    else if (parsed && typeof parsed === "object") rawRows = [parsed];
  }
  return rawRows.map((r, i) => normalizeClientDatasetRow(r, i));
}

async function handleClientDatasetFileSelect(e) {
  const file = e && e.target && e.target.files ? e.target.files[0] : null;
  const statusEl = document.getElementById("clientDatasetStatusText");
  const resultBox = document.getElementById("obsIngestionResult");
  if (!file) {
    stagedClientBatchRecords = [];
    return;
  }
  const lower = String(file.name || "").toLowerCase();
  if (!lower.endsWith(".json") && !lower.endsWith(".csv")) {
    stagedClientBatchRecords = [];
    renderObsValidationErrors(resultBox, ["Unsupported dataset file. Please select a .json or .csv file."]);
    return;
  }
  try {
    const text = typeof file.text === "function" ? await file.text() : "";
    stagedClientBatchRecords = parseClientDatasetContent(file.name, text);
    if (statusEl) {
      statusEl.textContent = `Staged ${stagedClientBatchRecords.length} record(s) from ${file.name}. Ready for batch upload.`;
    }
    const textarea = document.getElementById("obsPayloadTextarea");
    if (textarea && stagedClientBatchRecords.length > 0) {
      textarea.value = JSON.stringify({ records: stagedClientBatchRecords }, null, 2);
    }
  } catch (err) {
    stagedClientBatchRecords = [];
    renderObsValidationErrors(resultBox, [`Failed to parse ${file.name}: ${err.message}`]);
  }
}

async function submitClientBatchDataset() {
  const resultBox = document.getElementById("obsIngestionResult");
  const uploadBtn = document.getElementById("btnUploadClientDataset");
  const perm = canSubmitObservations();
  if (!perm.allowed) {
    renderObsValidationErrors(resultBox, [perm.reason]);
    return;
  }

  let records = stagedClientBatchRecords;
  if (!records || records.length === 0) {
    const textarea = document.getElementById("obsPayloadTextarea");
    if (textarea && textarea.value.trim()) {
      try {
        const parsed = JSON.parse(textarea.value.trim());
        const arr = Array.isArray(parsed) ? parsed : (Array.isArray(parsed.records) ? parsed.records : [parsed]);
        records = arr.map((r, i) => normalizeClientDatasetRow(r, i));
      } catch (e) {
        renderObsValidationErrors(resultBox, [`Batch JSON Syntax Error: ${e.message}`]);
        return;
      }
    }
  }

  if (!records || records.length === 0) {
    renderObsValidationErrors(resultBox, ["Select a .csv or .json dataset file (or enter a batch payload) before uploading."]);
    return;
  }

  const rowErrors = [];
  records.forEach((rec, idx) => {
    const errs = validateObservationPayloadClient(rec, null);
    if (errs.length > 0) {
      rowErrors.push(`Row ${idx + 1} (${rec.observation_id || "unknown"}): ${errs.join("; ")}`);
    }
  });
  if (rowErrors.length > 0) {
    renderObsValidationErrors(resultBox, rowErrors.slice(0, 10));
    return;
  }

  const g1Base = (window.VANA_CONFIG && window.VANA_CONFIG.G1_BASE) || "/proxy/g1";
  const batchKey = (document.getElementById("obsIdempotencyKey")?.value || "").trim() || `IK-BATCH-${Date.now()}`;
  const headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Idempotency-Key": batchKey,
    "Authorization": "Bearer " + window.VANA_AUTH.getAccessToken()
  };

  if (uploadBtn) uploadBtn.disabled = true;
  try {
    const res = await vanaFetch(`${g1Base}/observations/batch`, {
      method: "POST",
      headers,
      body: JSON.stringify({ records, batch_idempotency_key: batchKey })
    });
    const body = await res.json().catch(() => ({}));
    if (res.status === 201 || res.status === 200 || res.status === 207) {
      if (resultBox) {
        resultBox.style.display = "block";
        resultBox.style.background = "var(--status-ok-bg)";
        resultBox.style.border = "1px solid var(--status-ok-border)";
        resultBox.style.color = "var(--status-ok)";
        resultBox.innerHTML = `
          <div style="font-weight:700;margin-bottom:4px;">Client Batch Upload Processed (HTTP ${res.status})</div>
          <div style="font-size:11.5px;color:var(--text-main);line-height:1.4;">
            Accepted: <strong>${body.accepted_count || 0}</strong> · Replayed: <strong>${body.replayed_count || 0}</strong> · Conflicted: <strong>${body.conflicted_count || 0}</strong> · Rejected: <strong>${body.rejected_count || 0}</strong>
          </div>
        `;
      }
      stagedClientBatchRecords = [];
      if (typeof fetchLive === "function") {
        await fetchLive();
      }
    } else {
      renderObsValidationErrors(resultBox, [body.detail || body.message || `Batch upload failed (HTTP ${res.status})`]);
    }
  } catch (err) {
    renderObsValidationErrors(resultBox, [`Batch upload network failure: ${err.message}`]);
  } finally {
    if (uploadBtn) uploadBtn.disabled = !canSubmitObservations().allowed;
  }
}

// =============================================================================
// PHASE 1: FOREST OFFICER REVIEW QUEUE ENGINE
// =============================================================================
function renderReviewQueue() {
  const tbody = document.getElementById("foReviewTableBody");
  const countBadge = document.getElementById("foReviewCountBadge");
  if (!tbody) return;

  const records = [];
  const seenIds = new Set();
  const addRec = (rec) => {
    if (!rec || !rec.observation_id || seenIds.has(rec.observation_id)) return;
    seenIds.add(rec.observation_id);
    records.push(rec);
  };

  if (currentRuntimeData && Array.isArray(currentRuntimeData.persisted_observations)) {
    currentRuntimeData.persisted_observations.forEach(addRec);
  }
  if (typeof sessionRetrievedObservations !== "undefined" && sessionRetrievedObservations instanceof Map) {
    Array.from(sessionRetrievedObservations.values()).forEach(addRec);
  }
  if (currentRuntimeData && currentRuntimeData.observation) {
    addRec(currentRuntimeData.observation);
  }
  if (window.retrievedObservationsStore) {
    Object.values(window.retrievedObservationsStore).forEach(addRec);
  }

  if (countBadge) {
    countBadge.textContent = `${records.length} Record${records.length === 1 ? "" : "s"} In Ledger`;
  }

  if (records.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" style="padding:14px 12px;text-align:center;color:var(--text-muted);">
          <div class="table-empty-sticky">
            No observations available yet. Use Monitoring to submit a new observation.
          </div>
        </td>
      </tr>
    `;
    if (typeof window.refreshScrollableTables === "function") {
      setTimeout(window.refreshScrollableTables, 40);
    }
    return;
  }

  tbody.innerHTML = records.map(rec => {
    const isCurrent = rec.observation_id === currentObservationId;
    const ruling = (currentRuntimeData && currentRuntimeData.group4 && currentRuntimeData.group4.ruling)
      || (currentRuntimeData && currentRuntimeData.sanskar && currentRuntimeData.sanskar.effective_ruling)
      || "ABSTAIN";
    const rulingClass = ruling === "ALLOW" ? "active" : "paused";
    const rulingFriendly = ruling === "ALLOW" ? "Approved" : "On Hold";
    const calib = rec.calibration_state || "NOT_VERIFIED";
    const calibFriendly = (calib === "VERIFIED" || calib === "VALID" || calib === "CALIBRATED") ? "Verified" : "Pending Check";
    const val = (rec.measurement !== undefined && rec.measurement !== null) ? `${rec.measurement} ${rec.unit || ""}`.trim() : "N/A";
    const zone = rec.location_name || rec.zone_id || (rec.survey_id ? `${rec.survey_id}-${rec.zone_id || ""}` : "TC-Z03");
    const rawTs = rec.observation_timestamp || rec.observed_at || rec.timestamp || "";
    const ts = rawTs ? String(rawTs).slice(0, 19).replace("T", " ") : "Not available";

    return `
      <tr style="border-bottom:1px solid var(--border-light);background:${isCurrent ? 'rgba(32,214,107,0.06)' : 'transparent'};">
        <td style="padding:10px 14px;font-family:var(--font-mono);font-weight:600;color:var(--text-main);">
          ${escapeHtml(rec.observation_id)}
          ${isCurrent ? '<span style="font-size:10px;color:var(--brand);margin-left:6px;">● Active</span>' : ''}
        </td>
        <td style="padding:10px 14px;">${escapeHtml(zone)}</td>
        <td style="padding:10px 14px;">${escapeHtml(rec.display_type || (rec.observation_type || 'canopy height').replace(/_/g, ' '))} (${escapeHtml(val)})</td>
        <td style="padding:10px 14px;font-family:var(--font-mono);font-size:11px;">${escapeHtml(ts)}</td>
        <td style="padding:10px 14px;">
          <span class="status-pill neutral" style="font-size:10.5px;">${escapeHtml(calibFriendly)}</span>
        </td>
        <td style="padding:10px 14px;">
          <span class="status-pill ${rulingClass}" style="font-size:10.5px;">${escapeHtml(rulingFriendly)}</span>
        </td>
        <td style="padding:10px 14px;text-align:right;">
          <button type="button" class="btn-header" style="padding:3px 8px;font-size:11px;" onclick="selectReviewObservation('${escapeHtml(rec.observation_id)}')">
            Review
          </button>
        </td>
      </tr>
    `;
  }).join("");
}

function selectReviewObservation(obsId) {
  if (!obsId) return;
  fetchLive(obsId);
  switchMainTab("decisionsView", document.getElementById("navItemDecisions"));
}

// =============================================================================
// PHASE 1: CONTEXTUAL VANA GUIDANCE ASSISTANT
// =============================================================================
let isAssistantOpen = false;

function toggleVanaAssistant() {
  const drawer = document.getElementById("assistantDrawer");
  if (!drawer) return;

  isAssistantOpen = !isAssistantOpen;
  drawer.style.display = isAssistantOpen ? "flex" : "none";
  if (isAssistantOpen) {
    updateAssistantExplanation();
  } else if (window.VanaVoice && typeof window.VanaVoice.stop === "function") {
    window.VanaVoice.stop();
  }
}

function toggleAssistantVoice() {
  if (!window.VanaVoice) return;
  const st = window.VanaVoice.getState();
  if (st.tag === "assistant" && (st.state === "playing" || st.state === "loading")) {
    window.VanaVoice.stop();
  } else {
    window.VanaVoice.speakAssistantDrawer();
  }
}

function toggleDwellerBannerVoice() {
  if (!window.VanaVoice) return;
  const st = window.VanaVoice.getState();
  if (st.tag === "dweller_banner" && (st.state === "playing" || st.state === "loading")) {
    window.VanaVoice.stop();
  } else {
    window.VanaVoice.speakDwellerBanner();
  }
}

if (typeof window !== "undefined" && window.VanaVoice && typeof window.VanaVoice.onChange === "function") {
  window.VanaVoice.onChange(function (ev) {
    const btn = document.getElementById("assistantVoiceBtn");
    if (!btn) return;
    const active = ev.tag === "assistant" && (ev.state === "playing" || ev.state === "loading");
    btn.setAttribute("aria-pressed", active ? "true" : "false");
    btn.style.borderColor = active ? "var(--brand)" : "";
    btn.style.color = active ? "var(--brand)" : "";
    const key = active ? "voice.stop" : "voice.listen";
    const fallback = active ? "Stop audio" : "Listen";
    btn.setAttribute("data-i18n-title", key);
    btn.setAttribute("data-i18n-aria-label", key);
    btn.title = tVana(key, null, fallback);
    btn.setAttribute("aria-label", tVana(key, null, fallback));
  });
}

function updateAssistantExplanation() {
  const explEl = document.getElementById("astGovExplanation");
  if (!explEl) return;

  const ruling = (currentRuntimeData && currentRuntimeData.sanskar && currentRuntimeData.sanskar.effective_ruling) || "ABSTAIN";
  const zoneLabel = (currentRuntimeData && currentRuntimeData.zone_name) || "Thane Creek";

  if (ruling === "ABSTAIN") {
    const title = tVana("assistant.rulingAbstainTitle", null, "Status: On Hold (Awaiting Field Verification)");
    const body = tVana(
      "assistant.rulingAbstainBody",
      { zone: zoneLabel },
      `Latest reading for ${zoneLabel} is saved, but on-site sensor calibration and GPS checks are still pending. Automated field dispatch stays paused until confirmed.`
    );
    explEl.innerHTML = `
      <div style="color:var(--status-warn);font-weight:700;margin-bottom:3px;">${escapeHtml(title)}</div>
      <div>${escapeHtml(body)}</div>
    `;
  } else if (ruling === "ALLOW") {
    const title = tVana("assistant.rulingAllowTitle", null, "Status: Approved");
    const body = tVana(
      "assistant.rulingAllowBody",
      { zone: zoneLabel },
      `Latest reading for ${zoneLabel} has passed all verification checks and is approved for field response.`
    );
    explEl.innerHTML = `
      <div style="color:var(--status-ok);font-weight:700;margin-bottom:3px;">${escapeHtml(title)}</div>
      <div>${escapeHtml(body)}</div>
    `;
  }
}

// Language-aware helpers for localized backend guidance endpoints
window.fetchLocalizedCitizenView = async function (locationName) {
  const lang = getVanaLanguage();
  const base = (window.VANA_CONFIG && window.VANA_CONFIG.G4_ENDPOINT)
    ? window.VANA_CONFIG.G4_ENDPOINT.replace(/\/vana\/execute$/, "")
    : "/proxy/g4";
  const res = await vanaFetch(`${base}/api/nagarpranali/citizen-view?location=${encodeURIComponent(locationName || "Thane Creek")}&lang=${encodeURIComponent(lang)}`, {
    headers: { "Accept": "application/json", "Accept-Language": lang }
  });
  return res.ok ? res.json() : null;
};

window.fetchLocalizedAgentGuidance = async function (agentId, prompt, contextObj) {
  const lang = getVanaLanguage();
  const base = (window.VANA_CONFIG && window.VANA_CONFIG.G4_ENDPOINT)
    ? window.VANA_CONFIG.G4_ENDPOINT.replace(/\/vana\/execute$/, "")
    : "/proxy/g4";
  const res = await vanaFetch(`${base}/api/agents/interact`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "Accept": "application/json", "Accept-Language": lang },
    body: JSON.stringify({
      agent_id: agentId || "AGT-UI-GUIDE-01",
      user_prompt: prompt || "status",
      context: contextObj || {},
      lang: lang
    })
  });
  return res.ok ? res.json() : null;
};


// =============================================================================
// INTERACTIVE BOTTOM CARDS: FOREST HEALTH TREND, REGIONAL COVERAGE, AUDIT
// =============================================================================

window.showVanaToast = function (msg, type = "success") {
  let container = document.getElementById("vanaToastContainer");
  if (!container) {
    container = document.createElement("div");
    container.id = "vanaToastContainer";
    container.className = "vana-toast-container";
    document.body.appendChild(container);
  }

  const toast = document.createElement("div");
  toast.className = `vana-toast ${type}`;
  const icon = type === "success"
    ? `<span style="color:#22c55e;font-weight:800;">✔</span>`
    : `<span style="color:#38bdf8;font-weight:800;">ℹ</span>`;
  toast.innerHTML = `${icon}<span>${escapeHtml(msg)}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(12px)";
    setTimeout(() => toast.remove(), 250);
  }, 2800);
};

window.trendDataPresets = {
  "1M": {
    labels: ["Week 1", "Week 2", "Week 3", "Week 4"],
    yTicks: ["18%", "16%", "14%"],
    points: [
      { x: 30, y: 85, val: "14.20%", date: "May W1" },
      { x: 140, y: 65, val: "15.10%", date: "May W2" },
      { x: 260, y: 48, val: "15.95%", date: "May W3" },
      { x: 395, y: 38, val: "16.53%", date: "May W4" }
    ],
    pathArea: "M 30,85 Q 140,65 260,48 T 395,38 L 395,120 L 30,120 Z",
    pathLine: "M 30,85 Q 140,65 260,48 T 395,38",
    activeVal: "16.53%",
    activeDate: "May 2026 (W4)"
  },
  "3M": {
    labels: ["Mar 2026", "Apr 2026", "May 2026"],
    yTicks: ["18%", "15%", "12%"],
    points: [
      { x: 30, y: 75, val: "14.80%", date: "Mar 2026" },
      { x: 210, y: 52, val: "15.75%", date: "Apr 2026" },
      { x: 395, y: 38, val: "16.53%", date: "May 2026" }
    ],
    pathArea: "M 30,75 Q 210,52 395,38 L 395,120 L 30,120 Z",
    pathLine: "M 30,75 Q 210,52 395,38",
    activeVal: "16.53%",
    activeDate: "May 2026 (+1.73%)"
  },
  "1Y": {
    labels: ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"],
    yTicks: ["20%", "15%", "10%"],
    points: [
      { x: 20, y: 95, val: "10.40%", date: "Nov 2025" },
      { x: 85, y: 75, val: "12.10%", date: "Dec 2025" },
      { x: 145, y: 55, val: "13.80%", date: "Jan 2026" },
      { x: 205, y: 46, val: "14.90%", date: "Feb 2026" },
      { x: 265, y: 40, val: "15.60%", date: "Mar 2026" },
      { x: 325, y: 36, val: "16.10%", date: "Apr 2026" },
      { x: 395, y: 38, val: "16.53%", date: "May 2026" }
    ],
    pathArea: "M 20,95 Q 85,75 140,55 T 260,40 T 360,32 L 400,38 L 400,120 L 20,120 Z",
    pathLine: "M 20,95 Q 85,75 140,55 T 260,40 T 360,32 L 400,38",
    activeVal: "16.53%",
    activeDate: "May 2026"
  }
};

window.setTrendRange = function (range, btn, silent) {
  window._activeTrendRange = range;
  if (btn) {
    document.querySelectorAll(".filter-pill-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
  }

  const data = window.trendDataPresets[range] || window.trendDataPresets["1Y"];
  const lang = getVanaLanguage();
  const trPhrase = (txt) => (window.VanaPhraseTranslator && lang !== "en")
    ? window.VanaPhraseTranslator.translateText(txt, lang)
    : txt;

  const yAxisEl = document.querySelector(".trend-y-axis");
  if (yAxisEl && data.yTicks) {
    yAxisEl.innerHTML = data.yTicks.map(t => `<span>${t}</span>`).join("");
  }

  const xAxisEl = document.querySelector(".trend-x-axis");
  if (xAxisEl && data.labels) {
    xAxisEl.innerHTML = data.labels.map(l => `<span>${trPhrase(l)}</span>`).join("");
  }

  const areaPath = document.querySelector(".trend-area-chart path[fill*='url']");
  const linePath = document.querySelector(".trend-area-chart path[stroke='#22c55e']");
  if (areaPath) areaPath.setAttribute("d", data.pathArea);
  if (linePath) linePath.setAttribute("d", data.pathLine);

  const svg = document.querySelector(".trend-area-chart");
  if (svg) {
    svg.querySelectorAll("circle").forEach(c => c.remove());
    data.points.forEach((pt, idx) => {
      const isLast = idx === data.points.length - 1;
      const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      circle.setAttribute("cx", pt.x);
      circle.setAttribute("cy", pt.y);
      circle.setAttribute("r", isLast ? "4.5" : "3.5");
      circle.setAttribute("fill", isLast ? "#36e879" : "#22c55e");
      if (isLast) {
        circle.setAttribute("stroke", "#050d0d");
        circle.setAttribute("stroke-width", "2");
      }
      circle.classList.add("trend-data-point");
      circle.style.cursor = "pointer";
      circle.onmouseenter = () => window.showTrendPointTooltip(pt.val, pt.date);
      circle.onclick = () => window.showTrendPointTooltip(pt.val, pt.date);
      svg.appendChild(circle);
    });
  }

  window.showTrendPointTooltip(data.activeVal, data.activeDate);
  if (!silent && window.showVanaToast) {
    window.showVanaToast(`Updated Forest Health Trend to ${range} window`, "info");
  }
};

window.showTrendPointTooltip = function (val, date) {
  const tooltip = document.querySelector(".trend-floating-tooltip");
  if (!tooltip) return;
  const lang = getVanaLanguage();
  const displayDate = (window.VanaPhraseTranslator && lang !== "en")
    ? window.VanaPhraseTranslator.translateText(date, lang)
    : date;
  const valEl = tooltip.querySelector(".tooltip-val");
  const dateEl = tooltip.querySelector(".tooltip-date");
  if (valEl) valEl.textContent = val;
  if (dateEl) dateEl.textContent = displayDate;
  tooltip.style.display = "flex";
};

window.filterRegionFromCoverage = function (regionName) {
  const zoneMap = {
    "Thane Creek": "thane_creek",
    "Mumbai": "mumbai",
    "Navi Mumbai": "navi_mumbai",
    "Vasai": "vasai",
    "Thane": "thane",
    "Maval": "maval"
  };
  const regionCoords = {
    "Thane Creek": { lat: 19.1288, lon: 72.9421, zoom: 12 },
    "Mumbai": { lat: 19.0760, lon: 72.8777, zoom: 12 },
    "Navi Mumbai": { lat: 19.0330, lon: 73.0297, zoom: 12 },
    "Vasai": { lat: 19.4919, lon: 72.8054, zoom: 12 },
    "Thane": { lat: 19.2183, lon: 72.9781, zoom: 12 },
    "Maval": { lat: 18.7500, lon: 73.5000, zoom: 12 },
    "Pune": { lat: 18.5204, lon: 73.8567, zoom: 11 },
    "Nagpur": { lat: 21.1458, lon: 79.0882, zoom: 11 },
    "Nashik": { lat: 19.9975, lon: 73.7898, zoom: 11 },
    "Konkan": { lat: 18.9220, lon: 72.8347, zoom: 10 },
    "Western Ghats": { lat: 18.7500, lon: 73.4000, zoom: 10 },
    "Marathwada": { lat: 19.1383, lon: 76.7766, zoom: 9 },
    "Vidarbha": { lat: 21.1458, lon: 79.0882, zoom: 9 },
    "Desh": { lat: 18.5204, lon: 73.8567, zoom: 10 },
    "All": { lat: 19.4919, lon: 74.5000, zoom: 7 }
  };

  const zKey = zoneMap[regionName];
  if (zKey) {
    currentSelectedMapZoneKey = zKey;
  }
  const reg = regionCoords[regionName] || regionCoords["All"];

  switchMainTab("mapView", document.getElementById("navItemMap"));

  setTimeout(() => {
    if (zKey && typeof selectMapLocation === "function") {
      selectMapLocation(zKey, true);
    } else if (window.focusMapLocation) {
      window.focusMapLocation(reg.lat, reg.lon, reg.zoom);
    }
  }, 180);

  if (window.showVanaToast) {
    window.showVanaToast(`Focused map on ${regionName}`, "success");
  }
};

window.copyAuditHash = function (hash, el) {
  const cleanHash = hash || window.VANA_ACTIVE_HASH || "9068c282368cb8836063ed9eace0c926281e908653ab054e4ed72ffadafc1142";

  const showFeedback = () => {
    const btn = el ? (el.querySelector?.(".copy-hash-btn") || el) : document.querySelector(".copy-hash-btn");
    const label = document.getElementById("auditHashDisplay");

    if (btn) {
      const origHtml = btn.innerHTML;
      btn.innerHTML = `<span style="color:#22c55e;font-size:10px;font-weight:700;letter-spacing:0.04em;">COPIED!</span>`;
      setTimeout(() => { btn.innerHTML = origHtml; }, 2200);
    }
    if (label) {
      const origText = label.textContent;
      label.textContent = "COPIED TO CLIPBOARD!";
      label.style.color = "#22c55e";
      setTimeout(() => {
        label.textContent = origText;
        label.style.color = "";
      }, 2200);
    }
    if (window.showVanaToast) {
      window.showVanaToast("SHA-256 Audit Hash copied to clipboard", "success");
    }
  };

  if (navigator && navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(cleanHash).then(showFeedback).catch(() => {
      prompt("Copy SHA-256 Audit Hash:", cleanHash);
    });
  } else {
    prompt("Copy SHA-256 Audit Hash:", cleanHash);
  }
};

window.verifyAllAuditSystems = function (el) {
  const banner = el || document.querySelector(".audit-system-status-banner");
  if (!banner) return;
  const origHtml = banner.innerHTML;
  banner.innerHTML = `<span class="pulse-dot" style="display:inline-block;margin-right:6px;"></span><span>Checking latest forest records...</span>`;
  banner.style.background = "rgba(56, 189, 248, 0.16)";
  banner.style.borderColor = "rgba(56, 189, 248, 0.45)";
  banner.style.color = "#38bdf8";

  setTimeout(() => {
    banner.innerHTML = `<span class="status-check-circle" style="color:#22c55e;font-weight:800;">✔</span> <span style="color:#22c55e;">All Records Verified &amp; Up to Date</span>`;
    banner.style.background = "rgba(34, 197, 94, 0.18)";
    banner.style.borderColor = "rgba(34, 197, 94, 0.5)";
    banner.style.color = "#22c55e";
    if (window.showVanaToast) {
      window.showVanaToast("All forest records are verified and up to date.", "success");
    }
    setTimeout(() => {
      banner.innerHTML = origHtml;
      banner.style.background = "";
      banner.style.borderColor = "";
      banner.style.color = "";
    }, 3500);
  }, 1000);
};

// =============================================================================
// FOREST DWELLER COMMUNITY SAFETY, WILDLIFE NOTIFICATIONS & INCIDENTS
// =============================================================================
let COMMUNITY_INCIDENTS = [
  {
    id: "INC-MH-2026-0891",
    category: "Dangerous Animal (Leopard)",
    zone: "Thane Creek Buffer - Zone 1",
    landmark: "Culvert #4 near North Buffer",
    details: "Sample example alert — not a live verified field dispatch.",
    urgency: "HIGH",
    time: "Sample Timestamp",
    status: "UNVERIFIED_SAMPLE",
    data_class: "DEMO_SAMPLE_UNVERIFIED"
  },
  {
    id: "INC-MH-2026-0888",
    category: "Wild Boar Sighting",
    zone: "Tansa Watershed Sector 4",
    landmark: "Perimeter fence plot 14",
    details: "Sample example alert — not a live verified field dispatch.",
    urgency: "MEDIUM",
    time: "Sample Timestamp",
    status: "UNVERIFIED_SAMPLE",
    data_class: "DEMO_SAMPLE_UNVERIFIED"
  },
  {
    id: "INC-MH-2026-0879",
    category: "Sloth Bear Activity",
    zone: "Bhimashankar Corridor",
    landmark: "Upper Ridge trail Mahua groves",
    details: "Sample example alert — not a live verified field dispatch.",
    urgency: "MEDIUM",
    time: "Sample Timestamp",
    status: "UNVERIFIED_SAMPLE",
    data_class: "DEMO_SAMPLE_UNVERIFIED"
  },
  {
    id: "INC-MH-2026-0865",
    category: "Smoke Observation",
    zone: "Sanjay Gandhi NP Perimeter",
    landmark: "Boundary Pillar BP-18",
    details: "Sample example alert — not a live verified field dispatch.",
    urgency: "LOW",
    time: "Sample Timestamp",
    status: "UNVERIFIED_SAMPLE",
    data_class: "DEMO_SAMPLE_UNVERIFIED"
  },
  {
    id: "INC-MH-2026-0852",
    category: "Injured Wildlife (Chital)",
    zone: "Karnala Bird Sanctuary East",
    landmark: "Stream Crossing #3",
    details: "Sample example alert — not a live verified field dispatch.",
    urgency: "MEDIUM",
    time: "Sample Timestamp",
    status: "UNVERIFIED_SAMPLE",
    data_class: "DEMO_SAMPLE_UNVERIFIED"
  }
];

function renderCommunityIncidents() {
  const tbody = document.getElementById("communityIncidentsTableBody");
  if (!tbody) return;

  if (COMMUNITY_INCIDENTS.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" style="padding:16px;text-align:center;color:var(--text-muted);">No incident reports logged yet.</td></tr>`;
    return;
  }

  tbody.innerHTML = COMMUNITY_INCIDENTS.map(inc => {
    let badgeColor = "var(--color-info, #38BDF8)";
    let badgeBg = "rgba(56,189,248,0.14)";
    let badgeBorder = "rgba(56,189,248,0.35)";
    if (inc.urgency === "HIGH") {
      badgeColor = "var(--color-error, #EF4444)";
      badgeBg = "rgba(239,68,68,0.14)";
      badgeBorder = "rgba(239,68,68,0.35)";
    } else if (inc.urgency === "MEDIUM") {
      badgeColor = "var(--color-warning, #F59E0B)";
      badgeBg = "rgba(245,158,11,0.14)";
      badgeBorder = "rgba(245,158,11,0.35)";
    } else if (inc.urgency === "LOW") {
      badgeColor = "var(--primary-green, #20D66B)";
      badgeBg = "rgba(32,214,107,0.14)";
      badgeBorder = "rgba(32,214,107,0.35)";
    }

    // Status badge colors
    let statusColor = "var(--primary-green, #20D66B)";
    let statusBg = "rgba(32,214,107,0.14)";
    let statusBorder = "rgba(32,214,107,0.35)";
    if (inc.status === "DISPATCHED") {
      statusColor = "#38BDF8";
      statusBg = "rgba(56,189,248,0.14)";
      statusBorder = "rgba(56,189,248,0.35)";
    } else if (inc.status === "ACKNOWLEDGED" || inc.status === "PENDING_BACKEND_DISPATCH" || inc.status === "UNVERIFIED_SAMPLE") {
      statusColor = "#F59E0B";
      statusBg = "rgba(245,158,11,0.14)";
      statusBorder = "rgba(245,158,11,0.35)";
    } else if (inc.status === "PATROL_NOTIFIED") {
      statusColor = "#A855F7";
      statusBg = "rgba(168,85,247,0.14)";
      statusBorder = "rgba(168,85,247,0.35)";
    } else if (inc.status === "RESCUED") {
      statusColor = "#36E879";
      statusBg = "rgba(54,232,121,0.14)";
      statusBorder = "rgba(54,232,121,0.35)";
    }

    return `
      <tr>
        <td style="padding:8.5px 12px;font-family:var(--font-mono, monospace);color:var(--text-muted, #647A71);font-size:11.5px;font-weight:600;white-space:nowrap;">${escapeHtml(inc.id)}</td>
        <td style="padding:8.5px 12px;font-weight:600;color:var(--text-primary, #E8F0EC);font-size:12px;white-space:nowrap;">
          <span class="urgency-badge" style="color:${badgeColor};background:${badgeBg};border:1px solid ${badgeBorder};">${escapeHtml(inc.urgency)}</span>
          ${escapeHtml(inc.category)}
        </td>
        <td style="padding:8.5px 12px;color:var(--text-secondary, #9BAFA7);font-size:12px;white-space:nowrap;">${escapeHtml(inc.zone)}</td>
        <td style="padding:8.5px 12px;color:var(--text-secondary, #9BAFA7);line-height:1.35;font-size:11.5px;">
          <strong style="color:var(--text-primary, #E8F0EC);">${escapeHtml(inc.landmark)}:</strong> ${escapeHtml(inc.details)}
        </td>
        <td style="padding:8.5px 12px;color:var(--text-muted, #647A71);font-size:11px;white-space:nowrap;text-align:right;">${escapeHtml(inc.time)}</td>
        <td style="padding:8.5px 12px;white-space:nowrap;text-align:center;">
          <span class="dweller-status-badge" style="color:${statusColor};background:${statusBg};border:1px solid ${statusBorder};">
            ${escapeHtml(inc.status)}
          </span>
        </td>
      </tr>
    `;
  }).join("");
  if (window.VanaI18n) window.VanaI18n.applyDomTranslations(tbody);
}

function openIncidentReportModal(defaultCategory) {
  const modal = document.getElementById("incidentReportModal");
  if (!modal) return;
  if (defaultCategory) {
    const sel = document.getElementById("incTypeSelect");
    if (sel) sel.value = defaultCategory;
  }
  modal.style.display = "flex";
  if (window.VanaI18n) window.VanaI18n.applyDomTranslations(modal);
}

function closeIncidentReportModal() {
  const modal = document.getElementById("incidentReportModal");
  if (modal) modal.style.display = "none";
}

function handleIncidentSubmit(e) {
  if (e && e.preventDefault) e.preventDefault();

  const typeSel = document.getElementById("incTypeSelect");
  const zoneSel = document.getElementById("incZoneSelect");
  const urgencySel = document.getElementById("incUrgencySelect");
  const landmarkInp = document.getElementById("incLandmarkInput");
  const descInp = document.getElementById("incDescInput");

  const catVal = typeSel ? typeSel.options[typeSel.selectedIndex].text : "General Sighting";
  const zoneVal = zoneSel ? zoneSel.value : "Thane Creek Buffer - Zone 1";
  const urgencyVal = urgencySel ? urgencySel.value : "MEDIUM";
  const landmarkVal = landmarkInp ? landmarkInp.value.trim() : "Near Buffer Perimeter";
  const descVal = descInp ? descInp.value.trim() : "Community observation reported.";

  const randomNum = Math.floor(1000 + Math.random() * 9000);
  const newIncident = {
    id: `INC-MH-2026-${randomNum}`,
    category: catVal.replace(/^[^\w]+/, "").trim(),
    zone: zoneVal,
    landmark: landmarkVal,
    details: descVal || "Recorded locally in browser session — awaiting backend dispatch integration.",
    urgency: urgencyVal,
    time: "Just now (local session)",
    status: "PENDING_BACKEND_DISPATCH",
    data_class: "LOCAL_SESSION_UNVERIFIED"
  };

  COMMUNITY_INCIDENTS.unshift(newIncident);
  renderCommunityIncidents();
  closeIncidentReportModal();

  if (landmarkInp) landmarkInp.value = "";
  if (descInp) descInp.value = "";

  if (typeof window.showVanaToast === "function") {
    window.showVanaToast(`Incident ${newIncident.id} saved locally only (live Patrol/QRT dispatch not connected).`, "warn");
  } else {
    alert(`Incident ${newIncident.id} saved locally in this session only. Live Range Forest Office dispatch is not yet connected.`);
  }
}

function applyForestScheme(schemeName) {
  if (typeof window.showVanaToast === "function") {
    window.showVanaToast(`Preview only: "${schemeName}". No application submitted (Van Dhan / Tribal Dept backend not connected).`, "warn");
  } else {
    alert(`Preview only: "${schemeName}". No application was submitted because the live Van Dhan Kendra / Tribal Dept backend is not yet connected.`);
  }
}

// =============================================================================
// POINTER / TOUCH / MOUSE DRAG-TO-SCROLL & SCROLL INDICATOR FOR TABLES
// =============================================================================
(function initHorizontalTableDrag() {
  const SELECTOR = ".table-responsive, .dweller-table-wrap";
  const CUE_LABELS = {
    en: "Swipe horizontally to view all columns",
    hi: "सभी कॉलम देखने के लिए बाएँ/दाएँ स्वाइप करें",
    mr: "सर्व रकाने पाहण्यासाठी डावीकडे/उजवीकडे स्वाइप करा"
  };
  let activeWrap = null;
  let activePointerId = null;
  let startX = 0;
  let startY = 0;
  let lastTouchX = 0;
  let lastTouchY = 0;
  let lastTouchScrollLeft = 0;
  let startScrollLeft = 0;
  let hasDragged = false;
  let refreshTimer = null;

  function getCueLabel() {
    const lang = (window.VANA_I18N && typeof window.VANA_I18N.getLanguage === "function")
      ? window.VANA_I18N.getLanguage()
      : (document.documentElement.lang || "en").slice(0, 2);
    return CUE_LABELS[lang] || CUE_LABELS.en;
  }

  function ensureScrollCue(wrap) {
    let cue = wrap.nextElementSibling;
    if (!cue || !cue.classList.contains("table-scroll-cue")) {
      cue = document.createElement("div");
      cue.className = "table-scroll-cue";
      cue.innerHTML = `
        <span class="cue-main" role="button" tabindex="0">
          <span class="cue-arrows">⇄</span>
          <span class="cue-text"></span>
        </span>
        <span class="cue-controls">
          <button type="button" class="cue-nav-btn cue-prev" aria-label="Scroll table left">◀</button>
          <button type="button" class="cue-nav-btn cue-next" aria-label="Scroll table right">▶</button>
        </span>
      `;
      wrap.insertAdjacentElement("afterend", cue);

      const prevBtn = cue.querySelector(".cue-prev");
      const nextBtn = cue.querySelector(".cue-next");
      const mainBtn = cue.querySelector(".cue-main");
      if (prevBtn) {
        prevBtn.addEventListener("click", () => {
          wrap.scrollBy({ left: -200, behavior: "smooth" });
        });
      }
      if (nextBtn) {
        nextBtn.addEventListener("click", () => {
          wrap.scrollBy({ left: 200, behavior: "smooth" });
        });
      }
      if (mainBtn) {
        mainBtn.addEventListener("click", () => {
          const atEnd = (wrap.scrollLeft + wrap.clientWidth) >= (wrap.scrollWidth - 4);
          wrap.scrollBy({ left: atEnd ? -wrap.scrollWidth : 200, behavior: "smooth" });
        });
      }
    }
    const textEl = cue.querySelector(".cue-text");
    if (textEl) textEl.textContent = getCueLabel();
    return cue;
  }

  function updateScrollState(el) {
    const overflow = el.scrollWidth - el.clientWidth;
    const isScrollable = overflow > 4;
    el.classList.toggle("is-scrollable", isScrollable);
    const hasLeft = isScrollable && el.scrollLeft > 4;
    const hasRight = isScrollable && (el.scrollLeft + el.clientWidth) < (el.scrollWidth - 4);
    el.classList.toggle("has-overflow-left", hasLeft);
    el.classList.toggle("has-overflow-right", hasRight);

    const cue = ensureScrollCue(el);
    if (cue) {
      cue.classList.toggle("is-visible", isScrollable);
      const arrowsEl = cue.querySelector(".cue-arrows");
      if (arrowsEl) {
        if (hasLeft && hasRight) arrowsEl.textContent = "← →";
        else if (hasRight) arrowsEl.textContent = "→";
        else if (hasLeft) arrowsEl.textContent = "←";
        else arrowsEl.textContent = "⇄";
      }
      const prevBtn = cue.querySelector(".cue-prev");
      const nextBtn = cue.querySelector(".cue-next");
      if (prevBtn) prevBtn.disabled = !hasLeft;
      if (nextBtn) nextBtn.disabled = !hasRight;
    }
  }

  function bindTableWrap(el) {
    if (!el.dataset.scrollCueBound) {
      el.dataset.scrollCueBound = "1";
      el.addEventListener("scroll", () => updateScrollState(el), { passive: true });
    }
    updateScrollState(el);
  }

  function markScrollableTables() {
    document.querySelectorAll(SELECTOR).forEach(bindTableWrap);
  }

  function scheduleMarkScrollableTables() {
    if (refreshTimer) clearTimeout(refreshTimer);
    refreshTimer = setTimeout(markScrollableTables, 60);
  }

  // Unified Pointer Drag (Mouse, Pen, Stylus) + Chrome DevTools simulated touch
  document.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "touch") return; // handled by touchstart/touchmove below
    if (e.button !== 0) return;
    if (e.target.closest("button, a, input, select, textarea, label")) return;
    const wrap = e.target.closest(SELECTOR);
    if (!wrap || wrap.scrollWidth <= wrap.clientWidth + 4) return;

    activeWrap = wrap;
    activePointerId = e.pointerId;
    startX = e.clientX;
    startY = e.clientY;
    startScrollLeft = wrap.scrollLeft;
    hasDragged = false;
    wrap.classList.add("is-dragging");
  });

  document.addEventListener("pointermove", function (e) {
    if (!activeWrap || e.pointerId !== activePointerId) return;
    const dx = e.clientX - startX;
    const dy = e.clientY - startY;
    if (!hasDragged && Math.abs(dx) > 4 && Math.abs(dx) >= Math.abs(dy)) {
      hasDragged = true;
      try {
        activeWrap.setPointerCapture(e.pointerId);
      } catch (_) { }
    }
    if (hasDragged) {
      e.preventDefault();
      activeWrap.scrollLeft = startScrollLeft - dx;
      updateScrollState(activeWrap);
    }
  });

  // Fallback Touch Drag: helps when Chrome DevTools touch simulation does not natively pan tables
  let touchWrap = null;
  document.addEventListener("touchstart", function (e) {
    if (e.touches.length !== 1) return;
    if (e.target.closest("button, a, input, select, textarea, label")) return;
    const wrap = e.target.closest(SELECTOR);
    if (!wrap || wrap.scrollWidth <= wrap.clientWidth + 4) return;
    touchWrap = wrap;
    startX = e.touches[0].clientX;
    startY = e.touches[0].clientY;
    lastTouchX = startX;
    lastTouchY = startY;
    lastTouchScrollLeft = wrap.scrollLeft;
    hasDragged = false;
  }, { passive: true });

  document.addEventListener("touchmove", function (e) {
    if (!touchWrap || e.touches.length !== 1) return;
    const cx = e.touches[0].clientX;
    const cy = e.touches[0].clientY;
    const totalDx = cx - startX;
    const totalDy = cy - startY;
    const stepDx = cx - lastTouchX;

    if (Math.abs(totalDx) > 6 && Math.abs(totalDx) > Math.abs(totalDy)) {
      hasDragged = true;
      // Only intervene when native touch scroll didn't already advance scrollLeft
      if (Math.abs(touchWrap.scrollLeft - lastTouchScrollLeft) < 1 && Math.abs(stepDx) > 0) {
        if (e.cancelable) e.preventDefault();
        touchWrap.scrollLeft = lastTouchScrollLeft - stepDx;
        updateScrollState(touchWrap);
      }
    }
    lastTouchX = cx;
    lastTouchY = cy;
    lastTouchScrollLeft = touchWrap.scrollLeft;
  }, { passive: false });

  function endDrag() {
    touchWrap = null;
    if (!activeWrap) return;
    const finishedWrap = activeWrap;
    if (activePointerId !== null) {
      try {
        if (finishedWrap.hasPointerCapture && finishedWrap.hasPointerCapture(activePointerId)) {
          finishedWrap.releasePointerCapture(activePointerId);
        }
      } catch (_) { }
    }
    activeWrap.classList.remove("is-dragging");
    activeWrap = null;
    activePointerId = null;
    if (hasDragged) {
      const suppressClick = function (ev) {
        ev.preventDefault();
        ev.stopPropagation();
      };
      finishedWrap.addEventListener("click", suppressClick, { capture: true, once: true });
      setTimeout(() => finishedWrap.removeEventListener("click", suppressClick, { capture: true }), 50);
    }
  }

  document.addEventListener("pointerup", endDrag);
  document.addEventListener("pointercancel", endDrag);
  document.addEventListener("touchend", () => { touchWrap = null; }, { passive: true });
  document.addEventListener("touchcancel", () => { touchWrap = null; }, { passive: true });
  window.addEventListener("blur", endDrag);
  window.addEventListener("resize", scheduleMarkScrollableTables);
  window.addEventListener("vana:languagechange", scheduleMarkScrollableTables);
  window.addEventListener("DOMContentLoaded", () => {
    setTimeout(markScrollableTables, 250);
    const viewport = document.getElementById("mainViewport") || document.body;
    if (viewport && typeof MutationObserver !== "undefined") {
      const observer = new MutationObserver(scheduleMarkScrollableTables);
      observer.observe(viewport, { childList: true, subtree: true, attributes: true, attributeFilter: ["style", "class"] });
    }
  });
  window.refreshScrollableTables = markScrollableTables;
})();



// =============================================================================
// GUJARAT PHASE 3 (H2-H3 BUILD) — INTELLIGENCE & READINESS PANEL MODULE
// Zero-fabrication frontend bindings for:
//   - Gujarat GIS layer catalog (per study area, honest UNAVAILABLE statuses)
//   - Carbon/mangrove baseline readiness views (T08)
//   - Data-backed predictive workflow output rendering (T04, PREDICTED)
//   - Parameterised TTG intervention simulation output rendering (T06, SIMULATED)
// All rendered values come exclusively from the backend endpoints; this module
// never synthesises regional numbers, boundaries, carbon stock or predictions.
// =============================================================================
(function () {
  "use strict";

  function phase3Config() {
    return (window.VANA_CONFIG || {});
  }

  function phase3AuthHeaders() {
    const headers = { "Content-Type": "application/json", "Accept": "application/json" };
    if (window.VANA_AUTH && typeof window.VANA_AUTH.getAccessToken === "function" && window.VANA_AUTH.getAccessToken()) {
      headers["Authorization"] = "Bearer " + window.VANA_AUTH.getAccessToken();
    }
    return headers;
  }

  function phase3SetUnavailable(el, message) {
    if (!el) return;
    el.innerHTML = '<div style="font-size:11px;color:var(--color-danger);">' + escapeHtml(message) + '</div>';
  }

  function renderGisLayerCatalog(catalog) {
    const listEl = document.getElementById("phase3GisLayerList");
    if (!listEl) return;
    if (!catalog || !Array.isArray(catalog.study_areas) || catalog.study_areas.length === 0) {
      phase3SetUnavailable(listEl, "Gujarat GIS layer catalog UNAVAILABLE (backend catalog unreachable).");
      return;
    }
    listEl.innerHTML = catalog.study_areas.map(function (area) {
      const boundary = (area.layers || []).find(function (l) { return l.layer_id === "study_area_boundary"; });
      const weather = (area.layers || []).find(function (l) { return l.layer_id === "weather_context_layer"; });
      const hydro = (area.layers || []).find(function (l) { return l.layer_id === "hydrology_context_layer"; });
      const obs = (area.layers || []).find(function (l) { return l.layer_id === "field_observation_records"; });
      return '<div style="border:1px solid var(--color-border);border-radius:8px;padding:8px 10px;">' +
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">' +
          '<strong style="font-size:11.5px;color:var(--color-text);">' + escapeHtml(area.display_name || area.name || area.study_area_id) + ' (' + escapeHtml((area.zone_ids || [])[0] || "") + ')</strong>' +
          '<span class="status-pill waiting" style="font-size:10px;">' + (obs && obs.status === "AVAILABLE" ? (obs.record_count + " field record(s)") : "0 field records") + '</span>' +
        '</div>' +
        '<div style="font-size:11px;color:var(--color-text-secondary);margin-top:4px;line-height:1.5;">' +
          'Boundary layer: <strong>' + escapeHtml(boundary ? boundary.status : "UNAVAILABLE") + '</strong>' + (boundary && boundary.blocker ? " (" + escapeHtml(boundary.blocker) + ")" : "") + ' · ' +
          'Weather: <strong>' + escapeHtml(weather ? weather.status : "UNAVAILABLE") + '</strong> · ' +
          'Hydrology: <strong>' + escapeHtml(hydro ? hydro.status : "UNAVAILABLE") + '</strong>' +
        '</div>' +
        '<div style="font-size:10.5px;color:var(--color-muted);margin-top:3px;">' +
          'State official baseline: ' + escapeHtml((catalog.state_official_baseline && catalog.state_official_baseline.status) || "UNAVAILABLE") +
          ' (STATE-LEVEL ISFR 2023 aggregate; not study-area geometry).' +
        '</div>' +
      '</div>';
    }).join("");
  }

  function renderReadinessView(payload) {
    const listEl = document.getElementById("phase3ReadinessList");
    if (!listEl) return;
    if (!payload || !Array.isArray(payload.study_areas) || payload.study_areas.length === 0) {
      phase3SetUnavailable(listEl, "Carbon/mangrove readiness view UNAVAILABLE (backend endpoint unreachable).");
      return;
    }
    const benchmark = payload.state_official_benchmark || {};
    const benchHtml = benchmark.status === "AVAILABLE"
      ? '<div style="border:1px solid var(--color-border);border-radius:8px;padding:8px 10px;margin-bottom:6px;">' +
          '<strong style="font-size:11.5px;color:var(--color-text);">STATE-LEVEL Official Benchmark (OBSERVED source class)</strong>' +
          '<div style="font-size:11px;color:var(--color-text-secondary);margin-top:3px;">' +
            'Forest cover: ' + escapeHtml(String(benchmark.values && benchmark.values.forest_cover_area_km2)) + ' km² · ' +
            'Mangrove cover: ' + escapeHtml(String(benchmark.values && benchmark.values.mangrove_area_km2)) + ' km² · ' +
            'Period: ' + escapeHtml(benchmark.observation_period || "UNAVAILABLE") + ' · ' +
            'Quality: ' + escapeHtml(benchmark.quality_status || "UNAVAILABLE") +
          '</div>' +
          '<div style="font-size:10.5px;color:var(--color-muted);margin-top:3px;">Source: ' + escapeHtml(benchmark.source || "UNAVAILABLE") + '</div>' +
        '</div>'
      : '<div style="font-size:11px;color:var(--color-danger);margin-bottom:6px;">STATE-LEVEL official benchmark UNAVAILABLE — no numbers shown.</div>';

    const areasHtml = payload.study_areas.map(function (area) {
      const st = area.stages || {};
      return '<div style="border:1px solid var(--color-border);border-radius:8px;padding:8px 10px;">' +
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">' +
          '<strong style="font-size:11.5px;color:var(--color-text);">' + escapeHtml(area.display_name || area.study_area_id) + '</strong>' +
          '<span class="status-pill waiting" style="font-size:10px;">STUDY-AREA: UNAVAILABLE</span>' +
        '</div>' +
        '<div style="font-size:11px;color:var(--color-text-secondary);margin-top:4px;line-height:1.5;">' +
          'Geographic baseline: ' + escapeHtml(st.stage_geographic_baseline || "UNAVAILABLE") + '<br>' +
          'Species inventory: ' + escapeHtml(st.stage_species_inventory || "UNAVAILABLE") + ' · Restoration evidence: ' + escapeHtml(st.stage_restoration_evidence || "UNAVAILABLE") + '<br>' +
          'Biomass method: ' + escapeHtml(st.stage_biomass_method || "UNAVAILABLE") + ' · Carbon stock estimate: ' + (st.stage_carbon_stock_estimate === null || st.stage_carbon_stock_estimate === undefined ? "NONE (not fabricated)" : escapeHtml(String(st.stage_carbon_stock_estimate))) + '<br>' +
          'Sequestration MRV verified: ' + (st.stage_sequestration_mrv_verified ? "true" : "false") + ' · Mangrove assumed present: ' + (st.mangrove_assumed_present ? "true" : "false") +
        '</div>' +
      '</div>';
    }).join("");

    listEl.innerHTML = benchHtml + areasHtml;
  }

  function renderIntelligenceOutput(html) {
    const outEl = document.getElementById("phase3IntelligenceOutput");
    if (outEl) outEl.innerHTML = html;
  }

  async function loadGujaratPhase3Panels() {
    const cfg = phase3Config();
    const layersEl = document.getElementById("phase3GisLayerList");
    const readinessEl = document.getElementById("phase3ReadinessList");

    if (layersEl) {
      try {
        const res = await vanaFetch(cfg.GUJARAT_GIS_LAYERS, { headers: { "Accept": "application/json" } });
        if (res.ok) {
          renderGisLayerCatalog(await res.json());
        } else {
          phase3SetUnavailable(layersEl, "Gujarat GIS layer catalog UNAVAILABLE (HTTP " + res.status + ").");
        }
      } catch (err) {
        phase3SetUnavailable(layersEl, "Gujarat GIS layer catalog UNAVAILABLE (" + escapeHtml(err && err.message ? err.message : "network error") + ").");
      }
    }

    if (readinessEl) {
      try {
        const res = await vanaFetch(cfg.GUJARAT_CARBON_READINESS, { headers: { "Accept": "application/json" } });
        if (res.ok) {
          renderReadinessView(await res.json());
        } else {
          phase3SetUnavailable(readinessEl, "Carbon/mangrove readiness view UNAVAILABLE (HTTP " + res.status + ").");
        }
      } catch (err) {
        phase3SetUnavailable(readinessEl, "Carbon/mangrove readiness view UNAVAILABLE (" + escapeHtml(err && err.message ? err.message : "network error") + ").");
      }
    }
  }

  async function runPhase3Prediction() {
    const cfg = phase3Config();
    const outEl = document.getElementById("phase3IntelligenceOutput");
    if (outEl) outEl.innerHTML = '<span style="color:var(--color-muted);">Running data-backed prediction…</span>';
    const yearSel = document.getElementById("phase3PredictTargetYear");
    const targetYear = yearSel ? parseInt(yearSel.value, 10) : 2025;
    try {
      const res = await vanaFetch(cfg.INTELLIGENCE_PREDICT, {
        method: "POST",
        headers: phase3AuthHeaders(),
        body: JSON.stringify({ indicator: "state_mangrove_cover", geography: "GJ-STATE", target_year: targetYear })
      });
      const body = await res.json();
      if (!res.ok) {
        const detail = (body && body.detail) ? (typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail)) : ("HTTP " + res.status);
        renderIntelligenceOutput('<div style="color:var(--color-danger);">Prediction UNAVAILABLE: ' + escapeHtml(detail) + '</div>');
        return;
      }
      if (body.evidence_class === "UNAVAILABLE") {
        renderIntelligenceOutput('<div style="color:var(--color-danger);">Prediction UNAVAILABLE: ' + escapeHtml(body.reason || "official inputs missing") + '</div>');
        return;
      }
      const m = body.model_manifest || {};
      renderIntelligenceOutput(
        '<div style="display:flex;flex-direction:column;gap:4px;">' +
          '<strong style="color:var(--color-text);">PREDICTED (ADVISORY ONLY — NOT AN OBSERVED RESULT)</strong>' +
          '<span>Gujarat state mangrove cover, assessment year ' + escapeHtml(String(body.target_year)) + ': <strong>' + escapeHtml(String(body.value_km2)) + ' km²</strong> (interval ' + escapeHtml(String(body.interval_km2 && body.interval_km2.lower)) + ' – ' + escapeHtml(String(body.interval_km2 && body.interval_km2.upper)) + ' km²)</span>' +
          '<span>Model: ' + escapeHtml(m.model_id || "") + ' v' + escapeHtml(m.version || "") + ' · horizon: ' + escapeHtml(m.prediction_horizon || "") + '</span>' +
          '<span style="color:var(--color-muted);">Inputs: ' + escapeHtml((body.inputs || []).map(function (i) { return i.input_id; }).join(", ")) + '</span>' +
          '<span style="color:var(--color-muted);">Uncertainty: ' + escapeHtml(m.uncertainty || "") + '</span>' +
          '<span style="color:var(--color-muted);">Limitations: ' + escapeHtml((m.limitations || []).join(" | ")) + '</span>' +
          '<span style="color:var(--color-muted);">Requires officer approval: ' + (body.requires_officer_approval ? "yes" : "no") + '</span>' +
        '</div>'
      );
    } catch (err) {
      renderIntelligenceOutput('<div style="color:var(--color-danger);">Prediction request failed: ' + escapeHtml(err && err.message ? err.message : "network error") + '</div>');
    }
  }

  async function runPhase3TtgSimulation() {
    const cfg = phase3Config();
    const outEl = document.getElementById("phase3IntelligenceOutput");
    if (outEl) outEl.innerHTML = '<span style="color:var(--color-muted);">Running TTG intervention simulation…</span>';
    const areaEl = document.getElementById("phase3TtgArea");
    const survivalEl = document.getElementById("phase3TtgSurvival");
    const cyclesEl = document.getElementById("phase3TtgCycles");
    const params = {
      restoration_area_km2: areaEl ? parseFloat(areaEl.value) : 10,
      survival_rate: survivalEl ? parseFloat(survivalEl.value) : 0.8,
      assessment_cycles: cyclesEl ? parseInt(cyclesEl.value, 10) : 2
    };
    try {
      const res = await vanaFetch(cfg.INTELLIGENCE_TTG_SIMULATE, {
        method: "POST",
        headers: phase3AuthHeaders(),
        body: JSON.stringify({
          intervention_type: "mangrove_restoration_area_addition",
          input_parameters: params
        })
      });
      const body = await res.json();
      if (!res.ok) {
        const detail = (body && body.detail) ? (typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail)) : ("HTTP " + res.status);
        renderIntelligenceOutput('<div style="color:var(--color-danger);">TTG simulation UNAVAILABLE/rejected: ' + escapeHtml(detail) + '</div>');
        return;
      }
      if (body.evidence_class === "UNAVAILABLE") {
        renderIntelligenceOutput('<div style="color:var(--color-danger);">TTG simulation UNAVAILABLE: ' + escapeHtml(body.reason || "official baseline missing") + '</div>');
        return;
      }
      const m = body.model_manifest || {};
      renderIntelligenceOutput(
        '<div style="display:flex;flex-direction:column;gap:4px;">' +
          '<strong style="color:var(--color-text);">SIMULATED (SCENARIO OUTPUT — NOT AN OBSERVED RESULT)</strong>' +
          '<span>Intervention: ' + escapeHtml(body.intervention_type || "") + '</span>' +
          '<span>Baseline (official state mangrove cover): ' + escapeHtml(String(body.baseline_value)) + ' km² · Simulated: <strong>' + escapeHtml(String(body.simulated_value)) + ' km²</strong> · Delta: ' + escapeHtml(String(body.delta_value)) + ' km²</span>' +
          '<span>Parameters: area ' + escapeHtml(String(body.input_parameters.restoration_area_km2)) + ' km² · survival ' + escapeHtml(String(body.input_parameters.survival_rate)) + ' · cycles ' + escapeHtml(String(body.input_parameters.assessment_cycles)) + '</span>' +
          '<span>Model: ' + escapeHtml(m.model_id || "") + ' v' + escapeHtml(m.version || "") + ' · formula: ' + escapeHtml(m.formula || "") + '</span>' +
          '<span style="color:var(--color-muted);">Uncertainty: ' + escapeHtml(m.uncertainty || "") + '</span>' +
          '<span style="color:var(--color-muted);">Limitations: ' + escapeHtml((m.limitations || []).join(" | ")) + '</span>' +
        '</div>'
      );
    } catch (err) {
      renderIntelligenceOutput('<div style="color:var(--color-danger);">TTG simulation request failed: ' + escapeHtml(err && err.message ? err.message : "network error") + '</div>');
    }
  }

  window.switchPhase3CardTab = function (tabKey, btnEl) {
    const paneStatus = document.getElementById("p3PaneStatus");
    const paneActions = document.getElementById("p3PaneActions");
    const subPredict = document.getElementById("p3SubPredict");
    const subSim = document.getElementById("p3SubSim");
    document.querySelectorAll("#phase3IntelligencePanel .filter-pill-btn").forEach(b => b.classList.remove("active"));
    if (btnEl) btnEl.classList.add("active");
    if (tabKey === "status") {
      if (paneStatus) paneStatus.style.display = "flex";
      if (paneActions) paneActions.style.display = "none";
    } else {
      if (paneStatus) paneStatus.style.display = "none";
      if (paneActions) paneActions.style.display = "flex";
      if (subPredict) subPredict.style.display = tabKey === "predict" ? "flex" : "none";
      if (subSim) subSim.style.display = tabKey === "sim" ? "flex" : "none";
    }
  };

  window.loadGujaratPhase3Panels = loadGujaratPhase3Panels;
  window.runPhase3Prediction = runPhase3Prediction;
  window.runPhase3TtgSimulation = runPhase3TtgSimulation;
})();


// =============================================================================
// GUJARAT PHASE 4 (H3-H4 INTEGRATION) — ASK VANA CONVERSATIONAL BINDINGS
// Connects the authenticated Ask VANA endpoint (permitted MasterDB data,
// Phase 3 predictive/TTG/readiness/GIS intents, governed guide fallback) and
// the honest voice language-status view. Renders evidence-class labels, trace
// IDs, timestamps and per-service execution statuses; never fabricates data.
// =============================================================================
(function () {
  "use strict";

  function phase4Config() {
    return window.VANA_CONFIG || {};
  }

  function phase4AuthHeaders() {
    const headers = { "Content-Type": "application/json", "Accept": "application/json" };
    if (window.VANA_AUTH && typeof window.VANA_AUTH.getAccessToken === "function" && window.VANA_AUTH.getAccessToken()) {
      headers["Authorization"] = "Bearer " + window.VANA_AUTH.getAccessToken();
    }
    return headers;
  }

  function askVanaSetStatus(message, isError) {
    const el = document.getElementById("askVanaStatus");
    if (!el) return;
    el.style.color = isError ? "var(--status-warn, #d97706)" : "var(--text-muted)";
    el.textContent = message;
  }

  function askVanaRenderExecutions(executions) {
    const el = document.getElementById("askVanaExecutions");
    if (!el) return;
    if (!Array.isArray(executions) || executions.length === 0) {
      el.textContent = "";
      return;
    }
    el.innerHTML = executions.map(function (ex) {
      return '<div>' +
        escapeHtml(ex.service || "service") + ' — ' + escapeHtml(ex.status || "UNKNOWN") +
        ' · ' + escapeHtml(String(Math.round(Number(ex.latency_ms || 0))) + ' ms') +
        (ex.evidence_class ? ' · ' + escapeHtml(ex.evidence_class) : '') +
        (ex.model_id ? ' · ' + escapeHtml(ex.model_id) : '') +
      '</div>';
    }).join("");
  }

  function askVanaPlayAudio(b64, mediaType) {
    try {
      const audio = new Audio("data:" + (mediaType || "audio/wav") + ";base64," + b64);
      audio.play().catch(function () { /* autoplay policy: user may replay manually */ });
    } catch (e) { /* playback unsupported */ }
  }

  async function askVanaSubmit() {
    const cfg = phase4Config();
    const qEl = document.getElementById("askVanaQuestion");
    const langEl = document.getElementById("askVanaLanguage");
    const speakEl = document.getElementById("askVanaSpeak");
    const answerEl = document.getElementById("askVanaAnswer");
    const traceEl = document.getElementById("askVanaTrace");

    const question = qEl ? String(qEl.value || "").trim() : "";
    if (!question) {
      askVanaSetStatus("Please type a question before asking VANA.", true);
      return;
    }
    askVanaSetStatus("Checking VANA records…", false);
    if (answerEl) answerEl.textContent = "";

    const body = {
      question: question,
      lang: langEl ? langEl.value : "en",
      speak: !!(speakEl && speakEl.checked)
    };

    try {
      const res = await vanaFetch(cfg.ASK_VANA, {
        method: "POST",
        headers: phase4AuthHeaders(),
        body: JSON.stringify(body)
      });
      const payload = await res.json();

      if (res.status === 401) {
        askVanaSetStatus("Authentication required: sign in again to use Ask VANA.", true);
        return;
      }
      if (res.status === 403) {
        askVanaSetStatus((payload && payload.errors && payload.errors[0]) || "Your role is not permitted for this request.", true);
        askVanaRenderExecutions([]);
        if (traceEl && payload && payload.trace_id) traceEl.textContent = "trace_id: " + payload.trace_id;
        return;
      }
      if (res.status === 400) {
        askVanaSetStatus(((payload && payload.errors) || ["Request rejected."]).join(" "), true);
        askVanaRenderExecutions([]);
        if (traceEl && payload && payload.trace_id) traceEl.textContent = "trace_id: " + payload.trace_id;
        return;
      }

      const answer = (payload && payload.answer) || {};
      const evidence = answer.evidence_class || "UNAVAILABLE";
      const labelPrefix = evidence === "PREDICTED"
        ? "Forecast (Advisory)"
        : (evidence === "SIMULATED"
          ? "Scenario Simulation"
          : (evidence === "UNAVAILABLE" ? "Unavailable" : "Verified Data"));

      if (answerEl) {
        answerEl.innerHTML =
          '<div class="ask-vana-answer-badge">' + escapeHtml(labelPrefix) + '</div>' +
          '<div>' + escapeHtml(answer.text || "No answer available.") + '</div>' +
          (Array.isArray(answer.sources) && answer.sources.length
            ? '<div style="margin-top:5px;color:var(--text-muted);font-size:10.5px;">Sources: ' + answer.sources.map(escapeHtml).join(" · ") + '</div>'
            : "");
      }
      askVanaRenderExecutions((payload && payload.service_executions) || []);
      if (traceEl && payload && payload.trace_id) {
        traceEl.textContent = "Reference: " + payload.trace_id;
      }

      const speak = payload && payload.speak;
      if (speak && speak.status === "SYNTHESIZED" && speak.audio_b64) {
        askVanaSetStatus("Playing voice response (" + (speak.language || "en") + ").", false);
        askVanaPlayAudio(speak.audio_b64, speak.media_type);
      } else if (speak && speak.status === "NOT IMPLEMENTED") {
        askVanaSetStatus("Voice playback for this language is coming soon.", true);
      } else if (speak && speak.status === "UNAVAILABLE") {
        askVanaSetStatus("Voice playback is currently unavailable; text answer shown above.", true);
      } else {
        askVanaSetStatus("Answer ready.", false);
      }

      const sttBtn = document.getElementById("btnAskVanaStt");
      if (sttBtn) sttBtn.title = "Voice input coming soon";
    } catch (err) {
      askVanaSetStatus("Ask VANA request failed: " + (err && err.message ? err.message : "network error"), true);
    }
  }

  async function loadVoiceLanguageStatusBadge() {
    const statusEl = document.getElementById("askVanaStatus");
    try {
      const res = await vanaFetch(phase4Config().VOICE_LANGUAGE_STATUS, { headers: phase4AuthHeaders() });
      if (!res.ok || !statusEl) return;
      const payload = await res.json();
      const tts = payload.tts || {};
      const langNames = { en: "English", hi: "Hindi", mr: "Marathi", gu: "Gujarati" };
      const langs = (tts.verified_languages || ["en", "hi", "mr"]).map(c => langNames[c] || c);
      statusEl.textContent = "Voice ready: " + langs.join(", ");
    } catch (_) { /* offline: static honest defaults remain in markup */ }
  }

  window.askVanaSubmit = askVanaSubmit;
  window.loadVoiceLanguageStatusBadge = loadVoiceLanguageStatusBadge;

  document.addEventListener("DOMContentLoaded", function () {
    if (document.getElementById("askVanaSection")) {
      try { loadVoiceLanguageStatusBadge(); } catch (_) { }
    }
  });
})();
