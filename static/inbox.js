const $ = id => document.getElementById(id);
const token = document.querySelector('meta[name="csrf"]').content;
const LABEL = {STOP: "RED: SCAM DANGER", CARE: "YELLOW: CAREFUL", SAFE: "GREEN: NO SCAM SIGNS"};
const count = {scam: 0, real: 0};
const el = (tag, text, cls) => Object.assign(document.createElement(tag), {textContent: text, className: cls || ""});

async function arrive(kind) {
  $("error").textContent = "";
  try {
    const r = await fetch("/api/simulate", {method: "POST", headers: {"Content-Type": "application/json", "X-CSRF-Token": token}, body: JSON.stringify({kind, n: count[kind]++})});
    const d = await r.json();
    if (!r.ok) throw new Error(d.error);
    const li = el("li", "", "msg " + d.level);
    li.append(el("span", LABEL[d.level], "badge " + d.level), el("b", d.sender), el("p", d.sms), el("p", d.text[1], "advice"), el("small", d.reasons.join(". ")));
    $("inbox").prepend(li);
    $("empty").hidden = true;
  } catch (e) { $("error").textContent = "Could not simulate: " + e.message; }
}
$("scam").onclick = () => arrive("scam");
$("real").onclick = () => arrive("real");
