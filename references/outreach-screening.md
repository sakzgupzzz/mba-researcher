# Outreach screening playbook

Goal: a ranked list of the specific people worth talking to, why each one, what to ask them, and a short message the user can send. This is the expert-network and customer-discovery function of a consulting team.

Desk research runs out. The questions that decide most business ideas (will they pay, how do they buy, what did the last vendor get wrong) are answered by ten conversations, so getting to the right ten people matters.

## Ground rules

- **Public professional information only.** Use what people publish about their working lives: company bios, professional profiles, conference talks, papers, podcasts, bylined articles, public posts about their field. Do not collect home addresses, personal phone numbers, family details, or anything about health, politics, religion, or other private matters. Do not try to guess or derive private contact details.
- **Contact through professional channels the person has made public**: a work email on a company or lab page, a professional network message, a contact form, a warm introduction.
- **The user sends, not the skill.** Draft messages for review. Never send, schedule, or submit anything without the user approving that specific message.
- **Honest outreach.** Messages say who the user is and what they want. No pretexting, no fake surveys, no implying a customer relationship that does not exist.
- **No confidential information, from current or former employees.** Do not ask anyone for confidential details about a current or past employer, and tell the user to steer away if it is offered. Former employees usually remain bound by confidentiality agreements and trade-secret law after they leave, so "they no longer work there" does not make it fair game. Ask about their own experience and publicly known facts: how buying worked, what customers complained about in public, why they personally found the work hard. Not customer lists, pricing that was never public, roadmaps, source code or financials. For public companies, material non-public information is a securities-law matter, not just etiquette. When the user plans to interview former employees of a direct competitor, flag that a lawyer's view is worth having.
- **No claimed introductions that have not happened.** A draft never says someone suggested, referred or introduced the user unless the user has confirmed that person agreed to it. Listing a mutual connection in `warm_path` identifies a possible route. It is not permission to use the name. A draft that depends on an introduction is marked "send only after <name> has agreed to the intro".
- **Keep it proportionate.** A shortlist of 10 to 30 well-chosen people beats a scraped list of 500. Mass unsolicited email also runs into anti-spam and privacy law (for example CAN-SPAM in the US and GDPR in the EU); flag this if the user wants volume.

## 1. Define who is needed

Tie each persona to an issue-tree question it can answer.

| Persona | What they can tell you |
|---|---|
| Target customers (the buyer and the user, who are often different people) | Pain, current workaround, budget, buying process |
| Former employees of competitors | Their own experience of how the category sells and where customers struggle, within what is public and not confidential (see ground rules) |
| Founders who tried this | What killed it, what they would do differently |
| Domain experts (academics, analysts, long-time operators) | Technical feasibility, where the field is going |
| Channel partners and distributors | How product reaches customers, margins, gatekeepers |
| Investors active in the space | Pattern across many companies, what they would need to see |
| Regulators or compliance specialists | What is allowed, timelines, traps |

## 2. Source candidates

Search for evidence of relevance, not titles alone: speaker lists at the industry's conferences, authors of relevant papers and patents, podcast guests, people quoted in trade press, company team pages, professional association directories, open-source maintainers, authors of detailed reviews or forum answers. The user's own network comes first: second-degree connections convert far better than cold contacts, so ask who they already know.

## 3. Score and rank

Score each candidate 1 to 5 on:

- **Relevance**: do they have direct, recent experience with the exact question?
- **Seniority fit**: close enough to the work to know details, senior enough to know the economics. The most senior person is often the wrong one.
- **Likelihood to respond**: warm path, public openness (writes, speaks, answers questions), not flooded with requests.
- **Information value**: would their answer change the decision?
- **Conflict risk** (subtract): current competitor employees, confidentiality constraints.

Rank by total, then make sure the top of the list covers every persona instead of ten people who would all say the same thing.

## 4. Output

`outreach.csv` with:

```
rank,name,role,organization,persona,why_them,evidence_url,public_contact_channel,warm_path,score,questions_to_ask
```

`why_them` is one specific sentence with a source ("ran procurement for a 40-clinic group until 2025; spoke on vendor consolidation at <event>"). If it cannot be made specific, the person should not be on the list.

Plus:

- **Interview guide per persona**: five to seven open questions about past behavior, not opinions about the future. Ask what they did last time the problem came up, what it cost, what they tried, and what they pay for today. Avoid pitching and avoid "would you buy this", because people are polite and the answers are unreliable.
- **Message drafts**: under 100 words, specific reason for choosing them, a clear small ask (15 to 20 minutes), no attachment, easy to decline. One draft per persona, personalized per person by the `why_them` line.
- **A tracking note**: after each conversation, log what was learned against the issue tree and update the evidence log, marked as interview evidence with the date.

Verify that each person still holds the stated role before listing them. Profiles go stale, and a message that gets the job wrong is ignored.
