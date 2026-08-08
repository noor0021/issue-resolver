const BASE = "/api";

async function req(path, options = {}) {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`${res.status}: ${body}`);
  }
  return res.json();
}

export const api = {
  listRuns: () => req("/runs"),
  getRun: (id) => req(`/runs/${id}`),
  getAttempts: (runId, problemId) => req(`/runs/${runId}/problems/${problemId}`),
  status: () => req("/runs/status"),
  startRun: (body) =>
    req("/runs", { method: "POST", body: JSON.stringify(body) }),
};
