/**
 * PFMS Frontend Configuration
 */
const PFMS_CONFIG = {
  // Change this if your backend runs on a different URL
  API_BASE: localStorage.getItem("pfms_api_base") || "http://127.0.0.1:8000/api/v1",

  // true = use real backend, false = localStorage demo mode
  USE_BACKEND: localStorage.getItem("pfms_use_backend") === "true",

  setUseBackend(value) {
    this.USE_BACKEND = !!value;
    localStorage.setItem("pfms_use_backend", this.USE_BACKEND ? "true" : "false");
  },

  setApiBase(url) {
    this.API_BASE = url;
    localStorage.setItem("pfms_api_base", url);
  }
};

window.PFMS_CONFIG = PFMS_CONFIG;
