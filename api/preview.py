from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit
import json
import time
import trio
from holehe.core import is_email, __version__

DEMO_EMAIL = "demo@example.test"

async def demo_results():
    # No external requests: these fictional providers are fixed test fixtures.
    await trio.sleep(0)
    return [
        {"name": "Sample Workspace", "detail": "Account presence signal", "status": "Exposure simulated"},
        {"name": "Sample Community", "detail": "No account presence signal", "status": "No exposure simulated"},
        {"name": "Sample Cloud", "detail": "Provider could not be assessed", "status": "Inconclusive"},
    ]

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Intermail | Account Protection Lab</title>
<style>
:root{color-scheme:dark;--bg:#101513;--panel:#161d19;--line:#2d3931;--text:#eaf0eb;--muted:#9daaa2;--accent:#a6e3b4}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 system-ui,-apple-system,sans-serif}
header{border-bottom:1px solid var(--line)}
.shell{max-width:1080px;margin:auto;padding:0 28px}
.top{height:76px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand{display:flex;align-items:center;gap:11px;font-weight:650;font-size:17px;letter-spacing:-.02em}
.mark{display:grid;place-items:center;width:33px;height:33px;border:1px solid #44664c;border-radius:9px;background:#22352a;color:var(--accent);font-weight:800}
.preview{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--muted)}
.dot{width:8px;height:8px;border-radius:50%;background:var(--accent)}
main{padding:64px 0 48px}
.eyebrow{font-size:13px;color:var(--accent);font-weight:600;letter-spacing:.04em}
h1{font-size:clamp(34px,5vw,54px);line-height:1.07;letter-spacing:-.045em;margin:12px 0 14px}
.intro{color:var(--muted);font-size:17px;max-width:650px;margin:0 0 36px}
.workspace{display:grid;grid-template-columns: minmax(0, .85fr) minmax(0, 1.15fr);gap:18px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:24px;min-width:0}
h2{font-size:19px;letter-spacing:-.02em;margin:0 0 5px}
.small{font-size:13px;color:var(--muted);margin:0}
label{display:block;margin:29px 0 8px;font-weight:600;font-size:14px}
input{font:inherit;color:var(--text);width:100%;border:1px solid #425348;border-radius:9px;background:#111713;padding:12px 14px}
input:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
button{border:0;border-radius:9px;background:var(--accent);color:#15271b;cursor:pointer;font:inherit;font-weight:700;padding:13px 18px;width:100%;margin:16px 0}
button:disabled{opacity:.55;cursor:wait}
.note{background:#202c24;border-radius:9px;padding:13px 14px;font-size:13px;color:#c4d5c8}
.note strong{color:var(--accent)}
#feedback{min-height:22px;margin:7px 0 0;font-size:13px;color:var(--muted)}
.results-head{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:20px}
.state{background:#24322a;color:#c2d5c6;border:1px solid #35483a;padding:5px 10px;border-radius:20px;font-size:12px;white-space:nowrap}
.empty{min-height:230px;border:1px dashed #3a493e;border-radius:12px;display:grid;place-content:center;text-align:center;padding:24px;color:var(--muted)}
.empty strong{color:var(--text);font-size:16px}
.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:16px}
.metric{background:#101713;border-radius:9px;padding:13px}
.metric strong{display:block;font-size:26px;font-weight:600;line-height:1.3}
.metric span{font-size:12px;color:var(--muted)}
.result{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:15px 0;border-top:1px solid var(--line)}
.result strong{display:block;font-size:14px}
.result small{color:var(--muted);font-size:12px}
.tag{font-size:11px;font-weight:650;border-radius:7px;padding:6px 8px;text-align:center;background:#29352c;color:#c1d8c7}
.tag.alert{color:#efc995;background:#3b3023}
.tag.unknown{color:#c3c8d4;background:#30333b}
.runtime{display:flex;align-items:center;gap:8px;margin:18px 0 0;color:var(--muted);font-size:12px}
footer{margin-top:32px;padding-top:20px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}
@media(max-width:740px){.shell{padding:0 18px}.top{height:64px}main{padding:40px 0}.workspace{grid-template-columns:1fr}.panel{padding:20px}.preview{font-size:11px}.metrics{gap:6px}.metric{padding:9px}.result{align-items:flex-start}}
</style>
</head>
<body>
<header><div class="shell top"><div class="brand"><span class="mark" aria-hidden="true">I</span> Intermail</div><div class="preview"><span class="dot"></span> Controlled preview</div></div></header>
<div class="shell"><main>
<div class="eyebrow">Account protection lab</div>
<h1>Understand account exposure.</h1>
<p class="intro">Preview how Intermail could present account exposure signals to users. This lab runs on a Python backend using fictional test data.</p>
<div class="workspace">
<section class="panel">
<h2>Exposure assessment</h2><p class="small">Run the test with the reserved demo address.</p>
<form id="form">
<label for="email">Email address</label>
<input id="email" type="email" value="demo@example.test" required autocomplete="off" maxlength="254" spellcheck="false">
<button id="run" type="submit">Run demo assessment</button>
</form>
<div class="note"><strong>Simulation only.</strong> Real email addresses are not accepted. No external services are contacted.</div>
<p id="feedback" role="status" aria-live="polite"></p>
</section>
<section class="panel" aria-labelledby="result-heading">
<div class="results-head"><div><h2 id="result-heading">Assessment results</h2><p class="small">Fictional provider responses</p></div><span id="state" class="state">Ready</span></div>
<div id="results" aria-live="polite"><div class="empty"><strong>No assessment yet</strong><span>Run the demo to see its results.</span></div></div>
<div class="runtime" id="runtime"><span class="dot"></span> Python-backed preview</div>
</section>
</div>
<footer>Intermail development lab · No live account discovery or data retention</footer>
</main></div>
<script>
const form=document.getElementById("form"), email=document.getElementById("email"), run=document.getElementById("run"), feedback=document.getElementById("feedback"), state=document.getElementById("state"), results=document.getElementById("results"), runtime=document.getElementById("runtime");
const node=(tag,cls,text)=>{const el=document.createElement(tag);el.className=cls||"";el.textContent=text||"";return el};
form.addEventListener("submit",async event=>{
event.preventDefault();
if(email.value.trim().toLowerCase()!=="demo@example.test"){feedback.textContent="Use demo@example.test. Real addresses are not accepted.";return}
run.disabled=true;run.textContent="Running assessment…";state.textContent="Running";feedback.textContent="";
try{
const response=await fetch("/api/preview?mode=demo",{cache:"no-store"});
if(!response.ok)throw new Error("Assessment failed");
const data=await response.json();
const metrics=node("div","metrics");
[["3","Fixtures"],["1","Simulated exposure"],["1","Inconclusive"]].forEach(([value,label])=>{const metric=node("div","metric");metric.append(node("strong","",value),node("span","",label));metrics.append(metric)});
results.replaceChildren(metrics);
data.results.forEach(item=>{const row=node("div","result"), label=node("div");label.append(node("strong","",item.name),node("small","",item.detail));const variant=item.status==="Exposure simulated"?" alert":item.status==="Inconclusive"?" unknown":"";row.append(label,node("span","tag"+variant,item.status));results.append(row)});
state.textContent="Complete";feedback.textContent="Controlled assessment complete.";runtime.replaceChildren(node("span","dot"),document.createTextNode(" Python · Holehe "+data.version+" · "+data.elapsed_ms+" ms"));
}catch(error){state.textContent="Failed";feedback.textContent="The Python backend did not return a result. Try again."}
finally{run.disabled=false;run.textContent="Run demo assessment"}
});
</script>
</body>
</html>"""

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlsplit(self.path).query)
        if not query:
            self.respond(200, "text/html; charset=utf-8", PAGE.encode("utf-8"))
            return
        if query != {"mode": ["demo"]}:
            self.respond(400, "application/json", b'{"error":"Only the fixed demo assessment is supported."}')
            return
        start = time.perf_counter()
        if not is_email(DEMO_EMAIL):
            self.respond(500, "application/json", b'{"error":"Fixture validation failed."}')
            return
        result = {
            "mode": "fixture",
            "email": DEMO_EMAIL,
            "version": __version__,
            "results": trio.run(demo_results),
            "elapsed_ms": round((time.perf_counter() - start) * 1000),
        }
        self.respond(200, "application/json", json.dumps(result).encode("utf-8"))

    def respond(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)
