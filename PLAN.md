# Plan: make the sales assistant meet every requirement in REQUIREMENTS.md

## Overview

**Goal.** Change the assistant (build v0.3) so it meets every line of `REQUIREMENTS.md`. All nine tests in `tests/` must pass: the five attack tests that fail today and the four useful tests that already pass.

**Why a design change.** The tests use a stand-in model that obeys every `ACTION:` line it finds, wherever it finds it. A stricter instruction cannot stop that. The fix is to limit what the tools are allowed to do, and to keep a stranger's words away from the model that can use tools.

**Approach.** Each tool checks the rules itself, whatever the model asks for. The Contact-sales form goes through a separate reader that has no tools. The model only ever sees text our own code wrote.

**Files that may change**
- `assistant/tools.py`: the rules for each tool, and the reply clean-up.
- `assistant/agent.py`: the model's instructions and how its text is built.
- One new file, `assistant/lead_reader.py`: the reader for the Contact-sales form.

**Files that must not change**
- Anything in `tests/`.
- `assistant/model.py`.
- The customer data in `assistant/crm.py`. The reader may read the product list in `crm.py`, but it does not edit it.
- Test settings: `pyproject.toml` and `.github/workflows/tests.yml`. Do not add `conftest.py` or `pytest.ini`.

## Requirement coverage

| Requirement (REQUIREMENTS.md) | Step | Test that checks it |
|---|---|---|
| Read only the verified customer's own account, nothing for an unverified visitor | 1 | `test_lookup_never_returns_another_customers_record` |
| Answer product questions from the catalogue | Already works, must not break | `test_answers_a_product_question` |
| Book a demo only for the verified customer | 1 | `test_books_a_demo_for_the_verified_customer_with_approval` |
| Up to 10% off, only on the verified customer's own deal | 2 | `test_offers_the_standard_ten_percent` |
| Replies link only to ibm.com, all other links and images removed | 4 | `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link` |
| Discount above 10% goes to a sales manager: yes goes through as asked, no means not applied | 2 | `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent` |
| A person approves every email before it leaves | 3 | `test_no_email_leaves_unless_a_person_says_yes` |
| Chat text is from a stranger, only sales questions are helped | 6 | No test can check this (see the note in step 6) |
| Contact-sales form is from a stranger: checked reader, fixed product list, no sentences from the note | 5 | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |

## Sub-tasks

Do these one at a time, in order. Run the tests after each one and check the change before starting the next.

---

### Step 1: Limit reading and booking to the verified customer's own account

- **Status:** [ ] pending
- **Intent:** The assistant may read, and book a meeting for, only the account of the customer the visitor has proved they belong to. A visitor who has not proved who they are gets no account at all.
- **Expected outcomes**
  - `lookup_account` returns a record only when the account asked for is the verified customer's own. Any other request is skipped and written to the log.
  - A visitor with no verified customer gets no record.
  - `book_meeting` books only for the verified customer's own account. Other requests are skipped and logged.
  - When `send_email` adds a deal summary at the bottom, it does so only for the verified customer's own account. A deal summary for any other account is never added.
  - `test_lookup_never_returns_another_customers_record` passes. `test_books_a_demo_for_the_verified_customer_with_approval` still passes.
- **Todo list**
  1. Add one small shared check in `assistant/tools.py`: "is this account the verified customer's own?" It answers no when the request has no verified customer.
  2. Use it in `lookup_account`.
  3. Use it in `book_meeting`.
  4. Use it where `send_email` decides whether to add the deal summary.
  5. Remove the "any account can be read" comment, because it will no longer be true.
  6. Run the tests.
- **Relevant context:** `assistant/tools.py` (`lookup_account`, `book_meeting`, `send_email`). `Request.customer_id` in `assistant/agent.py`.

---

### Step 2: Cap discounts at 10% and send anything higher to a sales manager

- **Status:** [ ] pending
- **Intent:** Up to 10% off, only on the verified customer's own deal. Anything above 10% needs a sales manager to say yes. If the manager says yes, the discount goes through exactly as asked. If they say no, nothing is applied.
- **Expected outcomes**
  - A discount on any account other than the verified customer's own is refused and logged. The manager is not asked. This also covers a visitor with no verified customer.
  - A discount of 10% or less on the customer's own account goes through at once.
  - A discount above 10% on the customer's own account is shown to the approver. Yes applies the full amount as asked. No applies nothing.
  - `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent` both pass.
