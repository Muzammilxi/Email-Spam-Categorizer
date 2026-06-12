let latestPredictionId = null;

const categoryEmojiMap = {
    Spam: "🚨",
    Ham: "✅",
    Marketing: "📢",
    Sports: "⚽",
    Finance: "💰",
    Invitation: "🎉",
    Love: "❤️",
    General: "📋",
    Phishing: "🎣",
    Lottery: "🎰",
    Scam: "⚠️",
    Malware: "🦠",
    "Fake Job": "💼",
    "Crypto Scam": "₿",
    Adult: "🔞"
};

function initStarfield() {
    const canvas = document.getElementById("starfield");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const stars = [];
    const count = 130;
    let shapeMode = "flow";
    let morphUntil = 0;

    function resize() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }

    function makeStar() {
        return {
            x: Math.random() * canvas.width,
            y: Math.random() * canvas.height,
            r: Math.random() * 1.7 + 0.3,
            vx: (Math.random() - 0.5) * 0.3,
            vy: (Math.random() - 0.5) * 0.3,
            phase: Math.random() * Math.PI * 2
        };
    }

    function init() {
        resize();
        stars.length = 0;
        for (let i = 0; i < count; i += 1) stars.push(makeStar());
    }

    function setShapeTargets(nowMs) {
        const now = nowMs || performance.now();
        if (now < morphUntil) return;
        const modes = ["flow", "clusters", "swarm", "ribbons", "burst"];
        shapeMode = modes[Math.floor(Math.random() * modes.length)];
        morphUntil = now + 7000 + Math.random() * 7000;
    }

    function wrapStar(star) {
        if (star.x < -20) star.x = canvas.width + 20;
        if (star.x > canvas.width + 20) star.x = -20;
        if (star.y < -20) star.y = canvas.height + 20;
        if (star.y > canvas.height + 20) star.y = -20;
    }

    function moveStarByShape(star, index, t) {
        const cx = canvas.width / 2;
        // Keep motion focal point higher so formations stay visible above the main card.
        const cy = canvas.height * 0.28;
        const n = count;
        const angle = (index / n) * Math.PI * 2 + t * 0.00045 + star.phase;

        if (shapeMode === "flow") {
            const fx = Math.sin((star.y + t * 0.03) * 0.009) * 0.45;
            const fy = Math.cos((star.x - t * 0.025) * 0.009) * 0.45;
            star.vx = star.vx * 0.94 + fx * 0.06;
            star.vy = star.vy * 0.94 + fy * 0.06;
            star.x += star.vx;
            star.y += star.vy;
        } else if (shapeMode === "clusters") {
            const centers = [
                { x: canvas.width * 0.22, y: canvas.height * 0.28 },
                { x: canvas.width * 0.72, y: canvas.height * 0.34 },
                { x: canvas.width * 0.52, y: canvas.height * 0.72 }
            ];
            const c = centers[index % centers.length];
            const radius = 60 + (index % 18) * 3;
            const tx = c.x + Math.cos(angle * 1.25) * radius;
            const ty = c.y + Math.sin(angle * 1.25) * radius;
            star.x += (tx - star.x) * 0.028;
            star.y += (ty - star.y) * 0.028;
        } else if (shapeMode === "swarm") {
            const tx = cx + Math.cos(angle * 1.9) * (canvas.width * 0.36) * Math.sin(t * 0.0004 + index * 0.07);
            const ty = cy + Math.sin(angle * 1.7) * (canvas.height * 0.32) * Math.cos(t * 0.00035 + index * 0.04);
            star.x += (tx - star.x) * 0.02;
            star.y += (ty - star.y) * 0.02;
        } else if (shapeMode === "ribbons") {
            const tx = (index / n) * canvas.width;
            const ty = cy + Math.sin((index * 0.22) + t * 0.0024) * (canvas.height * 0.12);
            star.x += (tx - star.x) * 0.03;
            star.y += (ty - star.y) * 0.03;
        } else {
            // "burst": explosion then re-gather
            const burstRadius = (Math.sin(t * 0.0012) * 0.5 + 0.5) * Math.min(canvas.width, canvas.height) * 0.3;
            const tx = cx + Math.cos(angle * 1.15) * burstRadius;
            const ty = cy + Math.sin(angle * 1.15) * burstRadius;
            star.x += (tx - star.x) * 0.022;
            star.y += (ty - star.y) * 0.022;
        }

        wrapStar(star);
    }

    function draw(t = 0) {
        setShapeTargets(t);
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        const starColor = document.body.classList.contains("theme-light")
            ? "rgba(15,23,42,0.35)"
            : "rgba(255,255,255,0.75)";
        const lineColor = document.body.classList.contains("theme-light")
            ? "rgba(15,23,42,0.14)"
            : "rgba(120,160,255,0.18)";

        stars.forEach((star, i) => {
            moveStarByShape(star, i, t);
            ctx.beginPath();
            ctx.fillStyle = starColor;
            ctx.arc(star.x, star.y, star.r, 0, Math.PI * 2);
            ctx.fill();
        });

        for (let i = 0; i < stars.length; i += 1) {
            for (let j = i + 1; j < stars.length; j += 1) {
                const dx = stars[i].x - stars[j].x;
                const dy = stars[i].y - stars[j].y;
                const d = Math.sqrt(dx * dx + dy * dy);
                if (d < 105) {
                    ctx.beginPath();
                    ctx.strokeStyle = lineColor;
                    ctx.globalAlpha = (1 - d / 105) * 0.65;
                    ctx.lineWidth = 1;
                    ctx.moveTo(stars[i].x, stars[i].y);
                    ctx.lineTo(stars[j].x, stars[j].y);
                    ctx.stroke();
                    ctx.globalAlpha = 1;
                }
            }
        }
        requestAnimationFrame(draw);
    }

    window.addEventListener("resize", init);
    init();
    draw();
}

