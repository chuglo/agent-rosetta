const THEME_KEY = 'fhh_dark_mode';
const CHECKLIST_KEY = 'fhh_hygiene_v1';

// Storage throws when the browser blocks it (private windows, strict privacy settings). The site
// works without saved preferences.
export function loadPreferences() {
  try {
    const checklist = JSON.parse(localStorage.getItem(CHECKLIST_KEY));
    return { darkMode: localStorage.getItem(THEME_KEY) === 'true', hygieneChecklist: checklist ?? {} };
  } catch {
    return { darkMode: false, hygieneChecklist: {} };
  }
}

export function savePreferences({ darkMode, hygieneChecklist }) {
  try {
    localStorage.setItem(THEME_KEY, String(darkMode));
    localStorage.setItem(CHECKLIST_KEY, JSON.stringify(hygieneChecklist));
  } catch {
    // See loadPreferences.
  }
}
