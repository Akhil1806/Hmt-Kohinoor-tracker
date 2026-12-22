export default {
  async scheduled(controller, env, ctx) {
    const url = "https://api.github.com/repos/Akhil1806/Hmt-Kohinoor-tracker/actions/workflows/stock-monitor.yml/dispatches";
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Accept": "application/vnd.github+json",
        "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "hmt-kohinoor-cloudflare-scheduler"
      },
      body: JSON.stringify({ ref: "main" })
    });
    if (!response.ok) {
      const details = await response.text();
      throw new Error(`GitHub workflow dispatch failed: ${response.status} ${details}`);
    }
    console.log(`Triggered HMT stock monitor at ${new Date().toISOString()}`);
  }
};
