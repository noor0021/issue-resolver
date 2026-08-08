import { api } from "./api.js";

const el = (id) => document.getElementById(id);
let polling = null;

function pct(n) { return `${Math.round(n * 100)}%`; }

async function renderRuns() {
  const runs = await api.listRuns();
  if (!runs.length) {
    el("runs").innerHTML = `<p class="muted">No runs yet.</p>`;
    return;
  }
  el("runs").innerHTML = `
    <table>
      <thead><tr>
        <th>Run</th><th>Mode</th><th>Model</th><th>Status</th>
        <th class="num">Solved</th><th class="num">Rate</th>
      </tr></thead>
      <tbody>
        ${runs.map((r) => `
          <tr>
            <td class="mono">#${r.id}</td>
            <td>${r.mode}</td>
            <td class="mono">${r.model}</td>
            <td class="${r.status === "complete" ? "pass" : r.status === "failed" ? "fail" : ""}">${r.status}</td>
            <td class="num">${r.solved}/${r.total}</td>
            <td class="num">${pct(r.solve_rate)}</td>
          </tr>`).join("")}
      </tbody>
    </table>`;
}

async function poll() {
  const s = await api.status();
  const running = s.status === "running";

  el("start").disabled = running;
  el("progress").style.display = s.total ? "block" : "none";

  if (s.total) {
    const frac = s.completed / s.total;
    el("bar").style.width = pct(frac);
    el("progressText").textContent = running
      ? `${s.completed}/${s.total} — working on ${s.current || "…"}`
      : `${s.completed}/${s.total} — ${s.status}`;
  }

  el("log").innerHTML = s.log.map((line) => `<div>${line}</div>`).join("");
  el("log").scrollTop = el("log").scrollHeight;

  if (!running && polling) {
    clearInterval(polling);
    polling = null;
    await renderRuns();
  }
}

el("start").addEventListener("click", async () => {
  el("start").disabled = true;
  try {
    await api.startRun({ mode: "loop", max_attempts: 3, pause_s: 20 });
    if (!polling) polling = setInterval(poll, 1000);
    poll();
  } catch (e) {
    alert(e.message);
    el("start").disabled = false;
  }
});

renderRuns();
poll();
