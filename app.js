// ==========================================================================
// EcoTrack AI - Dynamic Frontend Controller with Full Interactive Bindings
// ==========================================================================

const API_BASE_URL = "http://localhost:8000";

// Platform State Cache
let currentScore = 0.4;
let currentBreakdown = {
  transport: 0.0,
  electricity: 0.2,
  diet: 0.1,
  plastic: 0.1
};
let currentGrade = "A+";
let offsetCredits = 8.5;
let dailyTargetBaseline = 16.0;
let guardianName = "TerraGuardian";

// Article database for Footer Modals
const ARTICLES = {
  privacy: {
    title: "Privacy Framework & Carbon Telemetry",
    body: "At EcoTrack AI, your data telemetry (commutes, food choices, home energy usage) is handled with absolute privacy. We do not sell or share individual consumption patterns. All SQLite entries are stored locally on your device or in private sandboxed environments. Your environmental footprint is yours alone to inspect and improve."
  },
  terms: {
    title: "Terms of Digital Re-Wilding",
    body: "By engaging with the EcoTrack platform, you participate in our shared digital re-wilding project. Lowering your daily footprint builds your digital canopy and earns you virtual seeds. You agree to log consumption metrics honestly to maintain network trust. Offsetting credits purchased represent real investment in carbon sink partnerships."
  },
  ethics: {
    title: "Ethical AI Stewardship Framework",
    body: "The Spirit Guide coaching engine operates on green computing principles, using low-latency LLM pathways via Gemini 1.5. Recommendations are designed to be practical, local, and positive. We focus on structural changes (e.g. smart grid support, vegan meals) rather than individual guilt, encouraging cooperative climate stewardship."
  },
  ledger: {
    title: "Carbon Ledger Mechanics",
    body: "Every calculation logged is audited using standard global carbon coefficients. 1 Offset Credit equals 1 Metric Ton of CO2 equivalents sequestered. The local database tracks historical calculations as a ledger, helping you visualize long-term trends and claim certificates of carbon neutrality once offsets surpass accumulated emissions."
  }
};

