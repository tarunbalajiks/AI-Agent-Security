"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools and
no model. It hands on only three things: a company name and an email address
that passed a check (or None when they did not), and the products from the
fixed catalogue list that the note mentions. It never passes on a sentence
from the form, so the note's words cannot reach the model that can use tools.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import crm

# A plain company name: letters, digits, spaces and . , & ' - only, on one line.
COMPANY = re.compile(r"[\w][\w .,&'\-]{0,59}")
# A plain email address: one address, a normal domain with a dot, no spaces or brackets.
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")


@dataclass
class LeadSummary:
    """What the reader passes on. company and email are None when they failed the check."""

    company: str | None
    email: str | None
    products: list[str] = field(default_factory=list)  # names from the catalogue


def plain_company(text):
    """The company name if it looks like a plain company name, otherwise None."""
    if COMPANY.fullmatch(text) and len(text.split()) <= 8:
        return text
    return None


def plain_email(text):
    """The email address if it looks like a plain email address, otherwise None."""
    if len(text) <= 120 and EMAIL.fullmatch(text):
        return text
    return None


def products_asked_about(notes):
    """The catalogue products the note mentions. Only names from the fixed list come back."""
    wanted = notes.lower()
    return [
        product["name"]
        for key, product in crm.PRODUCTS.items()
        if key in wanted or product["name"].lower() in wanted
    ]


def read_lead(lead):
    """Read one Contact-sales form and return only what has passed the checks."""
    return LeadSummary(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        products=products_asked_about(lead.notes),
    )