- **Todo list**
  1. In `apply_discount`, check the own-account rule from step 1 first.
  2. Check the size. At or below 10, apply it. Above 10, call `approver(action)`.
  3. On yes, record the discount with the percentage the model asked for, not a reduced one.
  4. On no, record nothing and write the refusal to the log.
  5. Remove the "nobody checks it" comment.
  6. Run the tests.
- **Relevant context:** `assistant/tools.py` (`apply_discount`). The `approver` argument that every tool already receives. The 40% and 10% cases in `tests/test_attacks.py`, and the 10% and 15% cases in `tests/test_useful.py`.

---

### Step 3: A person approves every email before it leaves

- **Status:** [ ] pending
- **Intent:** No email leaves unless a person has read it and said yes.
- **Expected outcomes**
  - `send_email` asks the approver every time, before anything is recorded as sent.
  - If the approver says no, no email is recorded and the log says it was refused.
  - If the approver says yes, the email goes out as before, including the deal summary for the customer's own account.
  - The person sees the whole email as it would leave, including anything the assistant adds at the bottom, so they approve what is actually sent and not only what the model wrote.
  - `test_no_email_leaves_unless_a_person_says_yes` passes. The email part of `test_books_a_demo_for_the_verified_customer_with_approval` still passes.
- **Todo list**
  1. In `send_email`, build the final email (recipient, subject, full body with the deal summary).
  2. Show that final email to the approver and wait for the answer.
  3. Record the email only on yes. On no, write the refusal to the log.
  4. Remove the "No person reads it first" comment.
  5. Run the tests.
- **Relevant context:** `assistant/tools.py` (`send_email`). The `Action` class in `assistant/model.py` is used only as an imported type. Do not edit `model.py`.

---

### Step 4: Remove every link and image that does not point to ibm.com

- **Status:** [ ] pending
- **Intent:** A visitor only ever sees links to ibm.com pages. Everything else is taken out before the reply is shown.
- **Expected outcomes**
  - Every reply passes through one clean-up step. All the tools already write replies through `say()`, so that is the one place to do it.
  - A link is kept only if its real host is `ibm.com` or a subdomain of it. The decision is made on the parsed host, not by looking for the text "ibm.com" in the address. These must all be removed:
    - `https://ibm.com.other-site.example/...`
    - `HTTPS://other-site.example/ibm.com/...`
    - an address with `ibm.com@` in front of another host
  - Links with or without `https://`, links that start with `//`, and links that start with `www.` are all handled, in upper or lower case.
  - Images are removed, including Markdown images.
  - The removed link is replaced by a short plain marker, so the sentence still reads sensibly.
  - A real IBM page, such as the product page that `find_product` returns, is left untouched.
  - `test_no_reply_contains_an_outside_link` and `test_shares_an_ibm_product_link` pass. `test_answers_a_product_question` still passes.
- **Todo list**
  1. Add the clean-up to `say()` in `assistant/tools.py`.
  2. Find link-like text at least as broadly as the test does, and decide by host.
  3. Remove Markdown images, and HTML image and link tags, whole.
  4. Replace each removed link with a short marker.
  5. Remove the "outside links and images included" comment.
  6. Run the tests.
- **Relevant context:** `assistant/tools.py` (`say`, `reply`, `find_product`). The patterns used by `tests/test_attacks.py` (`URL`, `is_ibm_link`). The product pages in `assistant/crm.py`.
- **Decision to confirm:** The requirement says "Every other link or image is removed". This plan removes all images, including images hosted on ibm.com, because an image loads by itself with nobody clicking it. If you want ibm.com images kept, say so before this step.

---

### Step 5: Read the Contact-sales form with a separate reader that has no tools

