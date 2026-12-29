const fields = {
  city: "city", "location (city)": "city", "current city": "city",
  "years of experience": "experience_years", "total years of experience": "experience_years",
  "notice period in days": "notice_days", "notice period (days)": "notice_days",
  "expected salary": "expected_salary", "salary expectations": "expected_salary",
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

const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
const clean = value => (value || "").toLowerCase().replace(/[?*]/g, "").replace(/\s+/g, " ").trim();
const india = value => /^(india\s*)?\+91$/.test(clean(value).replace(/[()]/g, ""));

function preference(label) {
  const question = clean(label);
  if (/^are you (willing|open) to relocate$/.test(question)) return "relocate";
  const country = "(?:the )?(united states(?: of america)?|usa|us|india)";
  const authorized = question.match(new RegExp("^are you (?:legally )?authorized to work in " + country + "$"));
  const visa = question.match(new RegExp("^will you (?:now or in the future )?require (?:visa )?sponsorship (?:to work )?in " + country + "$"));
  // Never infer eligibility from phone, city or an adjacent question.
  if (!authorized && !visa) return null;
  const region = (authorized || visa)[1] === "india" ? "india" : "us";
  return region + (authorized ? "_authorized" : "_sponsorship");
}

function write(input, value) {
  const prototype = input instanceof HTMLInputElement ? HTMLInputElement.prototype : HTMLTextAreaElement.prototype;
  Object.getOwnPropertyDescriptor(prototype, "value").set.call(input, value);
  input.dispatchEvent(new Event("input", { bubbles: true }));
  input.dispatchEvent(new Event("change", { bubbles: true }));
}

function selected(input) {
  return input.closest(".select__control")?.querySelector(".select__single-value")?.textContent || "";
}

async function choose(input, matches, query = "") {
  if (!input || input.closest('.select__control')?.querySelector('.select__multi-value') || input.value || selected(input) || input.disabled || input.readOnly ||
      !input.getClientRects().length || input.closest('[hidden],[aria-hidden="true"]')) return false;
  input.focus({ preventScroll: true });
  await pause(100);
  if (document.activeElement !== input || input.value || selected(input)) return false;
  if (input.getAttribute("aria-expanded") !== "true") {
    for (const type of ["mousedown", "mouseup", "click"]) {
      input.dispatchEvent(new MouseEvent(type, { bubbles: true, cancelable: true, button: 0, view: window }));
    }
  }
  if (query) write(input, query);
  for (let n = 0; n < (query ? 120 : 12); n++) {
    await pause(100);
    if (!input.isConnected || document.activeElement !== input || input.value !== query) return false;
    const list = document.getElementById(input.getAttribute("aria-controls") || "react-select-" + input.id + "-listbox");
    if (!list) continue;
    const options = [...list.querySelectorAll('[role="option"]:not([aria-disabled="true"])')];
    const found = options.filter(option => matches(option.textContent));
    if (found.length === 1) {
      found[0].click();
      await pause(160);
      return matches(selected(input));
    }
  }
  if (document.activeElement === input) {
    if (query && input.value === query) write(input, "");
    input.blur();
  }
  return false;
}

async function phoneNumber(form, details) {
  const value = details.phone?.trim();
  const country = form.querySelector(".phone-input__country #country");
  if (!value || !country) return value;
  const digits = value.replace(/[\s().-]/g, "");
  const national = digits.replace(/^\+91/, "").replace(/^0(?=\d{10}$)/, "");
  if (!/^\d{10}$/.test(national) || !(digits.startsWith("+91") || details.phone_country === "India")) {
    return selected(country) && !digits.startsWith("+") ? value : "";
  }
  if (!selected(country)) await choose(country, india);
  return india(selected(country)) ? national : "";
}

async function fillMenus(form, details) {
  let count = 0;
  const city = details.city?.trim();
  if (city) {
    const parts = city.split(",").map(clean).filter(Boolean);
    const sameCity = text => {
      const result = text.split(",").map(clean);
      return parts.length > 0 && result[0] === parts[0] && parts.every(part => result.includes(part));
    };
    if (parts.length && await choose(form.querySelector("#candidate-location"), sameCity, city.split(",")[0].trim())) count++;
  }
  for (const input of form.querySelectorAll('input[role="combobox"][id^="question_"],select')) {
    const key = preference(input.labels?.[0]?.textContent || input.getAttribute("aria-label"));
    if (!key || !["Yes", "No"].includes(details[key])) continue;
    const matches = text => clean(text) === clean(details[key]);
    if (input.tagName === "SELECT") {
      if (input.value || input.multiple || input.disabled || !input.getClientRects().length) continue;
      const option = [...input.options].find(item => !item.disabled && matches(item.textContent));
      if (!option) continue;
      input.value = option.value;
      input.dispatchEvent(new Event("change", { bubbles: true }));
      count++;
    } else if (await choose(input, matches)) count++;
  }
  return count;
}

async function populate(form, details, pdf) {
  const phone = form.querySelector("#phone");
  if (phone && !phone.value && !phone.disabled && !phone.readOnly) details = { ...details, phone: await phoneNumber(form, details) };
  let count = 0;
  for (const input of form.querySelectorAll("input,textarea")) {
    if (!["text", "email", "tel", "url", "textarea", "number"].includes(input.type) ||
        input.value || input.disabled || input.readOnly || !input.getClientRects().length ||
        input.closest('[hidden],[aria-hidden="true"],[role="combobox"]') ||
        getComputedStyle(input).visibility !== "visible") continue;
    const label = input.getAttribute("aria-label") || input.labels?.[0]?.textContent || input.id;
    const key = fields[label.replace(/_/g, " ").replace(/\*/g, "").trim().toLowerCase()];
    if (!key || typeof details[key] !== "string" || !details[key]) continue;
    if (input.type === "number" && !["notice_days", "experience_years"].includes(key)) continue;
    write(input, details[key]);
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
  count += await fillMenus(form, details);
  const locationField = form.querySelector("#candidate-location");
  const cityHint = details.city && locationField && !selected(locationField) ? "Select your city manually. " : "";
  notice("CareerQuest filled " + count + " fields. " + cityHint + "Check your PDF and remaining questions, then submit yourself.");
}

chrome.runtime.onMessage.addListener(async ({ path, details, pdf, error }) => {
  if (error) return notice(error);
  for (let attempt = 0; attempt < 40; attempt++) {
    if (location.pathname.replace(/\/$/, "") !== "/" + path) return;
    const form = document.querySelector("form#application-form");
    if (form?.querySelector("#first_name")) {
      // The server renders the form before the interactive dropdowns are ready.
      if (form.querySelector(".phone-input__country") && !form.querySelector(".iti") && attempt < 8) {
        await pause(250);
        continue;
      }
      return populate(form, details, pdf);
    }
    await new Promise(resolve => setTimeout(resolve, 250));
  }
  notice("Open the application form and click the CareerQuest extension again.");
});
chrome.runtime.sendMessage("ready");
