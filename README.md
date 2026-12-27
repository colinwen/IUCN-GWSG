# Grouper and wrasse publications

A website of publications by members of the IUCN SSC Groupers and Wrasses Specialist Group. It searches for new papers every month, updates itself, and emails members every second month.

## First-time setup

1. **Website.** Settings > Pages > Source: choose **GitHub Actions**. On a free GitHub account the repository must be public.
2. **OpenAlex key.** Make a free account at openalex.org and copy the key from openalex.org/settings/api.
3. **Secrets.** Settings > Secrets and variables > Actions > New repository secret. Add:

   | Name | Value |
   |---|---|
   | `OPENALEX_API_KEY` | the OpenAlex key |
   | `CONTACT_EMAIL` | your own address. It receives replies and test emails. It is also given to Crossref as a contact |
   | `MEMBER_EMAILS` | every member's address. You can paste the list straight from your email program |
   | `SMTP_HOST` | your mail server, such as `smtp.gmail.com` |
   | `SMTP_PORT` | usually `587` |
   | `SMTP_USER` | the sending account |
   | `SMTP_PASSWORD` | its password. Gmail needs an app password |
   | `SMTP_FROM` | only if the sender differs from `SMTP_USER` |

4. **Approval before each email.** Settings > Environments > New environment, named `member-email`. Tick **Required reviewers** and add yourself. Do this before step 6, or emails go out without asking.
5. **Try it.** Actions > Update publications > Run workflow, with email set to **test**. Only `CONTACT_EMAIL` gets the message.
6. **Turn emails on.** Settings > Secrets and variables > Actions > Variables > New variable: `EMAIL_ENABLED` = `true`.

Never put email addresses in a file here: everyone can read a public repository.

## Everyday use

**Add a member.** Edit `data/members.csv`. Only `name` is required, but add an ORCID or OpenAlex ID if you can: it finds far more papers. Separate other published names with `|`. Put `yes` under `common_name` if many researchers share the name, so matches by name alone wait for you.

**Check doubtful papers.** Edit `data/decisions.csv` and put `yes` or `no` under `decision`. The site updates when you save.

**Start year.** The chart and main count begin at `start_year` in `config.json`. Older papers are in a closed section at the end of the list.

**Add papers without a DOI.** Fill in `data/extra_papers.csv`, one row per paper. Title, authors (separated by semicolons) and year are required. Members are recognised from the authors; use `members` if a name is missed. `fish` is `grouper`, `wrasse` or `both`. If the search finds the same title later, the row is ignored.

**Add a missing paper that has a DOI.** Add a row to `data/decisions.csv` with its DOI and `yes`.

**Remove a wrong paper.** Add a row with its DOI and `no`.

**Highlights.** Drafts are in `data/highlights.json` and appear only on the unlisted page `review.html`. Send that link to the authors. When an author confirms, change that highlight's `status` to `confirmed` and put their name in `confirmed_by`. It then appears on the public Highlights page. Check that the reply really came from an author: anyone can open the page. To let authors reply to you by email in one click, put your address in `confirm_email` in `config.json`. It will be public.

The pictures are in `site/art`, drawn by `tools/scenes.py`. A highlight uses one through its `image` field; without it, the page draws a plain chart. An entry marked `replaces` is a new version of a published highlight: when it is confirmed, delete the old entry.

**Find a member.** Fish, subjects and places are picked from titles, abstracts and keywords by the lists in `scripts/tags.py`.

**Approve an email.** GitHub notifies you. Open the run, read the list under "Papers in the next email", then Review deployments > Approve.

**Change the email months.** Edit `digest_months` in `config.json`.

**Change the years searched.** Each search covers only the current year. From January to March it also covers last year, because December papers often reach the databases late. To change that, edit `include_last_year_until_month` in `config.json` (`0` means never). Papers already listed always stay. A newly added member gets one full search of all years.

**Change which fish count.** Edit the word lists in `scripts/topics.py`.

## Limits

- Papers without a DOI are not found.
- A paper is listed automatically only if its title or abstract names a grouper, wrasse or parrotfish. Some publishers do not share abstracts, so those papers can still be missed.
- If a search source fails, the site keeps its list and tries again next month.
