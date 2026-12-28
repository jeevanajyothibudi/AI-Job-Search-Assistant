const dashboard = "https://ai-job-search-assistant-topaz.vercel.app";
const api = "https://ai-job-assistant-backend-9opp.onrender.com/profile";
const hosted = /^https:\/\/(?:job-)?boards\.greenhouse\.io\/([\w-]+\/jobs\/\d+)\/?(?:[?#].*)?$/;

async function fill(tab, sourceId) {
  const path = hosted.exec(tab.url)?.[1];
  if (!path) return;
  const show = message => chrome.tabs.sendMessage(tab.id, { path, ...message });
  try {
    const token = await chrome.tabs.sendMessage(sourceId, "session");
    if (!token) throw Error();
    const options = { headers: { Authorization: "Bearer " + token }, cache: "no-store", redirect: "error" };
    const response = await fetch(api, options);
    if (!response.ok) throw Error();
    const profile = await response.json();
    if (!profile.saved) return show({ error: "Save your CareerQuest profile first." });
    let pdf;
    if (profile.has_pdf) {
      const file = await fetch(api + "/resume", options);
      if (file.ok) {
        const bytes = new Uint8Array(await file.arrayBuffer());
        let data = "";
        for (let i = 0; i < bytes.length; i += 16384) {
          data += String.fromCharCode(...bytes.subarray(i, i + 16384));
        }
        pdf = btoa(data);
      }
    }
    await show({ details: profile.details, pdf });
  } catch {
    await show({ error: "Open CareerQuest, sign in, then click the extension again." }).catch(() => {});
  }
}

// Bind each Apply click to one tab and one job. No credentials or profiles in storage.
chrome.runtime.onMessage.addListener((message, sender) => {
  const tab = sender.tab;
  if (!tab || sender.frameId !== 0) return;
  const path = hosted.exec(message.apply)?.[1];
  if (sender.origin === dashboard && path) {
    chrome.tabs.create({ url: "about:blank" }).then(async target => {
      await chrome.storage.session.set({
        [target.id]: { path, source: tab.id, expires: Date.now() + 120000 }
      });
      await chrome.tabs.update(target.id, { url: message.apply });
    });
  } else if (message === "ready" && hosted.test(sender.url)) {
    chrome.storage.session.get(String(tab.id)).then(async entries => {
      const pending = entries[tab.id];
      if (!pending) return;
      await chrome.storage.session.remove(String(tab.id));
      if (pending.path === hosted.exec(sender.url)[1] && pending.expires > Date.now()) {
        await fill(tab, pending.source);
      }
    });
  }
});
chrome.tabs.onRemoved.addListener(id => chrome.storage.session.remove(String(id)));
chrome.action.onClicked.addListener(async tab => {
  const [source] = await chrome.tabs.query({ url: dashboard + "/*" });
  await fill(tab, source?.id);
});
