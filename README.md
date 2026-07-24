# n8n Customer Feedback Router

An automation pipeline that pulls customer feedback from three different sources, uses Claude to classify and cluster the issues, routes each cluster to the right team, and delivers two different outputs depending on who's reading it: a detailed weekly email digest per team, and a short daily Slack snapshot of the top issues across the whole company.

**Stack:** n8n (self-hosted, Docker), Claude (Anthropic API), Python (data prep), SMTP + Slack webhooks for delivery.

---

## What it does

1. **Ingests** three CSVs simulating app reviews, support tickets, and customer surveys for a language-learning app (themed on real, public Duolingo review data - more on that below).
2. **Normalizes** all three into one shape and merges them into a single dataset.
3. **Classifies and clusters** the merged feedback using Claude: confirms or corrects each item's category, groups related items into named issue clusters, and generates a team-specific recommendation for each cluster.
4. **Routes** each cluster to the team that owns it (Finance, Product, Growth, or CS) based on category.
5. **Delivers** two outputs:
   - A weekly HTML email digest per team, showing every issue cluster routed to them, sorted by volume, with one deep-dive on their top priority.
   - A daily Slack message showing the top 5 highest-volume issues across all teams, ranked, so anyone can see the biggest problems at a glance without opening an email.

---

## Architecture

```
app_reviews.csv  ─┐
support_tickets.csv ─┼─→ Normalize → Merge → Aggregate → Claude (classify + cluster)
customer_surveys.csv ─┘                                        │
                                                                 ▼
                                                     Split clusters → Route by team
                                                                 │
                                        ┌────────────┬──────────┼──────────┐
                                        ▼            ▼          ▼          ▼
                                     Finance      Product     Growth      CS
                                     digest       digest      digest    digest
                                     email        email       email     email

                                                                 │
                                                                 ▼
                                                   Aggregate all clusters → Slack
                                                   (top 5 by volume, all teams)
```

---

## Key decisions

This section is really the point of the README. Anyone can wire up n8n nodes. What I think is worth reading here is *why* the pipeline looks the way it does.

**The category taxonomy came from the data, not from a guess.**
I started with a hypothesis list of 6 categories including "Notifications/Engagement." After sampling and reading real review text, that category never showed up as anyone's primary complaint, so I dropped it. The 5 categories that made it into the final taxonomy (Monetization/Paywall, Bug/Technical, Content/Curriculum Quality, UX/Usability, Customer Service) are the ones that actually appeared in the data, not the ones I assumed would.

**Recommendations are team-specific and genuinely actionable, on purpose.**
Real organizations often constrain how directive AI-generated recommendations can be, for legitimate change-management reasons. Without that constraint here, I pushed recommendations to be as concrete and actionable as possible: specific SLA numbers, specific UI fixes, specific engineering asks, not "monitor the situation." That's closer to what a good recommendation should actually look like when nothing's holding it back.

**Per-team emails instead of one combined digest.**
Also from real experience: long combined digests get skimmed or ignored. A team actually reads what's sent to them when it's short and clearly scoped to them, not buried in an all-hands version nobody opens. So each team gets its own email, scoped to only what routes to them, redesigned around a scannable card layout instead of a wall of text, with only the single highest-priority issue getting a full deep-dive.

**Slack and email intentionally show different things.**
The email is exhaustive and per-team, meant to be read once a week. Slack shows the top 5 issues by volume across *all* teams combined, meant to be glanced at daily. Same underlying data, two different views for two different use cases. That's the actual point of "multi-channel," not just having two integrations for the sake of it.

**One issue can legitimately route to two teams, and I left that in.**
One review touched both an unresolved bug and a support responsiveness failure. Claude clustered it into both the Product bug cluster and the CS escalation cluster. That's not a bug in the pipeline, it's correct behavior. A lot of real customer issues genuinely are cross-functional, and forcing every item into exactly one bucket would have been less accurate, not more.

**Uncategorized survey responses stay uncategorized.**
Some survey feedback is blank or too vague to classify ("ok", "n/a", empty text box). Rather than force those into "Positive/No Action," I gave them their own label and let the pipeline skip them entirely. A real system should be able to say "I don't have enough information here" instead of guessing.

