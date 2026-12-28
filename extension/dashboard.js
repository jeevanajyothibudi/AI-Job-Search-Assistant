chrome.runtime.onMessage.addListener((message, sender, reply) => {
  if (message === "session") reply(localStorage.getItem("access_token"));
});

document.addEventListener("click", event => {
  const link = event.target.closest?.("a[data-careerquest-apply]");
  if (!event.isTrusted || !link || event.ctrlKey || event.metaKey || event.shiftKey ||
      !/^https:\/\/(?:job-)?boards\.greenhouse\.io\/[^/]+\/jobs\/\d+/.test(link.href)) return;
  event.preventDefault();
  chrome.runtime.sendMessage({ apply: link.href }).catch(() => location.assign(link.href));
}, true);
