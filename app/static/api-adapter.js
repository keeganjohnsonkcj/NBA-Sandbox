/* Local-app data source: talks to the Python server on 127.0.0.1.

   This is the only file in the UI that performs a network call, and it is loaded
   only by index.html. The offline export loads demo-engine.js instead, so the
   exported single file contains no fetch path at all. */

window.REDRAFT_ADAPTER = {
  async loadBootstrap() {
    const res = await fetch("/api/bootstrap");
    const body = await res.json();
    if (!res.ok) throw new Error((body.errors || ["Bootstrap failed"]).join("; "));
    return body;
  },

  async requestReport(selections) {
    const res = await fetch("/api/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scenario_id: "ui-top3", selections }),
    });
    return res.json();
  },
};