---

## Data sources

- **App reviews:** a stratified sample of 55 rows pulled from the [Duolingo Google Play Reviews dataset on Kaggle](https://www.kaggle.com/datasets/ganangsetyohadi/duolingo-google-play-reviews) (MIT license), weighted toward negative/mid reviews since that's where the real complaint volume lives, with enough positive reviews kept in to test the "no action needed" path.
- **Support tickets:** fully simulated (no public dataset exists for this, for obvious privacy reasons), written to match the same product context and category taxonomy that came out of the review data, plus one category (Customer Service) that only shows up in direct support contact.
- **Customer surveys:** fully simulated, mixing NPS and CSAT formats, with intentionally blank/low-effort responses included since that's realistic survey behavior.

All three are generated by Python scripts in `/seed-data-generation`, seeded for reproducibility. This step only exists because this is a portfolio demo simulating what real input data would look like. In an actual deployment, n8n would pull directly from a review scraper, a ticketing system, and a survey tool instead.

**Disclaimer:** this project is unaffiliated with Duolingo. It's themed around their public review data purely because it's a real, recognizable, well-documented consumer app with enough complaint variety to build a realistic demo around.

---

## Setup

**Requirements:** Docker Desktop, Python 3, an Anthropic API key, an SMTP credential (Gmail app password or a sandbox like Mailtrap), a Slack incoming webhook URL.

1. Clone this repo.
2. Generate the seed data:
   ```
   cd seed-data-generation
   python 01_generate_app_reviews.py
   python 02_generate_support_tickets.py
   python 03_generate_customer_surveys.py
   ```
3. Run n8n in Docker, with your project folder mounted and file access whitelisted:
   ```
   docker run -it --rm --name n8n -p 5678:5678 \
     -v n8n_data:/home/node/.n8n \
     -v /path/to/this/repo:/data \
     -e N8N_RESTRICT_FILE_ACCESS_TO="/data;/home/node/.n8n-files" \
     docker.n8n.io/n8nio/n8n
   ```
4. Open `http://localhost:5678`, import the workflow JSON files from `/n8n-workflows` in order.
5. Add your Anthropic credential to the Anthropic Chat Model node, your SMTP credential to the Send Email nodes, and your Slack webhook URL to the Send Slack Summary node (paste it directly into the node, don't commit it to the repo).
6. Execute the workflow from the Manual Trigger node.

---

## Screenshots

**n8n workflow canvas**
![n8n canvas overview](screenshots/n8n-canvas-overview.png)

**Weekly email digest (Product team)**
![Email digest example](screenshots/email-digest-product.png)

**Daily Slack summary**
![Slack summary example](screenshots/slack-summary.png)

---

## Known limitations

- The AI occasionally splits one subcategory into two separate clusters instead of merging them (e.g. "Audio/mic recognition" showed up twice in one run). Minor clustering noise, not a routing error.
- Team email addresses and the Slack workspace are demo/placeholder, not real inboxes.
- The daily Slack summary includes "no new reports since yesterday" detection, comparing each run's top-5 signature against the last one using n8n's workflow static data. This only persists across scheduled/production executions, not manual test runs in the editor, so the behavior can't be verified by clicking "Execute Workflow" directly. It's expected to work correctly once the workflow is activated on a schedule, since that's what static data is designed for.
- This runs as a manual/on-demand workflow here. In production this would run on a schedule (weekly for email, daily for Slack) using n8n's Schedule Trigger instead of Manual Trigger.
- **On quiet days with no new feedback:** the Slack summary is designed to still post on its daily schedule rather than go silent, since silence from an automation is ambiguous (did it not run, or did nothing happen?). On a day with no new entries, it should say so explicitly ("No new reports since yesterday, current top issues remain:") and show the last known top-5, rather than skip sending. This would need a small state comparison step (today's top clusters vs. yesterday's) that isn't built into this version, but the intended behavior is documented here since it's a real design decision, not an oversight.
