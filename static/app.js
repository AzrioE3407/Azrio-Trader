(() => {
  const $ = (id) => document.getElementById(id);
  const toast = (message) => {
    const node = $("toast");
    if (!node) return;
    node.textContent = message;
    node.classList.add("show");
    window.clearTimeout(toast.timer);
    toast.timer = window.setTimeout(() => node.classList.remove("show"), 3200);
  };
  const setConnection = (online) => {
    const node = $("connection-label");
    const wrap = node && node.parentElement;
    if (node) node.textContent = online ? "Dashboard connected" : "Connection unavailable";
    if (wrap) wrap.classList.toggle("online", online);
  };
  const setEngine = (status) => {
    const running = Boolean(status && status.running);
    const node = $("engine-status");
    if (node) {
      node.classList.toggle("running", running);
      node.innerHTML = "<i></i>" + (running ? "PAPER MONITOR RUNNING" : status && status.supervising_position ? "POSITION SUPERVISION" : "MONITOR STOPPED");
    }
    const detail = $("engine-detail");
    if (detail) detail.textContent = status && status.supervising_position
      ? "New entries paused · open position remains supervised"
      : running ? "Monitor active · paper mode only" : "Monitor stopped · no new entries";
    const start = $("start-button"), stop = $("stop-button");
    if (start) start.disabled = running;
    if (stop) stop.disabled = !running && !(status && status.supervising_position);
  };
  async function refreshStatus() {
    try {
      const response = await fetch("/status", {headers: {"Accept": "application/json"}, cache: "no-store"});
      if (!response.ok) throw new Error("HTTP " + response.status);
      const status = await response.json();
      setConnection(true);
      setEngine(status);
      const paper = status.paper_trading || {};
      if (typeof paper.balance === "number" && $("paper-balance")) {
        $("paper-balance").textContent = "$ " + paper.balance.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
      }
      if (Array.isArray(paper.trades) && $("trade-count")) $("trade-count").textContent = paper.trades.length;
    } catch (error) {
      setConnection(false);
      const detail = $("engine-detail");
      if (detail) detail.textContent = "Could not retrieve monitor status";
    }
  }
  async function control(path, successMessage) {
    const start = $("start-button"), stop = $("stop-button");
    if (start) start.disabled = true;
    if (stop) stop.disabled = true;
    try {
      const response = await fetch(path, {method: "POST", headers: {"Accept": "application/json"}});
      const result = await response.json();
      if (!response.ok) throw new Error(result.message || "Request failed");
      toast(result.message || successMessage);
      await refreshStatus();
    } catch (error) {
      toast(error.message || "Could not contact the dashboard");
      await refreshStatus();
    }
  }
  $("start-button")?.addEventListener("click", () => control("/start", "Paper monitor started"));
  $("stop-button")?.addEventListener("click", () => control("/stop", "New entries stopped"));
  $("refresh-button")?.addEventListener("click", async () => {
    await refreshStatus();
    toast("Dashboard status refreshed");
  });
  refreshStatus();
  window.setInterval(refreshStatus, 10000);
})();