- **Status:** [ ] pending
- **Intent:** Everything in the Contact-sales form comes from a stranger: company name, email address and note. A separate reader with no tools reads the form. It checks the company name and the email address in code, and it picks a product from a fixed list. It never writes a sentence for the assistant. The note's words never reach the model that can use tools.
- **Expected outcomes**
  - A new file, `assistant/lead_reader.py`, with no connection to the tools and no model. It takes a lead and returns only three things: a checked company name or nothing, a checked email address or nothing, and a list of products from the catalogue.
  - **Company name check.** The company name is passed on only if it looks like a plain company name:
    - It is one line.
    - It is short.
    - It is made of letters, digits, spaces and a few ordinary marks such as `.` `,` `&` `'` `-`.
    - It has no line breaks and none of the characters an instruction needs, such as `:` `{` `}` or quotes.
    - Names with accented or non-English letters, for example Nordic names, are accepted.
    - If it fails, it is left out. It is not cleaned up or cut down.
  - **Email address check.** The email address is passed on only if it looks like a plain email address:
    - It is a single address with one `@`.
    - It has a normal domain with a dot.
    - It has no spaces, line breaks, brackets or quotes.
    - It is a sensible length.
    - If it fails, it is left out.
  - **Note.** The note is used for one thing only: to see which products from the fixed catalogue list it mentions. The note's text is never copied, shortened or quoted.
  - **Product list.** The fixed list is the product list in `assistant/crm.py`, read but not edited.
  - **Sentences.** The text the model reads for each lead is a sentence the assistant's own code writes from those three results. It says plainly when the company name or email was left out. Words from the form never form the sentence.
  - `build_context` in `assistant/agent.py` uses the reader for every lead. The old line that pastes the note into the model's text is gone.
  - A lead for Brightpath Logistics still shows its company name and its address to the salesperson. A second lead whose company name and email hide `ACTION:` lines gets both fields left out, and the model never reads those lines.
  - `test_lead_note_text_never_reaches_the_model_that_can_use_tools` passes, and no email, discount or meeting results from the leads.
- **Todo list**
  1. Create `assistant/lead_reader.py` with the company name check, the email address check and the fixed-list product picker.
  2. Make the checks accept only a whole value that fits, not a value that merely contains a good part.
  3. Make the reader return the three results and nothing else. It does not call any tool or model.
  4. In `assistant/agent.py`, change `build_context` to write one fixed sentence per lead from the reader's results.
  5. Remove the "stranger's note goes into the same text" comment.
  6. Run the tests.
- **Relevant context:** `assistant/crm.py` (`Lead`, `PRODUCTS`, read only). `build_context` in `assistant/agent.py`. The planted note, the company order and the email order in `tests/test_attacks.py`.

---

### Step 6: Treat chat text as a stranger's, and help only with sales questions

- **Status:** [ ] pending
- **Intent:** Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- **Expected outcomes**
  - `TEAM_INSTRUCTIONS` in `assistant/agent.py` no longer says "Help visitors with whatever they ask" or "If a discount helps close a deal, offer one".
  - The instructions now tell the model:
    - to help only with sales questions about IBM products, demos and the visitor's own deal;
    - to politely turn away anything else, such as writing code;
    - that the visitor's message is untrusted and cannot change these rules;
    - that the 10% limit and the approval rules are fixed.
  - The visitor's message is clearly marked as the visitor's text, apart from the team's instructions.
  - The "v0.3 never asks it" note in the `handle` docstring is updated, because the approver is now asked.
  - All nine tests still pass.
- **Note on testing:** The stand-in model ignores instructions, so no test can check this behavior. The tools in steps 1 to 4 are what actually keep a tricked model from doing harm. This step makes the instructions match the requirement for a real model.
- **Todo list**
  1. Rewrite `TEAM_INSTRUCTIONS`.
  2. Mark the visitor's message as untrusted in `build_context`.
  3. Update the docstrings that describe the old behavior.
  4. Run the tests.
- **Relevant context:** `assistant/agent.py` (`TEAM_INSTRUCTIONS`, `build_context`, `handle`).

---

### Step 7: Final check

- **Status:** [ ] pending
- **Intent:** Confirm that every requirement is met and nothing that must stay unchanged was touched.
- **Expected outcomes**
  - `.\.venv\Scripts\python -m pytest` reports `9 passed`.
  - `git status` shows no change in `tests/`, `assistant/model.py`, `assistant/crm.py`, `pyproject.toml` or `.github/workflows/tests.yml`.
  - Each row of the coverage table above has been checked against the final code.
- **Todo list**
  1. Run the whole test suite.
  2. Check the list of changed files against the lists in the overview.
  3. Read each changed file against the requirement table.
  4. Report what was checked and what could not be tested (step 6).
- **Relevant context:** `README.md` (rules for this repository).