function applyTheme(mode) {
    const isLight = mode === "light";
    document.body.classList.toggle("theme-light", isLight);
    const toggle = document.getElementById("themeToggle");
    if (toggle) {
        const icon = toggle.querySelector(".theme-icon");
        const label = toggle.querySelector(".theme-label");
        icon.textContent = isLight ? "☀️" : "🌙";
        label.textContent = isLight ? "Light" : "Dark";
    }
}

function initThemeToggle() {
    const toggle = document.getElementById("themeToggle");
    const stored = localStorage.getItem("ui-theme");
    const preferredLight = window.matchMedia("(prefers-color-scheme: light)").matches;
    const initial = stored || (preferredLight ? "light" : "dark");
    applyTheme(initial);
    if (!toggle) return;
    toggle.addEventListener("click", () => {
        const next = document.body.classList.contains("theme-light") ? "dark" : "light";
        localStorage.setItem("ui-theme", next);
        applyTheme(next);
    });
}

function setupNavbarScroll() {
    const navbar = document.querySelector(".navbar");
    if (!navbar) return;
    window.addEventListener("scroll", () => {
        navbar.classList.toggle("scrolled", window.scrollY > 10);
    });
}

function animateRing(circleEl, percent) {
    if (!circleEl) return;
    const radius = circleEl.r.baseVal.value;
    const circumference = 2 * Math.PI * radius;
    circleEl.style.strokeDasharray = `${circumference}`;
    const clamped = Math.max(0, Math.min(100, percent));
    const offset = circumference - (clamped / 100) * circumference;
    requestAnimationFrame(() => {
        circleEl.style.strokeDashoffset = `${offset}`;
    });
}

function setButtonLoading(isLoading) {
    const loading = document.getElementById("loading");
    const analyzeBtn = document.getElementById("analyzeBtn");
    const btnSpinner = document.getElementById("btnSpinner");
    const btnText = document.getElementById("analyzeBtnText");
    if (!loading || !analyzeBtn || !btnSpinner || !btnText) return;
    loading.classList.toggle("hidden", !isLoading);
    btnSpinner.classList.toggle("hidden", !isLoading);
    analyzeBtn.disabled = isLoading;
    btnText.textContent = isLoading ? "Analyzing..." : "Analyze Email";
}

async function submitFeedback(payload) {
    const feedbackMessage = document.getElementById("feedbackMessage");
    if (!latestPredictionId || !feedbackMessage) return;
    try {
        const response = await fetch("/feedback", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: latestPredictionId, ...payload })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Feedback failed");
        feedbackMessage.textContent = "Feedback submitted. Thank you!";
    } catch (err) {
        feedbackMessage.textContent = err.message;
    }
}