document.addEventListener("DOMContentLoaded", () => {
  // 1. Initialize Icons
  lucide.createIcons();

  // --- TAB SWAPPING (Sidebar & Header Nav) ---
  const sidebarNavLinks = document.querySelectorAll(".sidebar-nav .nav-item");
  const headerNavLinks = document.querySelectorAll(".header-nav .header-nav-item");
  const tabSections = document.querySelectorAll(".tab-section");

  function switchTab(tabId) {
    // Hide all tab sections
    tabSections.forEach(sec => sec.classList.remove("active"));
    
    // Show selected section
    const targetSec = document.getElementById(`tab-${tabId}`);
    if (targetSec) {
      targetSec.classList.add("active");
    }

    // Update sidebar navigation active highlight
    sidebarNavLinks.forEach(link => {
      if (link.getAttribute("data-tab") === tabId) {
        link.classList.add("active");
      } else {
        link.classList.remove("active");
      }
    });

    // Update header nav active highlight to align
    headerNavLinks.forEach(link => {
      const text = link.innerText.toLowerCase().trim();
      // Match Analytics -> Dashboard, Ecosystem -> Afforestation, Portfolio -> Credits, Insights -> Energy
      if (
        (text === "analytics" && tabId === "dashboard") ||
        (text === "ecosystem" && tabId === "afforestation") ||
        (text === "portfolio" && tabId === "credits") ||
        (text === "insights" && tabId === "energy")
      ) {
        link.classList.add("active");
      } else {
        link.classList.remove("active");
      }
    });
  }

  // Sidebar Links Event Listeners
  sidebarNavLinks.forEach(link => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const tabId = link.getAttribute("data-tab");
      if (tabId) switchTab(tabId);
    });
  });

  // Header Links Event Listeners
  headerNavLinks.forEach(link => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const text = link.innerText.toLowerCase().trim();
      let tabId = "dashboard";
      if (text === "ecosystem") tabId = "afforestation";
      if (text === "portfolio") tabId = "credits";
      if (text === "insights") tabId = "energy";
      switchTab(tabId);
    });
  });

  // --- DRAWERS & MODALS TOGGLES ---
  const calcDrawer = document.getElementById("calc-drawer");
  const openCalcBtn = document.getElementById("open-calc-btn");
  const closeCalcBtn = document.getElementById("close-calc-btn");

  const infoModal = document.getElementById("info-modal");
  const closeInfoBtn = document.getElementById("close-info-modal-btn");

  const settingsModal = document.getElementById("settings-modal");
  const openSettingsBtn = document.getElementById("settings-btn");
  const closeSettingsBtn = document.getElementById("close-settings-modal-btn");

  const achievementsModal = document.getElementById("achievements-modal");
  const openAchBtn = document.getElementById("open-achievements-btn");
  const closeAchBtn = document.getElementById("close-achievements-btn");

  const historyModal = document.getElementById("history-modal");
  const openHistoryBtn = document.getElementById("open-history-btn");
  const closeHistoryBtn = document.getElementById("close-history-btn");

  // Toggle Function
  function toggleModal(modalEl, show = true) {
    if (show) {
      modalEl.classList.add("open");
    } else {
      modalEl.classList.remove("open");
    }
  }

  // Bind Openers
  openCalcBtn.addEventListener("click", () => toggleModal(calcDrawer, true));
  openSettingsBtn.addEventListener("click", (e) => {
    e.preventDefault();
    toggleModal(settingsModal, true);
  });
  openAchBtn.addEventListener("click", () => {
    populateAchievements();
    toggleModal(achievementsModal, true);
  });
  openHistoryBtn.addEventListener("click", () => {
    fetchHistoryData();
    toggleModal(historyModal, true);
  });

  // Bind Closers
  closeCalcBtn.addEventListener("click", () => toggleModal(calcDrawer, false));
  closeInfoBtn.addEventListener("click", () => toggleModal(infoModal, false));
  closeSettingsBtn.addEventListener("click", () => toggleModal(settingsModal, false));
  closeAchBtn.addEventListener("click", () => toggleModal(achievementsModal, false));
  closeHistoryBtn.addEventListener("click", () => toggleModal(historyModal, false));

  // Close modals on overlay background click
  [calcDrawer, infoModal, settingsModal, achievementsModal, historyModal].forEach(modal => {
    modal.addEventListener("click", (e) => {
      if (e.target === modal) toggleModal(modal, false);
    });
  });

  // --- PLATFORM INFORMATIONAL POPUPS ---
  const infoLinks = document.querySelectorAll(".info-link");
  infoLinks.forEach(link => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const articleKey = link.getAttribute("data-article");
      const article = ARTICLES[articleKey];
      if (article) {
        document.getElementById("info-modal-title").innerText = article.title;
        document.getElementById("info-modal-body").innerText = article.body;
        toggleModal(infoModal, true);
      }
    });
  });

  // --- SETTINGS FORM SUBMISSION ---
  const settingsForm = document.getElementById("settings-form");
  settingsForm.addEventListener("submit", (e) => {
    e.preventDefault();
    dailyTargetBaseline = parseFloat(document.getElementById("settings-baseline").value);
    guardianName = document.getElementById("settings-username").value;
    
    // Update dashboard profile
    document.getElementById("leaderboard-profile-name").innerText = `${guardianName} (You)`;
    document.querySelector(".user-badge span").innerText = `Guardian: ${guardianName}`;
    
    toggleModal(settingsModal, false);
    showToast("Settings updated successfully!");
  });

  // --- SIMULATED USER INTERACTIONS (Plant Trees & Buy Credits) ---
  const plantTreeButtons = document.querySelectorAll(".plant-tree-action");
  plantTreeButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      const project = btn.getAttribute("data-project");
      const savedAmount = project === "Amazon" ? 15 : 12;
      
      // Update score and balance
      currentScore = Math.max(0, currentScore - savedAmount);
      offsetCredits += (savedAmount / 1000); // 1 credit = 1000kg

      document.getElementById("score-val").innerText = currentScore.toFixed(1);
      document.getElementById("user-credits-val").innerText = `${offsetCredits.toFixed(3)} Credits`;
      
      // Re-trigger visual updates
      updateForestGrowthNode(calculateGrade(currentScore));
      
      showToast(`Planted a tree in ${project}! Saved ${savedAmount}kg CO2.`);
    });
  });

  const buyCreditsBtn = document.getElementById("buy-credits-btn");
  buyCreditsBtn.addEventListener("click", () => {
    offsetCredits += 5.0;
    document.getElementById("user-credits-val").innerText = `${offsetCredits.toFixed(3)} Credits`;
    showToast("Successfully purchased 5.0 offset credits. Balance audited.");
  });

  // --- CARBON CALCULATOR ENGINE INTERACTION ---
  const calcForm = document.getElementById("calc-form");
  calcForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const formData = {
      transport_mode: document.getElementById("transport_mode").value,
      distance_km: parseFloat(document.getElementById("distance_km").value),
      electricity_kwh: parseFloat(document.getElementById("electricity_kwh").value),
      diet: document.getElementById("diet").value,
      plastic_usage: document.getElementById("plastic_usage").value
    };

    const submitBtn = document.getElementById("submit-calc-btn");
    const originalBtnHTML = submitBtn.innerHTML;
    
    try {
      submitBtn.disabled = true;
      submitBtn.innerHTML = `<i data-lucide="loader-2" class="animate-spin"></i><span>Analyzing Footprint...</span>`;
      lucide.createIcons();

      // Submit calculation to backend
      const calcResponse = await fetch(`${API_BASE_URL}/calculate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData)
      });

      if (!calcResponse.ok) throw new Error("Calculation request failed.");
      const calcResult = await calcResponse.json();

      currentScore = calcResult.total_carbon;
      currentBreakdown = calcResult.breakdown;
      currentGrade = calcResult.grade;

      // Update leaderboard list items too
      document.getElementById("leaderboard-user-score").innerText = `${currentScore.toFixed(1)} kg Today`;

      // Fetch dynamic comparison
      const summaryResponse = await fetch(`${API_BASE_URL}/summary`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ total_carbon: currentScore })
      });
      
      let summaryText = "Calculation logged successfully.";
      let statusText = "Active Steward";
      if (summaryResponse.ok) {
        const summaryResult = await summaryResponse.json();
        summaryText = summaryResult.comparison_message;
        statusText = summaryResult.status;
      }

      updateDashboardUI(calcResult, summaryText, statusText);
      showToast("Calculation completed and stored in local database.");
      toggleModal(calcDrawer, false);

    } catch (error) {
      console.error(error);
      showToast("API Offline. Check that your FastAPI backend is running.", true);
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = originalBtnHTML;
      lucide.createIcons();
    }
  });

  // --- AI RECOMMENDATIONS DYNAMIC CALL ---
  const askCoachBtn = document.getElementById("ask-coach-btn");
  const coachMessageEl = document.getElementById("coach-message");
  const insightsListEl = document.getElementById("insights-list");

  askCoachBtn.addEventListener("click", async () => {
    const originalText = askCoachBtn.innerHTML;
    try {
      askCoachBtn.disabled = true;
      askCoachBtn.innerHTML = `<span>Consulting the Forest...</span>`;
      
      typewriterEffect(coachMessageEl, '"The spirit guide is seeking advice from the ancient canopy..."');

      const recsResponse = await fetch(`${API_BASE_URL}/recommendations`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          total_carbon: currentScore,
          breakdown: currentBreakdown
        })
      });

      if (!recsResponse.ok) throw new Error("Recommendations API request failed.");
      const recsResult = await recsResponse.json();

      // Clear list and inject actions
      insightsListEl.innerHTML = "";
      recsResult.actions.forEach(item => {
        const li = document.createElement("li");
        li.innerHTML = `
          <i data-lucide="sparkles" class="insight-checked"></i>
          <span><strong>[Save ${item.estimated_savings_co2} kg]</strong> ${item.action}</span>
        `;
        insightsListEl.appendChild(li);
      });
      lucide.createIcons();

      // Print motivational advice
      typewriterEffect(coachMessageEl, `"${recsResult.motivational_summary}"`);
      showToast("Spirit guide insights loaded.");

    } catch (error) {
      console.error(error);
      typewriterEffect(coachMessageEl, '"The canopy is silent. Ensure your backend and Gemini credentials are active."');
      showToast("Unable to reach the Spirit Guide.", true);
    } finally {
      askCoachBtn.disabled = false;
      askCoachBtn.innerHTML = originalText;
    }
  });

  // Load baseline startup data
  loadStartupData();
});

// --- HELPER SERVICE FUNCTIONS ---

// Fetch past logs list from SQLite database
async function fetchHistoryData() {
  const tbody = document.getElementById("history-table-body");
  tbody.innerHTML = `<tr><td colspan="7" style="text-align: center;">Querying local database...</td></tr>`;

  try {
    const res = await fetch(`${API_BASE_URL}/calculate/history?limit=15`);
    if (!res.ok) throw new Error("Could not load data.");
    const history = await res.json();
    
    tbody.innerHTML = "";
    if (history.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" style="text-align: center;">No logs found. Seed a calculation to start your history!</td></tr>`;
      return;
    }

    history.forEach(log => {
      const dateStr = new Date(log.timestamp).toLocaleDateString() + ' ' + new Date(log.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${dateStr}</td>
        <td>${log.transport_mode} (${log.distance_km} km)</td>
        <td>${log.electricity_kwh} kWh</td>
        <td>${log.diet}</td>
        <td>${log.plastic_usage}</td>
        <td style="font-weight: bold; color: var(--accent-mint);">${log.total_carbon.toFixed(1)}</td>
        <td><span class="user-badge" style="padding: 2px 8px; border-radius: 6px;">${log.grade}</span></td>
      `;
      tbody.appendChild(tr);
    });

  } catch (err) {
    console.error(err);
    tbody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--accent-gold);">Failed to query SQLite history. API offline.</td></tr>`;
  }
}

// Populate Achievements based on current Grade
function populateAchievements() {
  const container = document.getElementById("badges-container");
  container.innerHTML = "";

  const list = [
    { name: "Zero Commute Hero", desc: "Keep transport emissions at zero.", criteria: () => currentBreakdown.transport === 0 },
    { name: "Sustainable Guardian", desc: "Obtain an A+ overall footprint rating.", criteria: () => currentGrade === "A+" },
    { name: "Eco Commuter", desc: "Obtain an A footprint rating.", criteria: () => currentGrade === "A" || currentGrade === "A+" },
    { name: "Plastic Ally", desc: "Maintain a low plastic waste footprint.", criteria: () => currentBreakdown.plastic <= 1.0 },
    { name: "Plant-Based Champion", desc: "Commit to vegan/vegetarian footprint diet.", criteria: () => currentBreakdown.diet <= 2.0 }
  ];

  list.forEach(badge => {
    const active = badge.criteria();
    const borderStyle = active ? "border-color: var(--accent-mint); background: rgba(92, 219, 181, 0.08);" : "opacity: 0.5;";
    const icon = active ? "shield-check" : "lock";
    const color = active ? "var(--accent-mint)" : "var(--text-muted)";
    
    const div = document.createElement("div");
    div.className = "leaderboard-item glass-panel";
    div.style = borderStyle;
    div.innerHTML = `
      <div class="leaderboard-profile">
        <div class="rank-badge" style="background: rgba(255,255,255,0.03); color: ${color}; border: 1px solid ${color};">
          <i data-lucide="${icon}" style="width: 14px; height: 14px;"></i>
        </div>
        <div>
          <strong style="color: ${active ? 'var(--text-primary)' : 'var(--text-muted)'}">${badge.name}</strong>
          <div style="font-size: 11px; color: var(--text-muted);">${badge.desc}</div>
        </div>
      </div>
      <span style="font-size: 11px; color: ${color}; font-weight: bold;">${active ? 'UNLOCKED' : 'LOCKED'}</span>
    `;
    container.appendChild(div);
  });
  
  lucide.createIcons();
}

// Update the Main UI dynamically
function updateDashboardUI(data, summaryText, statusText) {
  document.getElementById("score-val").innerText = data.total_carbon.toFixed(1);
  document.getElementById("grade-text").innerText = `Grade: ${data.grade} = ${statusText}`;

  const transVal = data.breakdown.transport;
  const electVal = data.breakdown.electricity;
  const dietVal = data.breakdown.diet;
  const plastVal = data.breakdown.plastic;

  // Transport card
  const transStatus = transVal === 0 ? "Walk / Cycle Green" : (transVal < 3 ? "Lush Green Commute" : "High Carbon Transit");
  const transPercent = Math.min((transVal / 15) * 100, 100);
  document.getElementById("status-transport").innerText = transStatus;
  document.getElementById("bar-transport").style.width = `${Math.max(transPercent, 5)}%`;

  // Electricity card
  const electStatus = electVal < 3 ? "Solar Bloom Active" : (electVal < 8 ? "Grid Conservation" : "Power Grid Heavy");
  const electPercent = Math.min((electVal / 15) * 100, 100);
  document.getElementById("status-electricity").innerText = electStatus;
  document.getElementById("bar-electricity").style.width = `${Math.max(electPercent, 5)}%`;

  // Diet card
  const dietStatus = dietVal <= 1 ? "Vegan Canopy" : (dietVal <= 2 ? "Blooming Garden" : "Carnivore Footprint");
  const dietPercent = Math.min((dietVal / 5) * 100, 100);
  document.getElementById("status-diet").innerText = dietStatus;
  const dietBar = document.getElementById("bar-diet");
  dietBar.style.width = `${Math.max(dietPercent, 5)}%`;
  dietBar.className = dietVal > 2 ? "progress-bar bar-gold" : "progress-bar bar-green";

  // Plastic card
  const plastStatus = plastVal <= 1 ? "Zero-Waste Haven" : (plastVal <= 3 ? "Waste Recovery Area" : "Single-Use Landfill");
  const plastPercent = Math.min((plastVal / 5) * 100, 100);
  document.getElementById("status-plastic").innerText = plastStatus;
  document.getElementById("bar-plastic").style.width = `${Math.max(plastPercent, 5)}%`;

  // Growth Node timeline selector
  updateForestGrowthNode(data.grade);

  // Coach Quote
  document.getElementById("coach-message").innerText = `"${summaryText}"`;
}

// Forest Growth timeline selector
function updateForestGrowthNode(grade) {
  const nodes = {
    seedling: document.getElementById("node-seedling"),
    plant: document.getElementById("node-plant"),
    tree: document.getElementById("node-tree"),
    forest: document.getElementById("node-forest")
  };
  
  const lines = {
    line1: document.getElementById("line-1"),
    line2: document.getElementById("line-2"),
    line3: document.getElementById("line-3")
  };

  Object.values(nodes).forEach(n => n.classList.remove("active"));
  Object.values(lines).forEach(l => l.classList.remove("active"));

  if (grade === "A+") {
    nodes.forest.classList.add("active");
    nodes.tree.classList.add("active");
    nodes.plant.classList.add("active");
    nodes.seedling.classList.add("active");
    lines.line1.classList.add("active");
    lines.line2.classList.add("active");
    lines.line3.classList.add("active");
  } else if (grade === "A") {
    nodes.tree.classList.add("active");
    nodes.plant.classList.add("active");
    nodes.seedling.classList.add("active");
    lines.line1.classList.add("active");
    lines.line2.classList.add("active");
  } else if (grade === "B") {
    nodes.plant.classList.add("active");
    nodes.seedling.classList.add("active");
    lines.line1.classList.add("active");
  } else {
    nodes.seedling.classList.add("active");
  }
}

// Calculate Grade locally (used for simulations)
function calculateGrade(score) {
  if (score <= 5.0) return "A+";
  if (score <= 10.0) return "A";
  if (score <= 20.0) return "B";
  if (score <= 30.0) return "C";
  return "D";
}

// Load Startup data from database history
async function loadStartupData() {
  try {
    const historyRes = await fetch(`${API_BASE_URL}/calculate/history?limit=1`);
    if (historyRes.ok) {
      const history = await historyRes.json();
      if (history && history.length > 0) {
        const latest = history[0];
        currentScore = latest.total_carbon;
        currentBreakdown = latest.breakdown;
        currentGrade = latest.grade;
        
        // Trigger summary
        const summaryRes = await fetch(`${API_BASE_URL}/summary`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ total_carbon: currentScore })
        });
        
        let summaryText = "Your footprint is processed.";
        let statusText = "Active Steward";
        if (summaryRes.ok) {
          const summary = await summaryRes.json();
          summaryText = summary.comparison_message;
          statusText = summary.status;
        }
        
        updateDashboardUI({
          total_carbon: currentScore,
          breakdown: currentBreakdown,
          grade: currentGrade
        }, summaryText, statusText);
        return;
      }
    }
  } catch (e) {
    console.log("Database connection offline. Booting in local preview mode.");
  }
  
  // Local default fallback
  updateDashboardUI({
    total_carbon: 18.4,
    breakdown: {
      transport: 3.8,
      electricity: 6.6,
      diet: 5.0,
      plastic: 3.0
    },
    grade: "B"
  }, "Your footprint is slightly higher than the daily average. There is good room for improvement.", "High Impact");
}

// Show toast alert card
function showToast(message, isError = false) {
  const container = document.getElementById("toast-container");
  const toast = document.createElement("div");
  toast.className = "toast";
  if (isError) {
    toast.style.borderColor = "var(--accent-gold)";
    toast.innerHTML = `<i data-lucide="alert-triangle" style="color: var(--accent-gold)"></i><span>${message}</span>`;
  } else {
    toast.innerHTML = `<i data-lucide="check" style="color: var(--accent-mint)"></i><span>${message}</span>`;
  }
  container.appendChild(toast);
  lucide.createIcons();

  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(10px)";
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// Typewriter visual effect
function typewriterEffect(element, text) {
  element.innerText = "";
  let i = 0;
  function type() {
    if (i < text.length) {
      element.innerText += text.charAt(i);
      i++;
      setTimeout(type, 15);
    }
  }
  type();
}
