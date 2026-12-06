const $ = id => document.getElementById(id);
const token = document.querySelector('meta[name="csrf"]').content;

async function post(url, body) {
  const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json", "X-CSRF-Token": token}, body: JSON.stringify(body)});
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || "Server error");
  return data;
}
function reset() { if ($("aibox")) { $("aibox").hidden = true; $("aitext").textContent = ""; $("aiconsent").checked = false; } $("out").hidden = $("reportbox").hidden = true; $("error").textContent = $("thanks").textContent = ""; $("consent").checked = false; }

$("check").onclick = async () => {
  const sms = $("sms").value.trim();
  if (!sms) return;
  reset();
  $("check").disabled = true;
  try {
    const d = await post("/api/check", {sms, sender: $("sender").value});
    if ($("sms").value.trim() !== sms) return;
    $("out").className = d.level;
    [$("title").textContent, $("advice").textContent] = d.text;
    $("reasons").replaceChildren(...d.reasons.map(t => Object.assign(document.createElement("li"), {textContent: t})));
    const agrees = (d.level === "STOP" && d.guess === "FAKE") || (d.level === "SAFE" && d.guess === "REAL");
    $("model").textContent = agrees ? `Model guess: ${d.guess}, confidence ${d.confidence}%` : "";
    $("out").hidden = false;
    $("reportbox").hidden = d.level === "SAFE";
    if ($("aibox")) $("aibox").hidden = false;
    $("total").textContent = d.stats.total;
    $("danger_pct").textContent = d.stats.danger_pct + "%";
    $("reports").textContent = d.stats.reports;
  } catch (e) {
    $("error").textContent = "Check failed. Do not trust the message; call family. " + e.message;
  } finally { $("check").disabled = false; }
};
$("report").onclick = async () => {
  try {
    await post("/api/report", {sms: $("sms").value, consent: $("consent").checked});
    $("thanks").textContent = "Thank you. It will be reviewed.";
  } catch (e) { $("thanks").textContent = e.message; }
};
$("sms").oninput = reset;
$("clear").onclick = () => { $("sms").value = ""; reset(); };
if ($("explain")) $("explain").onclick = async () => {
  const sms = $("sms").value.trim();
  try {
    const d = await post("/api/explain", {sms, consent: $("aiconsent").checked});
    if ($("sms").value.trim() === sms) $("aitext").textContent = d.explanation || "AI explanation unavailable. Follow the advice above.";
  } catch (e) { $("aitext").textContent = e.message; }
};
