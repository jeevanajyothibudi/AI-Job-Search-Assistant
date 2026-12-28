const fields = {
  "first name": "first_name", "last name": "last_name", email: "email",
  "email address": "email", phone: "phone", "phone number": "phone",
  linkedin: "linkedin", "linkedin profile": "linkedin", "linkedin profile url": "linkedin",
  "linkedin url": "linkedin", github: "github", "github url": "github",
  "github profile": "github", website: "website", portfolio: "website",
  "portfolio url": "website", school: "school", university: "school",
  degree: "degree", discipline: "discipline", "field of study": "discipline", skills: "skills",
};

function notice(text) {
  let banner = document.getElementById("careerquest-notice");
  if (!banner) {
    banner = document.createElement("button");
    banner.id = "careerquest-notice";
    banner.type = "button";
    banner.style.cssText = "position:fixed;bottom:16px;right:16px;z-index:2147483647;padding:15px;background:#162745;color:white;border-radius:12px;max-width:360px;cursor:pointer";
    banner.onclick = () => banner.remove();
    document.body.append(banner);
  }
  banner.textContent = text + "  ×";
}

function populate(form, details, pdf) {
  let count = 0;
  for (const input of form.querySelectorAll("input,textarea")) {
    if (!["text", "email", "tel", "url", "textarea"].includes(input.type) ||
        input.value || input.disabled || input.readOnly || !input.getClientRects().length ||
        input.closest('[hidden],[aria-hidden="true"],[role="combobox"]') ||
        getComputedStyle(input).visibility !== "visible") continue;
    const label = input.getAttribute("aria-label") || input.labels?.[0]?.textContent || input.id;
    const key = fields[label.replace(/_/g, " ").replace(/\*/g, "").trim().toLowerCase()];
    if (!key || typeof details[key] !== "string" || !details[key]) continue;
    const prototype = input instanceof HTMLInputElement ? HTMLInputElement.prototype : HTMLTextAreaElement.prototype;
    Object.getOwnPropertyDescriptor(prototype, "value").set.call(input, details[key]);
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
    count++;
  }

  const resume = form.querySelector('input[type="file"]#resume');
  if (pdf && resume && !resume.files.length && !resume.disabled) {
    const bytes = Uint8Array.from(atob(pdf), char => char.charCodeAt(0));
    const transfer = new DataTransfer();
    transfer.items.add(new File([bytes], "resume.pdf", { type: "application/pdf" }));
    resume.files = transfer.files;
    resume.dispatchEvent(new Event("change", { bubbles: true }));
  }
  notice("CareerQuest filled " + count + " fields. Check your PDF and remaining questions, then submit yourself.");
}

chrome.runtime.onMessage.addListener(async ({ path, details, pdf, error }) => {
  if (error) return notice(error);
  for (let attempt = 0; attempt < 40; attempt++) {
    if (location.pathname.replace(/\/$/, "") !== "/" + path) return;
    const form = document.querySelector("form#application-form");
    if (form?.querySelector("#first_name")) return populate(form, details, pdf);
    await new Promise(resolve => setTimeout(resolve, 250));
  }
  notice("Open the application form and click the CareerQuest extension again.");
});
chrome.runtime.sendMessage("ready");
