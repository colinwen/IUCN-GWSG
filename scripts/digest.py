"""Members' email. `prepare` lists the new papers, `send` emails them.

Addresses come only from the MEMBER_EMAILS secret. They are never printed,
because the logs of a public repository are public.
"""
import datetime as dt, html, json, os, re, smtplib, sys
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from common import *

FILE = ROOT / "digest.json"


def cite(p):
    who = ", ".join(p["authors"][:6]) + (" et al." if len(p["authors"]) > 6 else "")
    return f"{who} ({p['year'] or 'no date'}). {plain(p['title'])}. {p['journal']}".rstrip(". ") + "."


def compose(papers, cfg, test):
    n = len(papers)
    subject = ("[Test] " if test else "") + f"GWSG: {n} new grouper and wrasse publication{'s' if n != 1 else ''}"
    intro = "These papers by group members were added to the publications page since the last email."
    foot = (f"This is an automated message from the {cfg['group_name']} publications page. "
            "To stop receiving it, or to report a missing or wrong paper, reply to this email.")
    text = intro + "\n\n" + "\n\n".join(f"{cite(p)}\nhttps://doi.org/{p['doi']}" for p in papers) + \
        f"\n\nAll publications: {cfg['site_url']}\n\n{foot}\n"
    rows = "".join(f'<p style="margin:0 0 16px">{html.escape(cite(p))}<br><a href="https://doi.org/{html.escape(p["doi"])}">'
                   f'https://doi.org/{html.escape(p["doi"])}</a></p>' for p in papers)
    body = (f'<div style="font:16px/1.5 sans-serif;color:#10343c;max-width:640px"><p>{intro}</p>{rows}'
            f'<p><a href="{html.escape(cfg["site_url"])}">See all publications</a></p>'
            f'<p style="font-size:13px;color:#4c666c">{html.escape(foot)}</p></div>')
    return subject, text, body


def prepare():
    test = os.environ.get("EMAIL_MODE") == "test"
    pubs = load_json(PUBS, [])
    papers = [p for p in pubs if p["emailed"] is None]
    if test and not papers:
        papers = pubs[:3]                   # sample, so there is something to look at
    save_json(FILE, papers)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"count={len(papers)}\n")
    if papers and os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("## Papers in the next email\n\n" + "".join(f"- {cite(p)}\n" for p in papers))
    print(f"{len(papers)} papers ready to email.")


def send():
    env, test = os.environ, os.environ.get("EMAIL_MODE") == "test"
    missing = [k for k in ("MEMBER_EMAILS", "SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD") if not env.get(k)]
    if missing:
        sys.exit("Add these repository secrets first: " + ", ".join(missing))
    people = list(dict.fromkeys(a.lower() for a in re.findall(r"[\w.+%'-]+@[\w-]+(?:\.[\w-]+)+", env["MEMBER_EMAILS"])))
    if test:
        people = [env["CONTACT_EMAIL"]] if env.get("CONTACT_EMAIL") else []
    pubs = {p["doi"]: p for p in load_json(PUBS, [])}
    papers = load_json(FILE, [])
    if not test:
        # skip anything already emailed or removed while this waited for approval
        papers = [p for p in papers if p["doi"] in pubs and pubs[p["doi"]]["emailed"] is None]
    if not papers or not people:
        print("Nothing to send.")
        return
    subject, text, body = compose(papers, config(), test)
    port, sent = int(env.get("SMTP_PORT") or 587), 0
    sender = env.get("SMTP_FROM") or env["SMTP_USER"]
    try:
        smtp = smtplib.SMTP_SSL(env["SMTP_HOST"], port, timeout=60) if port == 465 else smtplib.SMTP(env["SMTP_HOST"], port, timeout=60)
        with smtp:
            if port != 465:
                smtp.starttls()
            smtp.login(env["SMTP_USER"], env["SMTP_PASSWORD"])
            for person in people:           # one message each, so nobody sees the list
                m = EmailMessage()
                m["Subject"], m["To"] = subject, person
                m["From"] = formataddr(("GWSG publications (automated)", sender))
                m["Reply-To"] = env.get("CONTACT_EMAIL") or sender
                m["Message-ID"] = make_msgid(domain="gwsg-publications.invalid")
                m["Auto-Submitted"] = "auto-generated"
                m.set_content(text)
                m.add_alternative(body, subtype="html")
                try:
                    smtp.send_message(m)
                    sent += 1
                except smtplib.SMTPServerDisconnected:
                    break
                except (smtplib.SMTPException, ValueError):
                    pass
    except smtplib.SMTPAuthenticationError:
        sys.exit("The mail server refused the login. Check SMTP_USER and SMTP_PASSWORD.")
    except (smtplib.SMTPException, OSError) as e:
        if not sent:
            sys.exit(f"Could not send: {type(e).__name__}")
    print(f"Sent to {sent} of {len(people)} addresses.")
    if not sent:
        sys.exit("No message was accepted.")
    if sent < len(people):
        print(f"::warning::{len(people) - sent} messages were not accepted.")
    if not test:
        for p in papers:
            pubs[p["doi"]]["emailed"] = dt.date.today().isoformat()
        save_json(PUBS, sorted(pubs.values(), key=lambda p: (p["date"] or "", p["doi"]), reverse=True))


if __name__ == "__main__":
    {"prepare": prepare, "send": send}[sys.argv[1]]()
