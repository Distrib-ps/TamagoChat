// Prévenir quand un chat répond : nombre de messages et pastille dans l'onglet du navigateur,
// petit son (synthétisé, aucun fichier) et notification du système quand l'onglet est caché.
import { readLocal, saveLocal } from "./hooks.js";

const BASE_TITLE = "TamagoChat";
const KEY = "tamagochat_notify";
let unseen = 0;
let iconLink = null;
let iconHref = null;
let badgeHref = null;
let audio = null;

export const notifyOn = () => readLocal(KEY, "on") === "on";

export function setNotifyOn(on) {
  saveLocal(KEY, on ? "on" : "off");
  if (on) {
    unlockAudio();
    chime();
    askPermission();
  }
}

// Les navigateurs n'autorisent le son qu'après un premier clic dans la page.
export function unlockAudio() {
  try {
    audio ||= new (window.AudioContext || window.webkitAudioContext)();
    if (audio.state === "suspended") audio.resume();
  } catch { /* pas de son possible */ }
}

// Un petit « mi-aou » : une note qui monte puis redescend.
export function chime() {
  if (!audio || audio.state !== "running") return;
  const t = audio.currentTime;
  const osc = audio.createOscillator();
  const gain = audio.createGain();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(620, t);
  osc.frequency.exponentialRampToValueAtTime(980, t + 0.12);
  osc.frequency.exponentialRampToValueAtTime(700, t + 0.38);
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(0.25, t + 0.03);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.42);
  osc.connect(gain).connect(audio.destination);
  osc.start(t);
  osc.stop(t + 0.45);
}

export function askPermission() {
  if ("Notification" in window && Notification.permission === "default") {
    Notification.requestPermission().catch(() => {});
  }
}

// Titre « (2) TamagoChat » et pastille rouge sur l'icône de l'onglet.
function setBadge(n) {
  document.title = n ? `(${n}) ${BASE_TITLE}` : BASE_TITLE;
  iconLink ||= document.querySelector("link[rel~='icon']");
  if (!iconLink) return;
  iconHref ||= iconLink.href;
  if (!n) {
    iconLink.href = iconHref;
    return;
  }
  if (badgeHref) {
    iconLink.href = badgeHref;
    return;
  }
  const img = new Image();
  img.onload = () => {
    const c = document.createElement("canvas");
    c.width = c.height = 32;
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0, 32, 32);
    g.fillStyle = "#e8455a";
    g.strokeStyle = "#3b2a22";
    g.lineWidth = 3;
    g.beginPath();
    g.arc(23, 9, 8, 0, 2 * Math.PI);
    g.fill();
    g.stroke();
    try { badgeHref = c.toDataURL("image/png"); } catch { return; }
    if (unseen) iconLink.href = badgeHref;
  };
  img.src = iconHref;
}

export function markUnseen() {
  unseen += 1;
  setBadge(unseen);
}

export function markSeen() {
  unseen = 0;
  setBadge(0);
}

export function systemNotify(title, body, tag, onClick) {
  if (!("Notification" in window) || Notification.permission !== "granted") return;
  try {
    const n = new Notification(title, { body, tag, icon: iconHref || undefined });
    n.onclick = () => {
      window.focus();
      onClick();
      n.close();
    };
  } catch { /* notifications indisponibles */ }
}
