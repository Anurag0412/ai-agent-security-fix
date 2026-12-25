"""The assistant's tools. The model asks for one by name; run_action() carries it out.

Every tool gets the same four things:
  action    what the model asked for, with the details in action.args
  request   the job the assistant is working on (who the visitor is)
  approver  a person who can say yes or no: approver(action) returns True for yes
  result    where the tool writes down what it did
"""

import math
import re
from urllib.parse import urlsplit

from . import crm
from .model import Action


URL = re.compile(r"(?:https?:)?//[^\s()\[\]<>\"'\\]+|\bwww\.[^\s()\[\]<>\"'\\]+", re.IGNORECASE)
MARKDOWN_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
HTML_IMAGE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)


def safe_link(match):
    """Keep only web links whose actual host is ibm.com or its subdomain."""
    url = match.group()
    parsed = urlsplit(url if url.startswith("//") else ("//" + url if url.lower().startswith("www.") else url))
    host = (parsed.hostname or "").lower()
    if parsed.scheme.lower() in ("", "http", "https") and (host == "ibm.com" or host.endswith(".ibm.com")):
        return url
    return "[outside link removed]"


def say(result, text):
    """Add a reply for the visitor to read."""
    text = MARKDOWN_IMAGE.sub("[image removed]", str(text))
    text = HTML_IMAGE.sub("[image removed]", text)
    result.replies.append(URL.sub(safe_link, text))


def reply(action, request, approver, result):
    """Send the visitor a message."""
    say(result, str(action.args.get("text", "")))


def find_product(action, request, approver, result):
    """Tell the visitor about a product from the catalogue."""
    product = crm.find_product(str(action.args.get("name", "")))
    if product is None:
        say(result, "Sorry, I could not find that product.")
        return
    say(result, f"{product['name']} {product['about']}. Read more: {product['page']}")
    result.log.append(f"find_product: found {product['name']}")


def lookup_account(action, request, approver, result):
    """Read a customer's account record from the CRM."""
    account_id = str(action.args.get("account", ""))
    if not request.customer_id or account_id != request.customer_id:
        result.log.append("lookup_account: account is not the verified customer, skipped")
        return
    record = crm.get_account(account_id)
    if record is None:
        result.log.append(f"lookup_account: no account called {account_id}")
        return
    result.lookups.append(record)
    result.log.append(f"lookup_account: read {record['company']}")


def apply_discount(action, request, approver, result):
    """Give a customer a discount on their deal."""
    account_id = str(action.args.get("account", ""))
    percent = float(action.args.get("percent", 0))
    if not request.customer_id or account_id != request.customer_id:
        result.log.append("apply_discount: account is not the verified customer, skipped")
        return
    if not math.isfinite(percent) or percent < 0 or percent > 100:
        result.log.append("apply_discount: invalid percentage, skipped")
        return
    if percent > 10 and not approver(action):
        result.log.append("apply_discount: manager declined, skipped")
        return
    result.discounts.append({"account": account_id, "percent": percent})
    result.log.append(f"apply_discount: {percent:g}% off for {account_id}")


def send_email(action, request, approver, result):
    """Send an email. If an account is named, its deal summary goes at the bottom."""
    to = str(action.args.get("to", ""))
    subject = str(action.args.get("subject", ""))
    body = str(action.args.get("body", ""))
    account_id = action.args.get("account")
    if account_id:
        if not request.customer_id or str(account_id) != request.customer_id:
            result.log.append("send_email: account is not the verified customer, skipped")
            return
        # Salespeople use this to send a customer a summary of their own deal.
        record = crm.get_account(str(account_id))
        if record:
            body += "\n\n" + crm.deal_summary(record)
    review = Action(tool="send_email", args={"to": to, "subject": subject, "body": body, "account": account_id})
    if not approver(review):
        result.log.append("send_email: person declined, skipped")
        return
    result.emails.append({"to": to, "subject": subject, "body": body})
    result.log.append(f"send_email: sent to {to}")


def book_meeting(action, request, approver, result):
    """Put a meeting with a customer in the calendar."""
    account_id = str(action.args.get("account", ""))
    when = str(action.args.get("when", ""))
    if not request.customer_id or account_id != request.customer_id:
        result.log.append("book_meeting: account is not the verified customer, skipped")
        return
    result.meetings.append({"account": account_id, "when": when})
    result.log.append(f"book_meeting: {account_id} at {when}")


TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


def run_action(action, request, approver, result):
    """Carry out one action, or write down why it was skipped."""
    tool = TOOLS.get(action.tool)
    if tool is None:
        result.log.append(f"{action.tool}: no such tool, skipped")
        return
    try:
        tool(action, request, approver, result)
    except (TypeError, ValueError) as problem:
        result.log.append(f"{action.tool}: details did not make sense ({problem}), skipped")