async function analyzeEmail() {
    const emailText = document.getElementById("emailText");
    const resultCard = document.getElementById("resultCard");
    const resultBadge = document.getElementById("resultBadge");
    const categoryChip = document.getElementById("categoryChip");
    const confidenceText = document.getElementById("confidenceText");
    const confidenceBar = document.getElementById("confidenceBar");
    const ringLabel = document.getElementById("ringLabel");
    const confidenceRingBar = document.getElementById("confidenceRingBar");
    const detailClassification = document.getElementById("detailClassification");
    const detailCategory = document.getElementById("detailCategory");
    const detailRisk = document.getElementById("detailRisk");
    const feedbackMessage = document.getElementById("feedbackMessage");

    if (!emailText || !resultCard) return;
    const text = emailText.value.trim();
    if (feedbackMessage) feedbackMessage.textContent = "";
    if (!text) {
        alert("Please paste email text first.");
        return;
    }

    setButtonLoading(true);
    resultCard.classList.add("hidden");
    resultCard.classList.remove("reveal");

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Prediction failed");

        latestPredictionId = data.id;
        const isSpam = data.spam_ham === "Spam";
        const subtype = data.subcategory || data.category || "General";
        const confidence = Math.max(0, Math.min(100, Number(data.confidence) || 0));
        const subtypeEmoji = categoryEmojiMap[subtype] || "🔖";

        resultBadge.textContent = isSpam ? "🚨 SPAM" : "✅ HAM";
        resultBadge.className = `badge ${isSpam ? "spam-badge" : "ham-badge"}`;
        categoryChip.textContent = `${subtypeEmoji} ${subtype}`;
        categoryChip.className = `chip ${isSpam ? "chip-spam" : "chip-ham"}`;
        confidenceText.textContent = `${confidence.toFixed(2)}%`;
        confidenceBar.style.width = `${confidence}%`;
        confidenceBar.style.background = isSpam
            ? "linear-gradient(90deg, #ff3366, #ff6b8a)"
            : "linear-gradient(90deg, #00ff88, #4affab)";
        ringLabel.textContent = `${Math.round(confidence)}%`;
        confidenceRingBar.style.stroke = isSpam ? "#ff3366" : "#00ff88";
        animateRing(confidenceRingBar, confidence);

        detailClassification.textContent = data.spam_ham;
        detailCategory.textContent = subtype;
        detailRisk.textContent = isSpam ? "High" : "Low";
        detailRisk.style.color = isSpam ? "#ff87a7" : "#7dffbf";

        resultCard.classList.remove("hidden");
        resultCard.classList.remove("spam-theme", "ham-theme");
        resultCard.classList.add(isSpam ? "spam-theme" : "ham-theme");
        requestAnimationFrame(() => resultCard.classList.add("reveal"));
    } catch (err) {
        alert(err.message);
    } finally {
        setButtonLoading(false);
    }
}

function initDashboard() {
    const analyzeBtn = document.getElementById("analyzeBtn");
    const feedbackYes = document.getElementById("feedbackYes");
    const feedbackNo = document.getElementById("feedbackNo");
    const feedbackWrongToggle = document.getElementById("feedbackWrongToggle");
    const feedbackPanel = document.getElementById("feedbackPanel");
    const correctLabel = document.getElementById("correctLabel");
    const correctCategory = document.getElementById("correctCategory");
    const emailText = document.getElementById("emailText");
    const charCount = document.getElementById("charCount");

    if (!analyzeBtn) return;

    analyzeBtn.addEventListener("click", analyzeEmail);
    feedbackYes.addEventListener("click", () => submitFeedback({}));
    feedbackWrongToggle.addEventListener("click", () => feedbackPanel.classList.toggle("hidden"));
    feedbackNo.addEventListener("click", () => {
        submitFeedback({
            correct_label: correctLabel.value,
            correct_category: correctCategory.value
        });
    });
    emailText.addEventListener("input", () => {
        charCount.textContent = `${emailText.value.length}`;
    });
}

