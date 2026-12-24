# Flight Recorder for the sales assistant

**A black box for an AI agent: every action it was asked to take, every question put to a person, every answer, and a log that shows when someone edits it.**

## Who it is for

- **Compliance and risk teams** in regulated companies (banks, insurers, healthcare) that want to use an AI sales assistant but must show an auditor what it did.
- **Sales leaders** who need to answer "who approved that 15% discount?" without digging through chat logs.
- **Security teams** who want proof that an attack on the assistant was refused, and why.

## What it does

- Records every step in a hash chain: each entry carries a fingerprint of itself and of the entry before it.
- Writes down what the model asked for, what the assistant refused or skipped, every question to a person with their yes or no, and every reply the visitor saw.
- Checks the chain at any time. If one entry is changed, deleted or moved, it names the first broken entry.
- Produces a one-page HTML report for people who do not read logs.

## What it is worth

- **Evidence instead of trust.** The assistant's safety rules (own account only, 10% cap, a person approves every email) are already enforced in code. The recorder lets you prove they were enforced, entry by entry.
- **Faster audits and disputes.** One report shows what happened and who said yes.
- **Catches edited approvals.** Changing a manager's "no" to "yes" in the saved log breaks the chain, and the report says so.

## Honest limits (first version)

- A hash chain proves that entries were changed, not who changed them. Someone who can rewrite the whole file can rebuild the chain, so keep the head fingerprint somewhere else. Then cutting entries off the end is caught too.
- The log is a file on disk. A real product would add signing and storage outside the machine the assistant runs on.
- The report counts "refused or skipped" by reading the assistant's own log wording.

## Try it

```
.\.venv\Scripts\python demo_flight_recorder.py
```

It runs an attack, prints what the recorder wrote, saves the log, edits one approval, and shows the chain breaking. It also writes `flight_report.html` and `flight_report_tampered.html`, which open in a browser. The assistant's nine tests still pass.
