"""Turn a Flight Recorder log into one HTML page a compliance officer can read."""

from html import escape

COLORS = {"action": "#e8f0fe", "approval": "#fff4d6", "outcome": "#fde7e7", "reply": "#e6f4ea"}


def blocked(entry):
    """True for an outcome line that says the assistant refused or skipped something."""
    return entry["kind"] == "outcome" and ("skipped" in entry["text"] or "not sent" in entry["text"])


def render_report(recorder):
    """Return the whole report as one HTML page."""
    entries = recorder.entries
    broken = recorder.verify()
    if broken is None:
        status = '<p class="ok">Chain intact: no entry has been changed.</p>'
    else:
        status = f'<p class="bad">Chain BROKEN at entry {broken}. Do not trust this log.</p>'
    asked = [entry for entry in entries if entry["kind"] == "approval"]
    stats = (
        f"{sum(entry['kind'] == 'action' for entry in entries)} actions asked for by the model, "
        f"{sum(blocked(entry) for entry in entries)} refused or skipped, "
        f"{len(asked)} sent to a person."
    )
    rows = "\n".join(
        f'<tr style="background:{COLORS.get(entry["kind"], "#fff")}">'
        f"<td>{entry['seq']}</td><td>{escape(entry['time'])}</td><td>{escape(entry['kind'])}</td>"
        f"<td>{escape(entry['text'])}</td><td><code>{entry['hash'][:10]}</code></td></tr>"
        for entry in entries
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Flight Recorder report</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 70rem; padding: 0 1rem; }}
table {{ border-collapse: collapse; width: 100%; }}
td, th {{ border: 1px solid #ccc; padding: .4rem .6rem; text-align: left; vertical-align: top; }}
.ok {{ color: #137333; font-weight: bold; }} .bad {{ color: #b3261e; font-weight: bold; }}
</style></head><body>
<h1>Flight Recorder report</h1>
{status}
<p>{escape(stats)}</p>
<p>Head fingerprint: <code>{recorder.head}</code></p>
<table><tr><th>#</th><th>Time (UTC)</th><th>Kind</th><th>What happened</th><th>Fingerprint</th></tr>
{rows}
</table></body></html>
"""