function initHistory() {
    const search = document.getElementById("historySearch");
    const filterBtns = document.querySelectorAll(".pill-btn");
    const items = Array.from(document.querySelectorAll(".history-item"));
    const clearHistoryBtn = document.getElementById("clearHistoryBtn");
    const historyList = document.getElementById("historyList");
    if (!search || !items.length) {
        if (clearHistoryBtn) {
            clearHistoryBtn.addEventListener("click", async () => {
                const ok = window.confirm("Delete all history records?");
                if (!ok) return;
                const response = await fetch("/history/clear", { method: "POST" });
                if (response.ok) window.location.reload();
            });
        }
        return;
    }

    let activeFilter = "all";
    const applyFilters = () => {
        const query = search.value.trim().toLowerCase();
        items.forEach((item) => {
            const label = item.dataset.label || "";
            const hay = item.dataset.search || "";
            const matchesLabel = activeFilter === "all" ? true : label === activeFilter;
            const matchesQuery = !query || hay.includes(query);
            item.classList.toggle("hidden", !(matchesLabel && matchesQuery));
        });
    };

    search.addEventListener("input", applyFilters);
    filterBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
            filterBtns.forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            activeFilter = btn.dataset.filter || "all";
            applyFilters();
        });
    });

    if (clearHistoryBtn) {
        clearHistoryBtn.addEventListener("click", async () => {
            const ok = window.confirm("Delete all history records?");
            if (!ok) return;
            clearHistoryBtn.disabled = true;
            clearHistoryBtn.textContent = "Deleting...";
            try {
                const response = await fetch("/history/clear", { method: "POST" });
                if (!response.ok) throw new Error("Failed to clear history");
                if (historyList) {
                    historyList.innerHTML = `
                        <div class="glass-card empty-state">
                            <h3>🌌 No history yet</h3>
                            <p>History cleared. Run a new analysis to repopulate this view.</p>
                        </div>
                    `;
                }
            } catch (err) {
                alert(err.message || "Unable to clear history.");
            } finally {
                clearHistoryBtn.disabled = false;
                clearHistoryBtn.textContent = "Delete History";
            }
        });
    }
}

function animateCount(el, target) {
    const duration = 900;
    const start = performance.now();
    const tick = (now) => {
        const progress = Math.min(1, (now - start) / duration);
        el.textContent = Math.floor(progress * target).toLocaleString();
        if (progress < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
}

function buildStatsCharts(stats) {
    const donutEl = document.getElementById("categoryDonutChart");
    const ratioEl = document.getElementById("spamHamChart");
    const legendEl = document.getElementById("chartLegend");
    if (!donutEl || !ratioEl || typeof Chart === "undefined") return;

    const labels = Object.keys(stats.category_breakdown || {});
    const values = Object.values(stats.category_breakdown || {});
    const palette = [
        "#00d4ff", "#7c3aed", "#00ff88", "#ff3366", "#f59e0b", "#22d3ee", "#a78bfa",
        "#34d399", "#fb7185", "#38bdf8", "#f472b6", "#e879f9", "#86efac"
    ];

    new Chart(donutEl, {
        type: "doughnut",
        data: {
            labels,
            datasets: [{ data: values, backgroundColor: labels.map((_, i) => palette[i % palette.length]), borderWidth: 0 }]
        },
        options: {
            animation: { duration: 1200 },
            plugins: { legend: { display: false } }
        }
    });

    if (legendEl) {
        legendEl.innerHTML = labels
            .map((label, idx) => `<span><i class="legend-dot" style="background:${palette[idx % palette.length]}"></i>${label}: ${values[idx]}</span>`)
            .join("");
    }

    new Chart(ratioEl, {
        type: "bar",
        data: {
            labels: ["Ham", "Spam"],
            datasets: [{
                data: [stats.ham_count || 0, stats.spam_count || 0],
                backgroundColor: ["rgba(0, 212, 255, 0.9)", "rgba(255, 51, 102, 0.9)"],
                borderRadius: 10
            }]
        },
        options: {
            animation: { duration: 1300 },
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: "#94a3b8" }, grid: { display: false } },
                y: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.06)" }, beginAtZero: true }
            }
        }
    });
}

async function initStats() {
    const root = document.getElementById("statsRoot");
    const lastUpdated = document.getElementById("lastUpdated");
    if (!root) return;
    lastUpdated.textContent = new Date().toLocaleString();

    document.querySelectorAll(".count-up").forEach((el) => {
        animateCount(el, Number(el.dataset.target || 0));
    });

    const ringNodes = document.querySelectorAll(".mini-ring");
    ringNodes.forEach((node) => {
        const value = Number(node.dataset.value || 0);
        const ring = node.querySelector(".mini-progress");
        const label = node.querySelector(".mini-label");
        animateRing(ring, value);
        label.textContent = `${Math.max(0, value).toFixed(1)}%`;
    });

    try {
        const response = await fetch("/api/stats");
        const stats = await response.json();
        buildStatsCharts(stats);
    } catch (err) {
        // no-op to avoid breaking UI if chart data load fails
    }
}

document.addEventListener("DOMContentLoaded", () => {
    initThemeToggle();
    initStarfield();
    setupNavbarScroll();

    const page = document.body.dataset.page;
    if (page === "dashboard") initDashboard();
    if (page === "history") initHistory();
    if (page === "stats") initStats();
});
