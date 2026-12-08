# Ownership, Decision-Making and Governance Practices for Small Startup Teams

Method note: Direct page fetches failed for handbook.gitlab.com, bain.com, atlassian.com and rework.withgoogle.com (those hosts are not on this session's network allowlist). The findings below come from web search results, which quote those primary pages, plus secondary coverage (Fortune, Inc., McKinsey, Buffer's own blog, etc.). Exact wording should be checked against the primary URLs before quoting verbatim.

## 1. DRI (Directly Responsible Individual): what it is and how it works (Apple origin, GitLab usage)

### Takeaway
A DRI is one named person who is ultimately accountable for a project, decision or action item. Apple coined it, and GitLab has made it the backbone of its written decision process. For a small team it is the cheapest ownership tool there is: one name per item, and that person has the authority to decide.

### Cited Findings
- GitLab's handbook says Apple coined the term "directly responsible individual" for the person "ultimately accountable for the success or failure of a specific project, initiative, or activity." — [GitLab Handbook: DRI](https://handbook.gitlab.com/handbook/people-group/directly-responsible-individuals/); same definition traced to Apple by [Simon Willison (Jul 2026)](https://simonwillison.net/2026/jul/12/directly-responsible-individuals)
- At GitLab, each decision has one assigned DRI, "the person who leads the work, including data gathering, and makes the decision." The team is then expected to "disagree, commit, and disagree" (commit to the decision while still voicing disagreement). — [GitLab Handbook: Making Decisions](https://handbook.gitlab.com/handbook/leadership/making-decisions)
- GitLab adapted RACI into "DACI" with the D meaning DRI ("DRI, Accountable, Consulted, Informed"). This is different from Atlassian's DACI, where D means Driver. — [GitLab Handbook: DRI](https://handbook.gitlab.com/handbook/people-group/directly-responsible-individuals/)
- GitLab uses DRIs throughout the company: product management, engineering for large initiatives, the data team's key results, and team decision processes. — [GitLab Engineering DRI for Large-Scale Initiatives](https://handbook.gitlab.com/handbook/engineering/development/growth/engineering_dri); [GitLab Create stage decision-making process](https://handbook.gitlab.com/handbook/engineering/devops/create/decision-making-process/)
- Adam Lashinsky (author of *Inside Apple*) says Apple keeps accountability in project development by naming a DRI. He links this to other features of Apple's culture: it has no general managers, and teams work in a start-up manner inside the larger company. — [Stanford eCorner: Lashinsky, "Directly Responsible Individuals"](https://stvp.stanford.edu/clips/directly-responsible-individuals); [Fortune, "Apple's core: Who does what" (2011)](https://fortune.com/2011/08/25/apples-core-who-does-what/)
- A widely repeated claim says Steve Jobs made sure every action item from a meeting was assigned a DRI. This comes from a secondary source, and no primary Lashinsky passage was found to confirm the exact practice. — [ModelThinkers](https://modelthinkers.com/mental-model/272)
- Commentators stress that a DRI needs both accountability and authority to act, not responsibility alone. — [Faster Than Normal: DRI](https://fasterthannormal.co/mental-models/directly-responsible-individual) (secondary)

### Inferences
- For teams of 2 to 15 people, a DRI column in the task tracker or meeting notes gives most of RACI's value with almost no overhead. Every agenda item, goal or project gets exactly one name.
- A DRI without decision rights turns into a scapegoat. The model only works when the named person can actually make the call.

### Gaps
- The full text of the GitLab handbook page could not be fetched. Specifics such as how GitLab separates DRI duties from managers' duties and its "bias for action" rules come only from search snippets.
- No primary Apple document exists. Apple's practice is known only through journalistic accounts, chiefly Lashinsky.

## 2. RACI / RAPID / DACI decision frameworks: definitions and pros/cons for small teams

### Takeaway
All three frameworks assign roles around a decision. RAPID and DACI both insist on a single decider. RACI is mainly a task-responsibility chart and tends to spread decision rights too thin. For small teams the consensus is to use a light framework, sparingly, and only for high-stakes or cross-functional decisions, paired with a reversible versus irreversible test.

### Cited Findings
**RACI (Responsible, Accountable, Consulted, Informed)**
- McKinsey argues that RACI "often makes things worse": too many stakeholders get a vote or veto, and the lack of clarity leads to "more meetings, more information, and more presentations." Delegated decisions also tend to be escalated to the senior party. — [McKinsey, "The limits of RACI—and a better way to make decisions"](https://www.mckinsey.com/capabilities/people-and-organizational-performance/our-insights/the-organization-blog/the-limits-of-raci-and-a-better-way-to-make-decisions)
- Slack says RACI "might be unnecessary for small teams," that too many C's create approval bottlenecks, and that keeping the chart updated takes time. ClickUp calls a RACI on a single-team project "almost always overhead without benefit," notes that on small projects one person is often both R and A, and points out that a person marked I on 60 tasks gets 60 notifications. (Both are tool vendors.) — [Slack: RACI model explained](https://slack.com/intl/en-gb/blog/productivity/raci-model-explained-definition-benefits-and-how-to-use-it); [ClickUp: RACI Matrix](https://clickup.com/learn/topic/project-management/terms/raci-matrix/)

**RAPID (Bain & Company)**
- RAPID has five roles:
  - **Recommend**: leads the process, gathers the facts and proposes options. Each decision has only one recommender.
  - **Agree**: gives formal sign-off, such as legal or regulatory. Use it sparingly. The recommender and the agreer must work out disagreements together.
  - **Input**: provides data and judgment but cannot veto.
  - **Decide**: one person, which gives "single-point accountability." If a group must decide, it needs a method set in advance for breaking deadlock.
  - **Perform**: executes the decision. Define this role early.
  — [Bain, "RAPID decision making"](https://www.bain.com/insights/rapid-decision-making/); [Bain, "Decisions: who does what"](https://bain.com/insights/decisions-who-does-what); [Mailchimp summary](https://mailchimp.com/resources/rapid-decision-making/)
- Bain says successful adopters start by applying RAPID to high-value or high-frequency decisions, not to everything. — [Bain, "RAPID decision making"](https://www.bain.com/insights/rapid-decision-making/)
- Bain's research links decision effectiveness to financial results. Figures vary by source: about 760 to 800 companies in the *Decide and Deliver* survey, and a later survey of 1,000+ companies (n=1,001, Jan 2013) that found a clear correlation "at a minimum 95% confidence level." The popular phrase "95% correlation" appears to misstate a 95% confidence level. The data was self-reported, and Bain itself flagged a possible "halo effect." — [Bain Brief: Decision Insights (PDF)](https://media.bain.com/Images/BAIN_BRIEF_Decision_Insights_The_five_steps_to_better_decisions.pdf); [Bain, "Decisions matter"](https://bain.com/insights/decisions-matter); [CFO.com, "How well do you decide?"](https://cfo.com/news/how-well-do-you-decide/669022/)

**DACI (Atlassian Team Playbook; originated at Intuit per common accounts)**
- DACI has four roles:
  - **Driver**: gathers stakeholders and information, defines the scope and makes sure a decision is made by the agreed date. The Driver need not influence the outcome.
  - **Approver**: "The one person (yes: one!) who makes the decision." This turns the role from a passive rubber stamp into an active decision-maker.
  - **Contributors**: have expertise, "a voice, but not a vote."
  - **Informed**: are told the outcome, with "no vote, no voice."
  — [Atlassian Team Playbook: DACI](https://www.atlassian.com/team-playbook/plays/daci); [Atlassian Community: 4 tips for better DACIs](https://community.atlassian.com/t5/Confluence-articles/4-Tips-for-better-DACIs-from-a-Confluence-PM/ba-p/2615477)
- Atlassian's practical advice: confirm the A, C and I lists early so you don't add stakeholders late. For decisions that touch other teams, a program or leadership team may be the better Driver or Approver. — [Atlassian Community](https://community.atlassian.com/t5/Confluence-articles/4-Tips-for-better-DACIs-from-a-Confluence-PM/ba-p/2615477)

**Complement: Amazon's reversible versus irreversible decisions**
- Bezos separates Type 1 decisions (irreversible "one-way doors," which deserve slow and careful deliberation) from Type 2 decisions (reversible "two-way doors," which "can use a light-weight process… so what if you're wrong?"). — [Fortune on Bezos shareholder letter (2017)](https://fortune.com/2017/05/11/jeff-bezos-shareholder-letter/); [Inc.](https://www.inc.com/jessica-stillman/heres-how-amazons-jeff-bezos-makes-great-decisions-super-fast.html)
- In his 2016 letter (published April 2017), Bezos wrote that most decisions should be made "with somewhere around 70% of the information you wish you had. If you wait for 90%, in most cases, you're probably being slow." The same letter introduced "disagree and commit" ("I disagree and commit all the time"). Some secondary sources date this to the "2017 letter"; the confusion comes from the letter being published in 2017. — [Inc.](https://www.inc.com/jessica-stillman/heres-how-amazons-jeff-bezos-makes-great-decisions-super-fast.html); [USA Today via PressReader, Apr 14 2017](https://www.pressreader.com/usa/usa-today-us-edition/20170414/281706909549831); [2016 letter copy (SlideShare)](https://www.slideshare.net/slideshow/jeff-bezos-2016-letter-to-amazon-shareholders/74941631)

### Inferences
- **Pros for small teams:** a single decider (D, A or DRI) prevents decisions from stalling by consensus. Writing down C and I prevents surprises and resentment.
- **Cons for small teams:** filling in a full matrix for every task is overhead. In a 5-person team the same person is often R, A and D at once.
- **Practical pattern:** default to a DRI for everyday work. Use a one-page DACI or RAPID only for one-way-door or cross-functional decisions such as pricing, hiring a key role, a major architecture choice or fundraising terms. Apply "disagree and commit" after the decision.
- DACI and RAPID agree with each other in substance. DACI is lighter (4 roles) and has a ready-made Confluence template. RAPID's "Agree" role is useful when legal or compliance sign-off is real.

### Gaps
- No rigorous empirical studies were found that compare RACI, RAPID and DACI in startups. The evidence is practitioner and consultant opinion (Bain and McKinsey sell decision consulting).
- DACI's origin at Intuit is commonly cited but was not confirmed by any source retrieved here.

## 3. OKRs, lighter goal-setting, meeting cadences and written docs

### Takeaway
OKRs come from Andy Grove at Intel and were brought to Google in 1999 by John Doerr. They work for aligning teams, but before product-market fit many investors advise keeping them very light (1 to 3 objectives, short cycles, never tied to performance reviews) or skipping them. Written-memo cultures (Amazon's six-pager, Stripe's documents) and a simple recurring cadence of weekly updates plus retros are the complementary operating system.

### Cited Findings
**OKRs: origin and method**
- Grove taught OKRs (then called "iMBOs") inside Intel. Doerr attended Grove's course in 1975 as an Intel salesperson, and Grove later wrote the method up in *High Output Management* (1983). — [Wikipedia: OKR](https://www.wikipedia.org/wiki/OKR)
- Grove framed it around two questions: "Where do I want to go?" and "How will I know I'm getting there?" — [Wikipedia: OKR](https://www.wikipedia.org/wiki/OKR)
- In fall 1999 Doerr presented OKRs to Larry Page and Sergey Brin, after investing $12.5M, the biggest investment of his career at the time. He told the story in *Measure What Matters* (2018). — [Fortune, "John Doerr OKRs" (2018)](https://fortune.com/2018/04/16/john-doerr-okrs/); [Penguin Random House: Measure What Matters](https://www.penguinrandomhouse.com/books/546304/measure-what-matters-by-john-doerr/)
- Doerr's site argues startups should use OKRs. — [whatmatters.com, "Why Startups Should Use OKRs"](https://www.whatmatters.com/articles/why-startups-should-use-okrs)

**The debate for early teams**
- Andrew Chen (a16z) warns that OKRs can hurt startups before product-market fit, because teams optimize toward goals instead of questioning whether the goals are right. Another view: OKRs are "designed to get 500 people rowing in the same direction," whereas early startups need to find the direction. — [Plum, "You're too early to have OKRs"](https://www.plumhq.com/blog/early-for-okrs)
- Lightweight guidance:
  - 2 to 3 objectives for the whole company.
  - A shared doc instead of software.
  - Shorter 4 to 6 week cycles when assumptions change weekly.
  - Never use OKRs for individual performance reviews, especially at seed stage.
  — [DEV: OKRs without bureaucracy](https://dev.to/sclaydon/how-to-set-okrs-for-a-startup-without-the-bureaucracy-3ei8); [Heavybit: Startup OKR best practices](https://www.heavybit.com/library/article/best-practices-startup-okrs); [Tech Nation: OKRs in early-stage companies](https://growth.technation.io/article/how-to-implement-okrs-in-an-early-stage-company)
- First Round Review calls OKRs a "simple, lightweight way to translate strategy into measurable work." It warns against using them for performance management and against setting too many objectives. — [First Round Review glossary: OKRs](https://review.firstround.com/glossary/okrs-meaning/)

**Written documents**
- In 2004 Bezos banned PowerPoint in senior meetings and replaced presentations with "narratively structured six-page memos." Meetings open with about 30 minutes of silent reading. He also wrote that "the memo is from the whole team." This is described in his 2017 letter (published 2018). — [CNBC, Apr 19 2018](https://www.cnbc.com/2018/04/19/bezos-adds-microsoft-powerpoint-to-victims-of-amazon-mass-extinction.html); [Entrepreneur analysis of Bezos letters](https://www.entrepreneur.com/business-news/i-analyzed-all-48000-words-of-jeff-bezos-amazon/439298); [Quartz](https://qz.com/work/1256645/for-meetings-amazon-makes-its-employees-write-anonymous-six-page-stories-instead-of-powerpoints-or-slides); [a16z podcast on Amazon narratives](https://a16z.com/podcast/amazon-narratives-memos-working-backwards-from-release-more/)
- Stripe prefers narrative memos to slide decks. Patrick Collison is one of the most prolific writers on Stripe's internal blog, and far more people read the internal writing than produce it. — [Slab, "How Stripe built a writing culture"](https://slab.com/blog/stripe-writing-culture); [Pragmatic Engineer: Stripe part 2](https://newsletter.pragmaticengineer.com/p/stripe-part-2?open=false)
- First Round covers Stripe's documentation practices across kickoff docs, retros and Slack channels. — [First Round podcast with Brie Wolfson](https://review.firstround.com/podcast/from-kickoffs-to-retros-and-slack-channels-stripes-documentation-best-practices-with-brie-wolfson/)
- Claire Hughes Johnson (former COO of Stripe, author of *Scaling People*) describes a company "operating system" in three parts:
  - founding documents: operating values, principles and long-term goals;
  - operating cadences: business reviews and regular meetings;
  - written charters that feed business reviews.
  — [Stanford eCorner, "Operating to Win" transcript](https://stvp.stanford.edu/wp-content/uploads/sites/3/2024/09/operating-to-win-transcript.pdf); [Elad Gil fireside transcript](https://blog.eladgil.com/p/transcript-and-video-claire-hughes); [Tom Tunguz notes](https://tomtunguz.com/claire-hughes-johnson-notes/)

**Meeting cadences**
- Atlassian's Retrospective play reviews "what worked, what didn't, and why." The 4Ls variant sorts reflections into Loved, Loathed, Longed for and Learned, run "once a quarter or after project cycles." — [Atlassian: 4Ls Retrospective](https://www.atlassian.com/team-playbook/plays/4-ls-retrospective-technique)
- Atlassian's "Ritual Reset" play audits recurring meetings to keep, improve or remove each one. It suggests replacing standups with asynchronous weekly written updates (the "Weekly Team Updates" play). — [Atlassian: Ritual Reset](https://www.atlassian.com/team-playbook/plays/ritual-reset); [Atlassian Team Playbook](https://www.atlassian.com/team-playbook)

### Inferences
- A practical stack for a 3 to 15 person startup:
  - a short written weekly update, or a 30 to 60 minute weekly sync, organized by goal and DRI;
  - a retro every 2 to 6 weeks or after each project;
  - quarterly (or 6-week) goals with 1 to 3 objectives;
  - a 1 to 2 page written memo for any one-way-door decision.
- Before product-market fit, the "key results" are often learning milestones (experiments run, customer interviews done, retention cohorts) rather than revenue targets.

### Gaps
- The often-quoted Google rule that committed versus aspirational OKRs should hit about 60 to 70% was not confirmed by any source retrieved here.
- There is no strong quantitative evidence that OKRs improve startup outcomes. One Indie Hackers post cites a "study," but it appears to be vendor-sourced and was not verified.
- No primary Stripe source on its writing culture was retrieved; the Stripe evidence is secondary.

## 4. Role clarity tools: scorecards, areas of responsibility, and Holacracy/self-management lessons

### Takeaway
Simple role scorecards (mission, 3 to 8 outcomes, competencies) and named areas of responsibility give role clarity cheaply. Fully formal self-management such as Holacracy has a poor record at Zappos, Medium and Buffer: high attrition, coordination costs, and an eventual return to mentorship and lightweight hierarchy.

### Cited Findings
**Scorecards and role descriptions**
- In Geoff Smart and Randy Street's *Who: The A Method for Hiring*, a role scorecard has three parts:
  - **Mission:** 1 to 5 sentences on why the role exists.
  - **Outcomes:** about 3 to 8 measurable results, ranked by importance and quantified where possible.
  - **Competencies:** about 5 to 8 behavioral traits tied to culture.
  The book defines an "A player" as someone with at least a 90% chance of achieving outcomes only the top 10% of candidates could achieve.
  — [Welcome to the Jungle summary of *Who*](https://www.welcometothejungle.com/en/articles/who-the-a-method-for-hiring-by-geoff-smart-and-randy-street); [Goodreads: Who](https://www.goodreads.com/book/show/4989687) (secondary summaries)

**Holacracy at Zappos**
- After Tony Hsieh's March 2015 memo dropping managers and titles, 210 of 1,503 employees (about 14%) took a buyout of at least three months' pay. After a second round, 260 had left, about 18% of the workforce. — [Fortune, May 2015](https://fortune.com/2015/05/08/zappos-quit-employees/); [CNBC](https://www.cnbc.com/2015/05/11/zappos-employees-not-cool-with-holacracy.html); [Fortune, Jan 2016](https://fortune.com/2016/01/14/zappos-holacracy-losing-employees/)
- Later figures: about 18% to 20% left over roughly 10 months, and Fortune reported 29% turnover over a year, partly because of the buyout. Hsieh expected the transition to take up to five years. — [Fortune longform, "How a radical shift left Zappos reeling"](https://fortune.com/longform/zappos-tony-hsieh-holacracy); [Fortune, Jan 2016](https://fortune.com/2016/01/14/zappos-holacracy-losing-employees/)

**Holacracy at Medium**
- Medium left Holacracy in March 2016, citing a "small but persistent tax" on effectiveness. Andy Doyle wrote that "for larger initiatives, which require coordination across functions, it can be time-consuming and divisive to gain alignment," and that "Holacracy was getting in the way of the work." — [Fortune, Mar 2016](https://fortune.com/2016/03/04/management-changes-at-medium/); [Bloomberg, Justin Fox](https://www.bloomberg.com/view/articles/2016-03-07/holacracy-s-failing-not-everyone-wants-to-be-the-boss)
- Some argue the opposite: Medium failed because it did not fully commit. — [Springest on Medium dropping Holacracy](https://medium.com/@rubzie/medium-drops-holacracy-how-we-deal-with-their-problems-after-3-years-12428b373b5f)

**Self-management at Buffer**
- In 2014 to 2015 Buffer, inspired by Laloux's *Reinventing Organizations*, removed managers, ended 1:1s and mentorship, and sent managers back to day-to-day work. — [Buffer, "24 people, no managers"](https://buffer.com/resources/decision-maker-no-managers-experiment/); [Buffer, early reflections](https://buffer.com/resources/early-reflections-buffers-switch-working-without-managers/)
- Buffer's CEO later called the pursuit of flatness a misreading of self-management and said dropping mentoring for "sink-or-swim" was a mistake. Mentorship and leadership came back, under a "natural hierarchy." — [Fast Company, "What we got wrong about Holacracy"](https://www.fastcompany.com/3050759/what-we-got-wrong-about-holacracy); [Buffer, self-management circle](https://buffer.com/resources/self-management-circle/)

### Inferences
- **The lesson:** small teams benefit from what self-management promotes (explicit roles, distributed decision rights, transparency) but not from heavy formal governance or the removal of mentorship and clear escalation.
- A one-page document listing "areas of responsibility" (each area has one owner, a mission and 3 to 5 outcomes), updated each quarter, gives most of Holacracy's role clarity without its process cost.

### Gaps
- The "areas of responsibility" wording is a general practice. No single authoritative source was retrieved; it is sometimes linked to Apple's DRI culture and to the GitLab handbook.
- No source was found with systematic data on what share of Holacracy adopters abandoned it.

## 5. Advisory boards and mentors for early startups

### Takeaway
An advisory board is informal and non-fiduciary, unlike a board of directors. It is typically 3 to 5 (up to 7) advisors chosen to fill specific knowledge gaps, paid in small equity grants (about 0.1% to 1%, often about 0.25% for a standard advisor at idea stage) that vest with a cliff, and documented with a template such as the Founder Institute's FAST.

### Cited Findings
- **Why and when:** recruit advisors when you have specific knowledge gaps or challenges, and set a clear communication cadence (a monthly call or quarterly meeting). — [Carta: The role of a startup advisor](https://carta.com/learn/startups/founding-team/advisor/)
- **Size:**
  - 3 to 5 advisors for most growth-stage companies, with a charter that sets the mandate and boundaries and gives no decision-making authority — [Diligent: How to run an advisory board meeting](https://www.diligent.com/insights/advisory-board/how-to-run-an-advisory-board-meeting/)
  - 3 to 6 active advisors, since large groups dilute each person's sense of responsibility — [Inc.](https://www.inc.com/jeremy-goldman/how-to-build-the-best-advisory-board-for-your-tech.html)
  - a typical range of 3 to 7 — [SitePoint](https://www.sitepoint.com/how-to-build-a-startup-advisory-board/)
- **Composition:** choose advisors with varied experience and skills, as when building a founding team. — [HubSpot for Startups](https://www.hubspot.com/startups/startup-advisory-board)
- **Cadence:** quarterly meetings are a common baseline, with ad hoc contact in between. Some founders prefer meeting advisors one-to-one rather than as a group. — [Diligent](https://www.diligent.com/insights/advisory-board/how-to-run-an-advisory-board-meeting/); [Technical.ly](https://technical.ly/entrepreneurship/how-to-build-startup-advisory-board/)
- **Equity and paperwork:** The Founder Institute's FAST (Founder/Advisor Standard Template) covers services, the share amount and type, vesting (including a 3-month cliff) and termination. Version 2 (Aug 2020) suggested 0.25% for a "standard" advisor (monthly meetings) at idea stage, 0.20% at startup stage and 0.15% at growth stage. More involved advisor tiers get more. — [Founder Institute FAST](https://fi.co/fast); [FI insight on FAST](https://fi.co/insight/the-founder-institute-s-standard-advisor-agreement-for-startups-fast); [Eqvista](https://eqvista.com/fast-agreement-everything-you-need-to-know/)
- Typical advisor grants are about 0.1% to 1% of fully diluted shares, usually from the option pool. — [Holloway: Typical startup advisor equity levels](https://holloway.com/g/equity-compensation/sections/typical-startup-advisor-equity-levels)

### Inferences
- Good practice for a small startup:
  - Pick 3 to 5 advisors for named gaps, for example go-to-market in the target region, regulatory, technical architecture or fundraising.
  - Give each a written one-paragraph mandate and a time expectation.
  - Grant equity that vests monthly over 1 to 2 years with a cliff.
  - Review the relationship every quarter.
- Keep advisors separate from the governance board. Advisors have no decision rights, so the DRI and founders still own decisions.

### Gaps
- No rigorous studies on whether advisory boards improve startup outcomes were retrieved; the evidence is practitioner guidance.
- The current FAST version 3 (updated 2026) percentages were not visible in search results.

## 6. Team culture factors linked to success (Project Aristotle, psychological safety)

### Takeaway
Google's Project Aristotle (about 180 teams) found that how a team works together matters more than who is on it. Psychological safety was by far the most important of five dynamics, followed by dependability, structure and clarity, meaning, and impact. This builds on Amy Edmondson's 1999 research.

### Cited Findings
- Google studied 180 teams: 115 engineering project teams and 65 sales pods, ranging from 3 to 50 members with a median of 9. — [Inc., "Google spent 2 years studying 180 teams"](https://www.inc.com/michael-schneider/google-thought-they-knew-how-to-create-the-perfect.html); [Google re:Work guide](https://rework.withgoogle.com/en/guides/understanding-team-effectiveness)
- The five dynamics, in order of importance:
  1. **Psychological safety:** "far and away the most important… the underpinning of the other four." Members feel safe admitting mistakes, asking questions and offering ideas.
  2. **Dependability:** members reliably complete quality work on time.
  3. **Structure and clarity:** clear roles, plans and goals.
  4. **Meaning**
  5. **Impact**
  — [Google re:Work](https://rework.withgoogle.com/en/guides/understanding-team-effectiveness); [Think with Google: five dynamics](https://business.google.com/us/think/future-of-marketing/five-dynamics-effective-team/)
- "Who is on a team matters less than how the team members interact, structure their work, and view their contributions." — [Think with Google](https://business.google.com/us/think/future-of-marketing/five-dynamics-effective-team/); [WEF](https://weforum.org/agenda/2015/12/googles-surprising-discovery-about-effective-teams)
- Google sales teams with the highest psychological safety beat their revenue targets by 17%, and those with the lowest missed by 19%. — [Think with Google](https://business.google.com/us/think/future-of-marketing/five-dynamics-effective-team/) (as reported in search summary)
- Edmondson (1999, *Administrative Science Quarterly* 44(2)) defined team psychological safety as "a shared belief held by members of a team that the team is safe for interpersonal risk taking." In a study of 51 manufacturing teams, it predicted learning behavior, and learning behavior mediated its effect on performance. — [Edmondson 1999 (MIT-hosted PDF)](https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Group_Performance/Edmondson%20Psychological%20safety.pdf); [SAGE DOI](https://journals.sagepub.com/doi/10.2307/2666999)
- Sources disagree on timing: one says the study launched in 2012 and ran 2 years; Google published results around 2015 to 2016. — [Inc.](https://www.inc.com/michael-schneider/google-thought-they-knew-how-to-create-the-perfect.html)

### Inferences
- The governance tools in sections 1 to 5 map onto Aristotle's factors:
  - **Dependability and structure/clarity:** DRIs, scorecards and goals.
  - **Psychological safety:** retros, written docs that invite comment, and "disagree and commit."
  - **Meaning and impact:** clear OKRs tied to mission.
- For small teams, founders model psychological safety by admitting their own mistakes in retros and by separating idea critique from personal evaluation.

### Gaps
- Project Aristotle's underlying data and methodology were never fully published, so the findings rest on Google's own summaries.
- The 17% / -19% sales figure came via a search summary of Google's page and could not be verified directly.
