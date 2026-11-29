// Post-process for the CycloDrone-M2 summary deck, run by build_deck.js after pptxgenjs writes the file.
// - applyThemeColors writes the deck's colour scheme into the theme parts (pptxgenjs cannot; without it the titles,
//   which use the theme's dk1, would be black on the dark background).
// - dedupeMedia keeps one copy of each identical media file (pptxgenjs stores an image once per use).
// Uses the JSZip that pptxgenjs installs; no other dependency.
"use strict";
const fs = require("fs");
const crypto = require("crypto");
const JSZip = require("jszip");

const COLOUR_KEYS = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];

const escapeXml = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const escapeRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

async function openZip(file) {
  return JSZip.loadAsync(fs.readFileSync(file));
}

async function saveZip(zip, file) {
  const buf = await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE", compressionOptions: { level: 6 } });
  fs.writeFileSync(file, buf);
}

// theme: { name, colors: { dk1, lt1, dk2, lt2, accent1..accent6, hlink, folHlink } }, colours as 6 hex digits
async function applyThemeColors(pptxPath, theme) {
  const zip = await openZip(pptxPath);
  const parts = Object.keys(zip.files).filter((n) => /^ppt\/theme\/theme\d+\.xml$/.test(n));
  if (!parts.length) throw new Error(`${pptxPath}: no ppt/theme/theme*.xml`);
  for (const part of parts) {
    const xml = await zip.file(part).async("string");
    const found = xml.match(/<a:clrScheme\b[^>]*>[\s\S]*?<\/a:clrScheme>/);
    if (!found) throw new Error(`${part}: no a:clrScheme`);
    let scheme = found[0].replace(/^<a:clrScheme\b[^>]*>/, () => `<a:clrScheme name="${escapeXml(theme.name)}">`);
    for (const key of COLOUR_KEYS) {
      const hex = String(theme.colors[key] || "").replace(/^#/, "").toUpperCase();
      if (!/^[0-9A-F]{6}$/.test(hex)) throw new Error(`theme colour ${key} is "${theme.colors[key]}", not 6 hex digits`);
      const element = new RegExp(`<a:${key}>[\\s\\S]*?</a:${key}>`);
      if (!element.test(scheme)) throw new Error(`${part}: no <a:${key}> in the colour scheme`);
      scheme = scheme.replace(element, () => `<a:${key}><a:srgbClr val="${hex}"/></a:${key}>`);
    }
    zip.file(part, xml.replace(found[0], () => scheme));
  }
  // The deck's theme is dark: dk1 is the light text colour and lt1 the dark background. Notes are read on a white
  // notes pane, so the notes master maps its text (tx1) to lt1 and its background (bg1) to dk1: dark text on light.
  const notesMasters = Object.keys(zip.files).filter((n) => /^ppt\/notesMasters\/notesMaster\d+\.xml$/.test(n));
  const notesMap = { bg1: "dk1", tx1: "lt1", bg2: "dk2", tx2: "lt2" };
  for (const part of notesMasters) {
    const xml = await zip.file(part).async("string");
    const out = xml.replace(/<p:clrMap\b[^>]*>/, (tag) =>
      Object.entries(notesMap).reduce((t, [k, v]) => t.replace(new RegExp(`\\b${k}="\\w+"`), `${k}="${v}"`), tag));
    if (out === xml) throw new Error(`${part}: no p:clrMap to set`);
    zip.file(part, out);
  }
  await saveZip(zip, pptxPath);
}

// Returns the media part names removed (each one a byte-identical copy of an earlier part).
async function dedupeMedia(pptxPath) {
  const zip = await openZip(pptxPath);
  const media = Object.keys(zip.files).filter((n) => n.startsWith("ppt/media/") && !zip.files[n].dir).sort();
  const relParts = Object.keys(zip.files).filter((n) => /^ppt\/.+\/_rels\/[^/]+\.rels$/.test(n));
  const firstByHash = new Map();
  const removed = [];
  for (const part of media) {
    const hash = crypto.createHash("sha256").update(await zip.file(part).async("nodebuffer")).digest("hex");
    if (!firstByHash.has(hash)) {
      firstByHash.set(hash, part);
      continue;
    }
    const keep = firstByHash.get(hash).slice("ppt/media/".length);
    const dup = part.slice("ppt/media/".length);
    for (const rel of relParts) {
      const xml = await zip.file(rel).async("string");
      const out = xml.split(`Target="../media/${dup}"`).join(`Target="../media/${keep}"`);
      if (out !== xml) zip.file(rel, out);
    }
    const types = await zip.file("[Content_Types].xml").async("string");
    zip.file("[Content_Types].xml", types.replace(new RegExp(`<Override PartName="/ppt/media/${escapeRe(dup)}"[^>]*/>`, "g"), ""));
    zip.remove(part);
    removed.push(part);
  }
  if (removed.length) await saveZip(zip, pptxPath);
  return removed;
}

module.exports = { applyThemeColors, dedupeMedia };
