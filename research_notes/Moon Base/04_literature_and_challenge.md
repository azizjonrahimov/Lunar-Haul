# 04. Literature survey and the NASA Moon Base Challenge rules

Research note for LunarHaul (P1 logistics marketplace, P2 "Lunar ATC", P3 Lunar Rover Interaction Protocol).
All pages and papers were opened on 2026-12-04. Every number below carries its source beside it. Text inside quotation marks or in quoted blocks is copied exactly from the source. Where I read only an abstract, the entry says "abstract only". Nothing here is taken from memory.

Naming: NASA renamed its lunar surface plan "Moon Base" on 24 March 2026 (the challenge's research guide gives the date: "NASA announced the Moon Base at its Ignition event on March 24th, 2026, so any documents from 2020–2025 may use the earlier concept name “Artemis Base Camp.”"). Papers from before that date say "Artemis Base Camp", "lunar outpost" or "lunar base"; I searched for all of these.

Contents

1. The research method, as a checklist for our own papers
2. The challenge: categories, dates, eligibility, deliverables, formatting, scoring, AI disclosure
3. The six topic pages
4. Literature by topic
5. Novelty check of seven candidate ideas
6. What this means for LunarHaul
7. Source list
8. What was blocked or not found

---

## 1. The research method, as a checklist

Source: "How to Conduct Scholarly Research", subtitled "A field guide for building evidence-based Moon Base concepts", https://moonbasechallenge.org/how-to-conduct-scholarly-research/ (no date on the page).

### 1.1 What the page says (exact wording)

Opening statement: "Strong entries to the Moon Base Challenge are grounded in data, constraints, and credible sources. Use this guide before you start designing, and return to it as you write."

Primary and secondary sources: "Primary sources are original data, technical reports, and mission documents. Secondary sources, such as news articles, blogs, and summaries, can help you to find primary sources. Always cite the primary source."

The eight steps:

| Step | Exact text |
|---|---|
| 01 | "Define a focused question. Narrow “Moon base power” to a testable question, such as how much storage a habitat would require to survive a 14-day night." |
| 02 | "Start research with authoritative primary sources: the NASA Moon Base site, Moon to Mars white papers, the NASA Technical Reports Server (NTRS), and TechPort." |
| 03 | "Expand your search to include peer-reviewed literature through Google Scholar, NASA ADS, IEEE Xplore, and your college or university library’s databases." |
| 04 | "Evaluate each source for currency, relevance, authority, accuracy, and purpose (The CRAAP Test). NASA announced the Moon Base at its Ignition event on March 24th, 2026, so any documents from 2020–2025 may use the earlier concept name “Artemis Base Camp.”" |
| 05 | "Read your sources strategically: review the abstract first, then look over figures and tables, read the conclusions, then return to the methods." |
| 06 | "Track notes and citations as you go with a free reference manager such as Zotero." |
| 07 | "Show where your numbers came from. State any assumptions, specified units, and calculations or equations while citing where each figure came from." |
| 08 | "Cite consistently. Pick one style (APA or IEEE) and include NASA document IDs such as NTRS numbers." |

"By the numbers" (the page's own design constraints for research):

| Number | Exact text |
|---|---|
| 5 | "Tests for every source: currency, relevance, authority, accuracy, and purpose" |
| 2021+ | "Prioritize NASA sources from the past five years" |
| 1 | "Citation style used consistently from start to finish" |
| 0 | "Uncited numbers or facts in your final submission" |

AI-use note: "Treat AI output as a lead, not as a credible source. Verify every claim against a primary source, and follow the Moon Base Challenge rules on AI usage disclosure."

Search tip: "site:nasa.gov “lunar night” energy storagefiletype:pdf “Moon to Mars” white paper" and "Use quotation marks for exact phrases, and filter NTRS results by date." (The first string is run together on the page; it is two example queries.)

The page's "Start here" links: NASA Moon Base (https://www.nasa.gov/moonbase/), Moon to Mars Architecture White Papers (https://www.nasa.gov/moontomarsarchitecture/white-papers/), NASA Technical Reports Server (https://ntrs.nasa.gov/), NASA TechPort (https://techport.nasa.gov/), Google Scholar (https://scholar.google.com/), Zotero (https://www.zotero.org/).

Oddity: the "Questions to explore" box on this page repeats the four Astronaut Safety questions word for word ("How quickly can crew reach shelter during a solar particle event? ..."). It looks like a copy error on the site, not research guidance.

The page names the five CRAAP tests but does not define them. The questions in the checklist below are our own working definitions.

### 1.2 Checklist we will apply to each LunarHaul paper

- [ ] Step 01. The paper states one focused, testable question in its first paragraph (with units).
- [ ] Step 02. Each design number is traced first to a NASA primary source (Moon Base site, Moon to Mars white paper, NTRS record, TechPort record). NTRS numbers are written out.
- [ ] Step 03. Each claim of novelty is checked against peer-reviewed literature (this note, section 5) and the check is cited.
- [ ] Step 04. Every source passes five tests, recorded in the reference manager:
  - Currency: is it 2021 or later for NASA sources (the page's "2021+" rule)? If older, is it used only for history or for a measurement that has not been repeated?
  - Relevance: does it address the Moon (not Mars or Earth orbit) and the south-pole setting?
  - Authority: who wrote it, and is it peer reviewed, an agency report, or a preprint? Preprints and theses are labelled as such.
  - Accuracy: does it give data, method and uncertainty, and does a second source agree?
  - Purpose: is it a measurement, a design study, a press release or advocacy? Press releases are used only to find the primary source.
- [ ] Step 05. Reading order followed: abstract, figures and tables, conclusions, then methods. If only the abstract was read, the citation says so.
- [ ] Step 06. All sources are in one Zotero library with the date opened.
- [ ] Step 07. Every number has its source beside it, with units, assumptions and the equation used. Count of uncited numbers or facts: 0.
- [ ] Step 08. One citation style throughout (APA or IEEE), with NASA document IDs.
- [ ] Old names handled: searches and citations cover "Artemis Base Camp", "lunar outpost" and "lunar base" for 2020 to 2025 documents.
- [ ] AI use: each AI-assisted part is listed with a short description of how AI was used (rule 8.6, section 2.8 below), and every AI-supplied claim has been verified against a primary source.

---

## 2. The challenge

Sources: https://moonbasechallenge.org/rules/ (page title "Rules &Eligibility"), /timeline/, /phases/, /prizes/ (no dates on the pages). The challenge is "administered by the Institute of Competition Sciences on behalf of NASA" (rules, section 03).

### 2.1 Goals and exclusions (section 02, exact text)

> NASA is seeking a new generation of concepts to help advance the agency’s Moon Base Technologies from high school and post-secondary students. Solutions should be targeted for technologies that enable construction and long-term operation of a Moon Base. Designs should address one of the six challenge categories addressing power generation and storage, habitat construction using lunar materials, life‑support systems, surface mobility, communication networks, and astronaut safety.Proposed solutions should consider all environmental and mission design parameters. They should be lightweight, energy‑efficient, compact in volume, and capable of operating in extreme lunar conditions—including vacuum, high radiation, abrasive dust, micrometeorite exposure, and temperature swings from +120°C to –170°C—with minimal crew time and high reliability.Solutions must accommodate the Moon’s two‑week light/dark cycles; function in low gravity; avoid reliance on Earth‑based resupply; operate with limited power; and withstand environmental hazards such as dust infiltration and radiation. Designs should also consider limited mass and volume allowances typical of lunar transport systems and adhere to safety requirements that prohibit hazardous chemicals, pressurized vessels, or systems requiring complex crew operations. Excluded approaches include concepts that depend on constant Earth communication, large terrestrial infrastructure, continuous human supervision, or materials that cannot be produced, transported, or maintained on the lunar surface should be excluded. Solutions requiring Earth‑like atmospheric conditions or those not suited for autonomous or robotic operation are also out of scope.

### 2.2 Categories (section 06, exact text)

> The NASA Moon Base Challenge is a multi-phase innovation competition designed to engage students in technical career development and workforce skill building through the design of innovative concepts to support NASA’s Moon Base. Participants explore career pathways in the space industry while developing novel technical solutions to support the construction and long term operation of a sustained lunar presence.
>
> 6.1. Divisions – The competition features three distinct student divisions evaluated independently to ensure fair competition and alignment with academic background – the High School Division, the Two-Year Institution Division, and the Four-Year Institution Division.
>
> 6.2. Categories – Teams choose one of six technical categories in which to develop their technical concept submission. Each category is judged independently for awards:
>
> 6.2.1. Power Generation and Storage: Solutions focusing on reliable energy production, power distribution, and high density energy storage capable of supporting continuous lunar base operations through the two week lunar night.
>
> 6.2.2. Construction Using Lunar Materials: Concepts utilizing lunar regolith, local resources, or additive manufacturing methods to build, assemble, and maintain structures and protective enclosures on the lunar surface.
>
> 6.2.3. Life-Support Systems: Closed loop environmental control and life support systems (ECLSS) that supply oxygen, process water, regulate atmosphere, manage waste, and maintain stable living conditions for astronauts.
>
> 6.2.4. Surface Mobility: Innovative surface rovers, autonomous transport vehicles, extravehicular utility platforms, and robotic systems designed to traverse extreme lunar terrain and perform surface operations.
>
> 6.2.5. Communication Networks: Robust surface to surface and surface to orbit communication networks, data relay architecture, and high reliability electronic systems engineered for extreme lunar thermal and radiation environments.
>
> 6.2.6. Astronaut Safety: Shielding mechanisms, dust mitigation technologies, micrometeorite protection systems, personal safety gear, medical technologies, and emergency protocols engineered to safeguard human crew members during long duration lunar missions.

### 2.3 Timeline (section 07 of the rules; the /timeline/ page gives the same dates)

The rules add: "Note: All dates are subject to change at the discretion of NASA and/or the Challenge Administrator. Additional program details, submission instructions, and event information will be communicated through official NCAS communication channels."

| Item | Date | Description (rules page) |
|---|---|---|
| Registration Open | November 7, 2026 | "Official challenge launch and NASA STEM Gateway application window opens." |
| Opening Symposium | Dec 3, 2026 | "Virtual event introducing technical categories, featuring subject matter experts, and opening submission portals on the management system." |
| Office Hours Webinar 1 | January 14, 2027 | "Live Q&A session providing technical support, submission guidance, and category clarifications for registered student teams." |
| STEM Gateway Application Closes | January 25, 2027 | "Deadline for student team members to submit applications through the NASA STEM Gateway system. Team Members MUST submit an application on NASA STEM Gateway to be eligible for prizes." |
| Office Hours Webinar 2 | February 11, 2027 | "Mid-point support session offering Q&A opportunities ahead of the initial submission deadline." |
| Project Phase Submission Deadline | February 22, 2027 | "Final deadline for project phase submissions." |
| Finalist Announcement Webinar | March 11, 2027 | "Webinar announcing selected finalist teams moving forward to the final phase across all categories and divisions." |
| Final Phase Kickoff Webinar | March 15, 2027 | "Orientation session for finalist teams outlining submission guidelines and expectations." |
| Final Phase Submission Deadline | April 19, 2027 | "Deadline for finalist submissions for evaluation by the judging panel." |
| Closing Symposium & Award Announcement | May 6, 2027 | "Closing event featuring industry speakers and official announcements of Grand Prize and Runner Up award winners." |

As of today (4 Dec 2026) registration is open and the Opening Symposium was yesterday. The two hard dates for us are 25 January 2027 (STEM Gateway application closes; rule 4.3.6 says teams may change members only until then) and 22 February 2027 (Concept Overview Paper).

### 2.4 Definitions: team, coach, divisions (section 03, exact text)

> Team: A team is a group of two to five (2-5) eligible student members. Every team must be supported by one designated Team Coach who is not a team member.
>
> Team Member: any eligible student who is a registered participant on a team. To be an official Team Member, the individual must be officially registered in the NASA STEM Gateway system and must include all required Team Member documentation.
>
> Team Coach: An adult point of contact (age 18 or older) holding a formal role at the team’s Lead Affiliated Organization who provides guidance, supports team logistics, and serves as the primary liaison for administrative communications and prize disbursement.
>
> Team Lead: A designated student team member selected by the Team to act as the primary student point of contact for administrative coordination, submit required challenge deliverables through the official competition portal, and manage routine communications with challenge administrators.
>
> Division: The Moon Base Challenge includes three distinct, separately judged divisions:
>
> High School Division: Includes any Team consisting only of Team Members who are enrolled in grades 9-12 (or home school equivalent), are between 13 and 18 years old at the time challenge registration opens, and have not yet graduated from high school.
>
> Two-Year Institution Division: Includes Teams consisting of undergraduate students enrolled full-time or part-time at a fully accredited, U.S.-based, two-year Historically Black College and University (HBCU), Tribal College and University (TCU), community college, technical college, or other post-secondary institution that awards only associate degrees and certificates, or awards associate degrees, certificates, and bachelor’s degrees where less than 50 percent of the credentials awarded in the prior school year were bachelor’s degrees.
>
> Four-Year Institution Division: Includes Teams consisting of undergraduate students enrolled full-time or part-time at a fully accredited U.S.-based, four-year HBCU, TCU, college, university, or other post-secondary institution where more than 50 percent of the credentials awarded in the prior school year were bachelor’s degrees.
>
> (Note: Teams will be entered into the division of their highest-academic-level or oldest Team Member, subject to the dual-enrollment rules in Section 4.4.4.)
>
> Category: The Moon Base Challenge includes six distinct technical categories that are evaluated independently for awards: power generation and storage, habitat construction using lunar materials, life-support systems, surface mobility, communication networks, and astronaut safety.
>
> Challenge Administrator: The Moon Base Challenge is administered by the Institute of Competition Sciences on behalf of NASA.

### 2.5 Eligibility (section 04, exact text, complete)

> 4.1. Eligible Affiliated Organizations: Teams must be officially connected with an eligible U.S.-based organization.
>
> 4.1.1. High School Division Organizations: the Affiliated Organization must be a U.S.-based, formal or informal educational organization serving secondary school students in grades 9-12 (e.g. accredited U.S. public, private, charter, or magnet high schools; Career and Technical Education (CTE) centers; home school co-ops or associations; 4-H, FFA groups, and other out-of-school time, non-profit educational organizations).
>
> 4.1.2. Two-Year Institution Division Organizations: The Affiliated Organization must be a fully accredited, U.S.-based, two-year HBCU, TCU, community college, technical college, or other post-secondary institution that awards only associate degrees and certificates, or awards associate degrees, certificates, and bachelor’s degrees where less than 50 percent of the credentials awarded in the prior school year were bachelor’s degrees.
>
> 4.1.3. Four-Year Institution Division Organizations: The Affiliated Organization must be a fully accredited, U.S.-based, four-year HBCU, TCU, college, university, or other post-secondary institution where more than 50 percent of the credentials awarded in the prior school year were bachelor’s degrees.
>
> 4.1.4. Multiple Submissions: Affiliated Organizations are permitted to support multiple teams and submit entries in multiple categories.
>
> 4.1.5. Cross-Organization Teaming: Team members on a single team may be from multiple Eligible Affiliated Organizations, provided that every student participant independently meets the enrollment and eligibility criteria. Multi-institutional teams must designate a Lead Affiliated Organization, which must correspond to the primary institution or organization with which the team’s designated Team Coach is affiliated.
>
> 4.2. Team Coach Requirements
>
> 4.2.1. Each team must be supported by one Team Coach. A Team Coach may support multiple teams and must:
>
> 4.2.1.1. Be 18 years of age or older at the time of team registration.
>
> 4.2.1.2. Be a U.S. citizen, lawful permanent resident, or foreign national residing in the United States.
>
> 4.2.1.3. Hold a formal role at the team’s designated Lead Affiliated Organization (such as a teacher, faculty member, school administrator, CTE instructor, home school instructor, or officially recognized club leader/advisor). Additional outside mentors or technical advisors are permitted to support the team but are not required.
>
> 4.2.1.4. Not be a student participant or team member on any competing team.
>
> 4.2.1.5. Provide ongoing guidance and administrative support as a team point of contact, while having the option to designate a student Team Lead to submit deliverables and handle routine communications with challenge administrators.
>
> 4.2.1.6. While Coaches provide overarching guidance, facilitate access to resources, and support team development, all design concepts, technical analysis, visual assets, and written report content must be the original work of the student team members.
>
> 4.3. Team Composition
>
> 4.3.1. Teams must consist of 2-5 student members, not including the Adult Coach.
>
> 4.3.2. All team members must be enrolled in an eligible U.S.-based institution (high school, accredited two-year institution, or accredited four-year institution).
>
> 4.3.3. High school students may represent any active learning environment, including formal secondary schools, career and technical programs, or home schools, provided they are actively enrolled with a formal or informal educational organization.
>
> 4.3.4. Teams may include any combination of full-time or part-time students.
>
> 4.3.5. Students may only participate on one team.
>
> 4.3.6. Teams may add or remove team members up until the STEM Gateway application closes.
>
> 4.4. Individual Eligibility
>
> 4.4.1. High School Division – To be eligible for the High School Division, all student Team Members must:
>
> 4.4.1.1. Be between 13 and 18 years old at the time Challenge registration opens.
>
> 4.4.1.2. Be actively enrolled in a U.S. high school, Career and Technical Education (CTE) program, home school program, or other formal or informal secondary educational organization.
>
> 4.4.1.3. Be enrolled in at least the 9th grade (or high school equivalent) and have not yet graduated from high school.
>
> 4.4.1.4. Be a U.S. citizen, lawful permanent resident, or foreign national meeting the foreign citizen criteria below.
>
> 4.4.2. Two-Year Institution Division – To be eligible for the Two-Year Institution Division, students must:
>
> 4.4.2.1. Be 16 years of age or older at the time of team registration.
>
> 4.4.2.2. Be enrolled full-time or part-time as an undergraduate student at a fully accredited U.S.-based, two-year HBCU, TCU, community college, or other accredited educational institution that either awards only associate degrees and certificates or awards associate degrees, certificates, and bachelor’s degrees, where less than 50 percent of the credentials awarded in the prior school year were bachelor’s degrees.
>
> 4.4.2.3. Be a U.S. citizen, lawful permanent resident, or foreign national meeting the foreign citizen criteria below.
>
> 4.4.3. Four-Year Institution Division – To be eligible for the Four-Year Institution Division, students must:
>
> 4.4.3.1. Be 16 years of age or older at the time of team registration.
>
> 4.4.3.2. Be enrolled full-time or part-time as an undergraduate student at a fully accredited U.S.-based, four-year HBCU, TCU, or other university where more than 50 percent of the credentials awarded in the prior school year were bachelor’s degrees.
>
> 4.4.3.3. Be a U.S. citizen, lawful permanent resident, or foreign national meeting the foreign citizen criteria below.
>
> 4.4.4. Dual Enrollment Placement Rules
>
> 4.4.4.1. High school students who are dual-enrolled in college or taking college courses will compete in the High School Division, provided they are actively enrolled in high school (grades 9-12) and have not yet graduated from high school.
>
> 4.4.4.2. Two-year institution students who are dual-enrolled or taking classes at a four-year institution will compete in the Two-Year Institution Division, provided they are actively enrolled in a two-year institution and have not yet completed an associate degree.
>
> 4.4.5. Foreign citizen participation. Foreign citizens may participate only if they are full-time students at an otherwise eligible U.S.-based high school, two-year institution, or four-year institution and are physically residing in the United States for the duration of the Challenge. International students who are not enrolled at an eligible U.S.-based institution are NOT eligible to participate.
>
> 4.4.6. Participation of U.S. government employees. U.S. government employees (including Pathways and other interns) may participate only if:
>
> 4.4.6.1. They are not acting within the scope of their employment; and
>
> 4.4.6.2. They do not use government facilities, access, personnel, knowledge, or other resources obtained through their position – except for resources made available to all participants equally.
>
> 4.4.6.3. Their participation is permitted by their agency’s rules and regulations and they have obtained any required authorization prior to participation. U.S. government employees are responsible for ensuring their own approvals.
>
> 4.4.7. Failure to meet any of these conditions may result in disqualification of the individual or their Institution.
>
> 4.4.8. Ineligible Persons or Entities
>
> 4.4.8.1. Middle School Students: Students enrolled in middle school or below (8th grade or lower) are not eligible to participate in any division, even if they meet the age requirements.
>
> 4.4.8.2. Graduate Students: Students enrolled in graduate-level degree programs (e.g., Master’s, Ph.D., or professional doctoral programs) are not eligible to participate in any division.
>
> 4.4.8.3. Non-U.S. Enrolled International Students: International students attending institutions located outside of the United States, or who are not actively enrolled in an eligible U.S.-based institution, are not eligible to participate.
>
> 4.4.8.4. Federal entities or federal employees acting within the scope of employment are not eligible to win an award.
>
> 4.4.8.5. Employees of the Institute of Competition Sciences (ICS), their subsidiaries, affiliates, and immediate family members (spouse, parent, child, sibling and their respective spouses, regardless of residence) or persons living in the same household are not eligible.
>
> 4.5. No Use of Government Funds
>
> 4.5.1. If a Team Member is a government contractor or employed by one:
>
> 4.5.1.1. Their participation may be restricted.
>
> 4.5.1.2. If they or their employer are receiving government funding for similar projects, they are not eligible for an award under this competition.
>
> 4.5.2. The U.S. government may have intellectual property rights in any solution developed under a government contract, grant, or cooperative agreement.
>
> 4.6. Registration and Compliance
>
> 4.6.1. All team members must register and comply with all requirements outlined in the competition rules.
>
> 4.7. Proof of EligibilityEach team must submit:
>
> 4.7.1. Team Coach letter confirming their commitment to supporting the team.
>
> 4.7.2. Proof of enrollment for each team member, using one of the following:
>
> 4.7.2.1. Official or unofficial transcript showing active enrollment status.
>
> 4.7.2.2. Letter from the registrar confirming enrollment.
>
> 4.7.2.3. Letter from Team Coach confirming enrollment.“`

(The stray characters “` at the end of 4.7.2.3 are on the page.)

Plain summary of who may enter. A team is 2 to 5 students plus one adult coach who holds a formal role at the team's lead U.S.-based organisation. Every student must be enrolled at an eligible U.S.-based high school, two-year institution or four-year institution (undergraduate). Graduate students are not eligible (4.4.8.2). Students enrolled at institutions outside the United States are not eligible (4.4.8.3); foreign citizens may take part only as full-time students at an eligible U.S.-based institution while living in the United States (4.4.5). A student may be on one team only (4.3.5); one organisation may field several teams in several categories (4.1.4). LunarHaul can enter only through team members and a coach who meet these conditions.

### 2.6 Submission requirements (section 08, exact text)

> 8.1. All submissions must be the work of the student team members.
>
> 8.2. A team’s coach or other adult mentors may provide guidance to the team; however, they may not make excessive contributions to the project submissions. The coach may provide logistical support in recording videos, capturing data, and completing activities, but the structure, content, and information included in the submission must be the work of the students.
>
> 8.3. Submissions may not plagiarize material; all facts, figures, charts, or other information used must be cited.
>
> 8.4. All submission materials shall be submitted electronically through the Institute of Competition Sciences’ (ICS) online platform.
>
> 8.5. Submissions must be uploaded by the submission deadline noted on the Challenge website. No late submissions will be allowed.
>
> 8.6. Use and Disclosure of Artificial Intelligence. Artificial Intelligence (AI) is permitted in this challenge. Teams may use AI to develop their solutions and prepare their submissions. However, if a team uses AI tools or models (such as ChatGPT, Copilot, or others) to help create any part of their submission or solution (e.g., text, images, analysis, code, or design), they must clearly state that use and briefly describe how the AI was used. In addition, teams are strongly encouraged to carefully review any AI-generated text or graphics to ensure accuracy, credibility, and alignment with the high technical standards of this challenge.

### 2.7 Deliverables (section 09, exact text, complete)

> All deliverables must be submitted by the deadlines listed in the timeline. Submissions that do not meet the formatting and/or content requirements may be disqualified. More detail on the formatting guidelines is included in the Formatting and Submission Guidelines section of these Rules. Deliverables must be submitted through the official submission portal as outlined in the Registration and Submission section below. Videos must be hosted on a public YouTube or other video streaming platform that is accessible without login or account creation.The Moon Base Challenge emphasizes accessible problem-solving, multidisciplinary teamwork, and the practical application of workplace competencies. Deliverables are structured to reflect authentic industry deliverables – such as trade studies, concept proposals, and stakeholder briefings – allowing participants across technical, vocational, and various academic tracks to build career-relevant skills without requiring prior specialized engineering or technical experience.
>
> 9.1. Project Phase DeliverablesAll registered teams must submit a Concept Overview Paper (5 to 7 pages in length, excluding cover page and references) through the official online learning management system. This deliverable introduces the team’s core concept, mirroring the foundational trade studies and preliminary concept proposals standard in aerospace and technical industries.The paper must include the following sections:
>
> 9.1.1. Executive Summary & Category Selection: A brief summary introducing the team’s concept and identifying one of the six competition categories. Teams must explain how their concept aligns with NASA’s broader goal of establishing a sustained lunar base to prepare for future deep space exploration.(Workforce Skill Alignment: Mission Alignment & Executive Summarization)
>
> 9.1.2. Background of the Problem: A description of the targeted challenge, explaining why this problem is critical to long-term lunar operations and how it addresses current technological barriers facing NASA’s Artemis missions.(Workforce Skill Alignment: Problem Framing & Technical Research)
>
> 9.1.3. Proposed Solution: A clear explanation of the proposed solution and its core functionality. Teams must articulate how their design addresses specific lunar infrastructure needs (e.g., power, habitats, mobility, ECLSS, communications, or astronaut safety) and why it offers a superior alternative to existing approaches.(Workforce Skill Alignment: Solution Design & Technical Writing)
>
> 9.1.4. Solution Viability: An evaluation demonstrating how the proposed design satisfies critical NASA lunar operational constraints:
>
> 9.1.4.1. Operates with minimal mass, compact volume, and low power consumption.
>
> 9.1.4.2. Functions in low gravity and withstands extreme lunar environmental hazards (vacuum, radiation, micrometeorites, abrasive dust, and temperature swings from +120℃ to -170℃).
>
> 9.1.4.3. Accommodates two-week light/dark cycles and minimizes reliance on Earth resupply or complex crew maintenance. (Workforce Skill Alignment: Feasibility Assessment & Risk Identification)
>
> 9.1.5. System Operations: Teams must explain the specific design choices that optimize its functionality under the environmental and mission constraints for long-duration lunar operations (e.g. not relying on constant Earth communications, continuous human supervision, large terrestrial infrastructure, or Earth-supplied consumables). Teams should highlight how their solution utilizes innovative technologies and resources such as autonomous workflows, robotics, or in-situ resources. Teams should describe how their solution fits within lunar environmental and long-duration surface mission parameters and demonstrate that their solution is not out-of-scope for NASA’s Moon Base.(Workforce Skill Alignment: Engineering Trade Studies & Systems Autonomy Analysis)
>
> 9.1.6. Visual Aid Page: At least one dedicated page featuring visual assets that explain the system architecture, component layout, or operational process. Teams may select any accessible format, including labeled hand-drawn or digital schematics, sequential process flowcharts, operational storyboards, graphic designs, or photos/links of scale models.(Workforce Skill Alignment: Technical Illustration and Graphic Communication)
>
> 9.2. Final Phase DeliverablesTeams selected as finalists will expand upon their initial proposals to produce a Finalist Pitch Video and an accompanying Presentation Slide Deck. These deliverables are structured as a professional pitch, simulating a real-world executive briefing where team members present their technical concept directly to NASA leaders, industry partners, and key stakeholders.
>
> 9.2.1. Recorded Video Pitch (Up to 10 Minutes): Finalist teams must submit a pre-recorded, publicly accessible video link (hosted on YouTube or a similar publicly accessible platform) presenting their completed concept. The presentation must follow standard professional briefing structures:
>
> 9.2.1.1. Project Overview & Need: An introduction of the team, selected technical category, and the specific lunar challenge being addressed. Teams must clearly summarize why this problem matters to NASA’s Artemis missions, outline the core objectives of their project, and explain how their concept supports long-term Moon Base operations.(Workforce Skill Alignment: Executive Summarization)
>
> 9.2.1.2. Solution & Visual Walkthrough: A clear explanation and visual presentation showing how the proposed solution functions. Presenters walk viewers through their concept using accessible visual aids of their choice. Teams may use simple hand-drawn diagrams, posterboard schematics, digital slides, process flowcharts, or low-cost physical mock-ups (such as cardboard, foam, or household materials) to show the main parts and explain how the system operates. Advanced CAD software or physical prototypes are allowed but strictly optional and not required.(Workforce Skill Alignment: Technical Product Demonstration)
>
> 9.2.1.3. Real-World Implementation & Constraints: An explanation mapping the concept to real-world aerospace capabilities and NASA launch constraints. Teams must describe how their design handles strict lunar constraints (such as minimal mass, compact volume, low power usage, vacuum, radiation, and extreme thermal swings) and outline practical steps for how the system could be manufactured, transported, and deployed on the lunar surface.(Workforce Skill Alignment: Operations and Deployment Planning)
>
> 9.2.1.4. Impact & Risk Mitigation: An evaluation analyzing both the operational benefits and potential risks of deploying the system on the Moon Base. Teams must identify potential failure points, safety hazards, or environmental risks (such as dust infiltration or power loss), and detail specific design revisions or engineering tweaks made to solve these hazards while avoiding prohibited off-limit dependencies.(Workforce Skill Alignment: Systems Impact Analysis & Continuous Improvement)
>
> 9.2.1.5. Career Development & Skill Acquisition: A summary describing a technical, software, analytical, or professional skill used by team members during project execution (e.g., computer-aided design, technical drafting, data analysis, or project management), detailing how the skill contributed to project completion.(Workforce Skill Alignment: Professional Development and Self-Directed Capability Building)
>
> 9.2.2. Presentation Slide Deck (Up to 15 slides): Finalist teams must upload their presentation slides in PDF format. The deck that acts as a visual companion to the pitch and should align with the video structure, adhere to video guidelines, and include any revised schematics, data charts, or updated prototype documentation generated during the final phase.(Workforce Skill Alignment: Visual Documentation and Executive Reporting)

Required sections of the Concept Overview Paper, in order: 9.1.1 Executive Summary & Category Selection; 9.1.2 Background of the Problem; 9.1.3 Proposed Solution; 9.1.4 Solution Viability (with 9.1.4.1 to 9.1.4.3); 9.1.5 System Operations; 9.1.6 Visual Aid Page. Final phase: 9.2.1 Recorded Video Pitch, up to 10 minutes, with parts 9.2.1.1 to 9.2.1.5; 9.2.2 Presentation Slide Deck, up to 15 slides, PDF.

### 2.8 The AI rules (exact text, gathered in one place)

Rule 8.6: "Use and Disclosure of Artificial Intelligence. Artificial Intelligence (AI) is permitted in this challenge. Teams may use AI to develop their solutions and prepare their submissions. However, if a team uses AI tools or models (such as ChatGPT, Copilot, or others) to help create any part of their submission or solution (e.g., text, images, analysis, code, or design), they must clearly state that use and briefly describe how the AI was used. In addition, teams are strongly encouraged to carefully review any AI-generated text or graphics to ensure accuracy, credibility, and alignment with the high technical standards of this challenge."

Rule 10.5.7: "Prohibition of AI Figures and AI Voices: Submissions must feature authentic student presentations. The use of AI-generated avatars, synthetic figures, digital likenesses, or AI-generated voiceovers/synthetic audio narration in video submissions is strictly prohibited."

Rule 4.2.1.6 (original work): "While Coaches provide overarching guidance, facilitate access to resources, and support team development, all design concepts, technical analysis, visual assets, and written report content must be the original work of the student team members."

Research guide: "Treat AI output as a lead, not as a credible source. Verify every claim against a primary source, and follow the Moon Base Challenge rules on AI usage disclosure."

Consequence for us: any text, figure, analysis, code or design produced with AI help (including simulation code and this note) must be disclosed in the submission with a short description of how the AI was used. The rules do not say where in the paper the statement goes or whether it counts against the page limit; ask at Office Hours Webinar 1 (14 January 2027).

### 2.9 Formatting (section 10, exact text, complete)

> The following guidelines apply to allNASA Moon Base Challenge deliverables across both Phase 1 and Phase 2. Submissions that do not meet the formatting, accessibility, or submission requirements may be considered incomplete and may not be eligible for review or recognition.
>
> 10.1. General Formatting for All Submissions
>
> 10.1.1. Language: All written text, visual labels, slides, and video audio must be submitted in English. Materials submitted in other languages will not be reviewed.
>
> 10.1.2. File Size: Uploaded document and presentation files must not exceed 6 MB per file.
>
> 10.1.3. Use of NASA Logos: Official NASA logos, including the “meatball” or “worm,” are strictly prohibited from being used on any student submission items or visuals.
>
> 10.2. Cover Page and Title Slide Requirements
>
> 10.2.1. All Concept Overview Papers and Presentation Slide Decks must begin with a dedicated cover page or title slide. The cover page or title slide does not count against total page limits.
>
> 10.2.2. To ensure impartial evaluation during judging, all submission materials must be fully anonymized. Cover pages and title slides must strictly exclude team member names, coach names, and institution/school names. The cover page or title slide must include only:
>
> 10.2.2.1. Team ID Number
>
> 10.2.2.2. Selected Technical Category
>
> 10.2.2.3. Title of Solution
>
> 10.3. Concept Overview Paper
>
> 10.3.1. Length: 5 to 7 pages in length, excluding the cover page and references.
>
> 10.3.2. Font: No smaller than 11-point font size.
>
> 10.3.3. Margins: Minimum of 0.75 inches on all sides.
>
> 10.3.4. Spacing: Single-spaced or 1.15 line spacing with clear paragraph breaks.
>
> 10.3.5. File Format: PDF format only. Word documents or other text formats will not be accepted.
>
> 10.4. Presentation Slide Deck
>
> 10.4.1. Length: Up to 15 slides maximum, excluding the title slide.
>
> 10.4.2. Format: Widescreen (16:9 aspect ratio) saved and exported in PDF format.
>
> 10.4.3. Content: Slides should prioritize clear visual graphics, key bullet points, concise data tables, and high-contrast text.
>
> 10.5. Pitch Video
>
> 10.5.1. Duration: Up to 10 minutes maximum.
>
> 10.5.2. Hosting Platform: Videos must be uploaded to YouTube or a similar public video publicly accessible platform.
>
> 10.5.3. Accessibility Settings: Video links must be set to “Public” or “Unlisted” and must be viewable without requiring a password, login, or account creation.
>
> 10.5.4. Student On-Screen Participation: Every registered student team member must appear on camera and actively participate in the video presentation.
>
> 10.5.5. Continuous Visual Presence: At least one student presenter must be in view on screen at all times throughout the video presentation.
>
> 10.5.6. No Voiceover Slides: Videos must be filmed as a live or recorded on-camera pitch. Simply displaying slides while recording a voiceover is prohibited. Slide graphics or visual aids should be integrated dynamically as background visuals, lower thirds, physical props, or side-by-side screen displays while presenters remain visible on camera.
>
> 10.5.7. Prohibition of AI Figures and AI Voices: Submissions must feature authentic student presentations. The use of AI-generated avatars, synthetic figures, digital likenesses, or AI-generated voiceovers/synthetic audio narration in video submissions is strictly prohibited.
>
> 10.5.8. Adult Coach Exclusion: All video content, presentation delivery, and demonstrations must be performed solely by student team members. Team Coaches, faculty advisors, and adult mentors must not appear on camera, present content, or narrate any portion of the video.
>
> 10.6. Visual Assets, Schematics, and Drawings
>
> 10.6.1. Format: Embedded directly within the Concept Overview Paper or Slide Deck, or uploaded as high-resolution PDF, PNG, or JPG files.
>
> 10.6.2. Clarity: Visuals must be clear, legible, and include descriptive titles, component labels, and explanatory captions. Visual aids may be hand-drawn, digitally rendered, flowcharts, or annotated photographs.

("allNASA" is run together on the page.)

Short form for the paper: PDF only; 5 to 7 pages excluding cover page and references; font no smaller than 11 point; margins at least 0.75 inches; single or 1.15 spacing; file no larger than 6 MB; English; no NASA logos; cover page with only Team ID Number, Selected Technical Category and Title of Solution, and no names of team members, coach or school anywhere.

### 2.10 Judging process (section 11, exact text)

> The Moon Base Challenge uses a multi-step evaluation process designed to ensure fairness, transparency, and consistency across all competing teams. Submissions undergo a three-part process: Screening, Scoring, and Voting during each phase of the competition.
>
> 11.1. Screening: Compliance & Completeness CheckBefore formal scoring begins, all submissions undergo an initial screening review by the Challenge Administrator to verify compliance with official rules and guidelines. Screening verifies that:
>
> 11.1.1. All required deliverables listed for the phase are submitted through the official platform.
>
> 11.1.2. Submissions adhere to specified page limits, video duration limits, and formatting guidelines.
>
> 11.1.3. Documents, visual assets, and video hyperlinks are accessible, functional, and publicly viewable.
>
> 11.1.4. Team composition, enrollment proof, and Team Coach documentation meet all eligibility requirements.
>
> 11.1.5. Submissions that fail to meet screening requirements may be deemed incomplete and may not proceed to scoring.
>
> 11.2. Scoring: Evaluation by NASA and Industry JudgesSubmissions passing the screening process advance to scoring. A panel of NASA subject matter experts, technical reviewers, and aerospace industry professionals evaluate each entry independently using standardized scoring rubrics. Scores are applied consistently using established criteria across all competition divisions (High School, Two-Year Institution, and Four-Year Institution).
>
> 11.3. Voting: Final Deliberation and SelectionFollowing initial scoring, entries exceeding a predefined quality threshold advance to a final deliberation stage during the Judges’ Summit. Judges collectively review top-scoring submissions, compare technical merit, evaluate trade-offs, and consider broader workforce development impact.Voting ensures that final winner selection incorporates expert judgment beyond numerical scores alone. Judges cast official votes to select Phase 1 Finalists, Final Phase Grand Prize Winners, and Runners-Up across all categories and divisions.

### 2.11 Scoring rubric (section 12, exact text, complete)

Two phases, 25 points each, five criteria of 0 to 5 points, each with five sub-questions.

> Submissions in both competition phases are evaluated using a structured rubric designed to assess technical problem-solving, NASA mission alignment, operational viability, and communication.
>
> 12.1. Project Phase Evaluation Criteria [25 points total]
>
> 12.1.1. Problem Background & NASA Mission Alignment [0-5 points]: How clearly does the submission define the problem and align the concept with NASA’s Artemis goals?
>
> 12.1.1.1. Does the paper clearly identify the targeted challenge within one of the six designated technical categories?
>
> 12.1.1.2. Does the narrative explain why addressing this specific problem is critical for long-term Moon Base operations?
>
> 12.1.1.3. Does the submission describe current technical barriers, historical challenges, or operational gaps facing NASA’s Artemis missions related to this topic?
>
> 12.1.1.4. Does the paper explain how the proposed solution directly supports NASA’s broader goal of establishing a sustained lunar presence?
>
> 12.1.1.5. Is the problem background supported by accurate research, credible facts, and proper citations?
>
> 12.1.2. Solution Design & Operations [0-5 Points]: How clearly does the team explain how their proposed solution functions and addresses lunar needs?
>
> 12.1.2.1. Does the paper describe step-by-step how the proposed concept operates from start to finish?
>
> 12.1.2.2. Does the narrative clearly explain the specific lunar infrastructure or operational needs the concept fulfills?
>
> 12.1.2.3. Does the submission detail the core logic, architecture, components, or process steps that enable the concept to work?
>
> 12.1.2.4. Does the team articulate why their proposed approach offers a practical or advantageous alternative to existing methods?
>
> 12.1.2.5. Does the narrative explain how the design addresses potential operational risks, failure points, or safety hazards?
>
> 12.1.3. Solution Viability [0-5 Points]: How thoroughly does the submission demonstrate that the concept is realistic and suitable for the lunar environment?
>
> 12.1.3.1. Does the paper demonstrate that the design considers resource efficiency (e.g., minimizing mass, volume, power, or computing overhead)?
>
> 12.1.3.2. Does the narrative explain how the concept accounts for harsh lunar operating conditions (such as low gravity, extreme thermal shifts, vacuum, or abrasive dust)?
>
> 12.1.3.3. Does the submission demonstrate how the design operates efficiently during the Moon’s two-week light/dark cycles?
>
> 12.1.3.4. Does the paper show how the concept minimizes reliance on continuous Earth resupply or complex crew maintenance?
>
> 12.1.3.5. Does the narrative explain how the system operates self-sufficiently without depending on continuous human intervention or out-of-scope infrastructure?
>
> 12.1.4. Visual Aids & Technical Illustration [0-5 Points]: How effectively do the visual assets explain system architecture, component layout, or operational process?
>
> 12.1.4.1. Does the paper include a dedicated Visual Aid page featuring labeled schematics, flowcharts, storyboards, or concept photos?
>
> 12.1.4.2. Are all visual diagrams clearly labeled with descriptive titles, callouts, or captions explaining key parts or workflow steps?
>
> 12.1.4.3. Does the visual aid effectively help a reviewer understand how the concept works or integrates into a Moon Base environment?
>
> 12.1.4.4. Do the included visuals, diagrams, and illustrations directly support and clarify the technical explanations in the text?
>
> 12.1.4.5. Are all visual elements clean, legible, and formatted at high resolution?
>
> 12.1.5. Communication [0-5 points]: How clearly and effectively does the team structure and communicate their technical ideas in writing?
>
> 12.1.5.1. Does the paper present the concept in a logical, well-organized, and easy-to-follow structure with all required sections clearly distinguished?
>
> 12.1.5.2. Does the team effectively guide the reader through their narrative, explaining technical concepts and reasoning without ambiguity?
>
> 12.1.5.3. Is the writing concise, clear, and appropriate for a broad technical audience?
>
> 12.1.5.4. Does the paper demonstrate careful proofreading with minimal grammatical, spelling, or typographical errors?
>
> 12.1.5.5. Does the submission strictly adhere to formatting guidelines, including font sizes, margins, cover page elements, and page limits?
>
> 12.2. Final Phase Evaluation Criteria [25 points total]
>
> 12.2.1. Project Overview & NASA Mission Need [0-5 Points]: How effectively do student presenters open their pitch and frame their concept around NASA mission needs?
>
> 12.2.1.1. Does the video open with an introduction of the team, division, selected category, and project title?
>
> 12.2.1.2. Do presenters clearly explain the targeted lunar problem and articulate why it matters to NASA’s Artemis missions?
>
> 12.2.1.3. Does the presentation outline the primary goals and expected outcomes of the team’s solution?
>
> 12.2.1.4. Does the pitch clearly connect the concept to long-term Moon Base operations and deep space exploration?
>
> 12.2.1.5. Is the briefing appropriately pitched as a compelling proposal tailored to NASA and industry stakeholders?
>
> 12.2.2. Solution & Visual Demonstration [0-5 Points]: How clearly do the students demonstrate how their solution works using accessible visual aids?
>
> 12.2.2.1. Does the pitch explain the step-by-step sequence of how the concept operates during surface or mission tasks?
>
> 12.2.2.2. Do presenters effectively use visual aids (such as hand-drawn diagrams, posterboards, slides, flowcharts, or physical mock-ups) to illustrate their design on camera?
>
> 12.2.2.3. Are key components, moving parts, software blocks, or workflow steps clearly pointed out and labeled during the walkthrough?
>
> 12.2.2.4. Does the presentation clearly show how the individual system parts interact with each other to complete the overall objective?
>
> 12.2.2.5. Is the technical explanation clear, logical, and easy to understand for a broad technical audience?
>
> 12.2.3. Real-World Implementation & Constraint Handling [0-5 Points]: How well does the presentation explain how the concept operates under real lunar constraints?
>
> 12.2.3.1. Does the video explain how the design accounts for key lunar constraints (such as limited mass, compact volume, low power usage, or thermal extremes)?
>
> 12.2.3.2. Does the presentation outline practical, real-world steps for how the concept could be manufactured, programmed, or built?
>
> 12.2.3.3. Does the pitch describe how the concept would be transported, integrated, or deployed in a lunar surface environment?
>
> 12.2.3.4. Does the team explain how the system maintains self-sufficient or autonomous operation on the Moon without continuous human supervision?
>
> 12.2.3.5. Does the presentation connect the solution to current or emerging space industry capabilities and NASA operational needs?
>
> 12.2.4. Systems Impact, Risk Mitigation, & Design Iteration [0-5 Points]: How thoroughly did the team analyze potential risks and show continuous design improvements?
>
> 12.2.4.1. Does the pitch evaluate the overall positive benefits the system brings to a Moon Base?
>
> 12.2.4.2. Does the team identify potential failure points, operational hazards, or environmental risks (such as dust infiltration or power loss)?
>
> 12.2.4.3. Does the presentation detail concrete design revisions, safety features, or logic tweaks made to solve identified hazards?
>
> 12.2.4.4. Does the team explain how their design choices avoid prohibited off-limit dependencies?
>
> 12.2.4.5. Does the presentation demonstrate continuous problem-solving and refining based on project testing or learning?
>
> 12.2.5. Technical Skills & Communication [0-5 Points]: How effectively do student team members communicate, share presentation ownership, and document career skill acquisition?
>
> 12.2.5.1. Does the presentation clearly describe a technical, software, analytical, or professional skill used by team members during project execution?
>
> 12.2.5.2. Does the team articulate how this skill contributed to project completion and career exploration in STEM or space industry pathways?
>
> 12.2.5.3. Do all student team members appear on camera and share active roles in delivering the pitch?
>
> 12.2.5.4. Is the pitch delivered with professional tone, clarity, and pacing suitable for a real-world stakeholder briefing without relying on slide voiceovers or AI figures?
>
> 12.2.5.5. Does the accompanying PDF slide deck directly support the pitch, align with video guidelines, and provide clear supplementary technical documentation?

Summary table:

| Phase | Criterion | Points |
|---|---|---|
| Project (paper) | 12.1.1 Problem Background & NASA Mission Alignment | 0-5 |
| Project (paper) | 12.1.2 Solution Design & Operations | 0-5 |
| Project (paper) | 12.1.3 Solution Viability | 0-5 |
| Project (paper) | 12.1.4 Visual Aids & Technical Illustration | 0-5 |
| Project (paper) | 12.1.5 Communication | 0-5 |
| Project (paper) | Total | 25 |
| Final (video and deck) | 12.2.1 Project Overview & NASA Mission Need | 0-5 |
| Final (video and deck) | 12.2.2 Solution & Visual Demonstration | 0-5 |
| Final (video and deck) | 12.2.3 Real-World Implementation & Constraint Handling | 0-5 |
| Final (video and deck) | 12.2.4 Systems Impact, Risk Mitigation, & Design Iteration | 0-5 |
| Final (video and deck) | 12.2.5 Technical Skills & Communication | 0-5 |
| Final (video and deck) | Total | 25 |

### 2.12 Prizes and phases

- Prizes page: "Up to $1 million in monetary awards are available to support leading solutions for future Moon Base technical concepts." Three award types are named: "Finalist Prizes" (Project Phase), "Runners-Up Awards" and "Grand Prize Awards" (Final Phase). No amounts per award are given.
- Phases page: "Up to 100 top teams across all categories and divisions will be recognized as Finalists, earn monetary awards and advance to the finals!"
- Rules, section 13 "Prize Distribution" (its clauses are numbered 14.1 to 14.3 on the page): "14.1. Availability of Funds: The disbursement of all prize purse awards is subject to the availability of federal funding and final approval by NASA. NASA and the Challenge Administrator are under no obligation to award the full prize purse if an insufficient number of submissions meet the required technical and quality evaluation thresholds." "14.2. Distribution Mechanism: All prize payments will be disbursed directly by the Challenge Administrator to the account designated by the Team Coach of a winning team. ... Accounts designated by the winning team coach must be for a U.S. based banking institution. Award payments will not be made to foreign bank accounts."
- Intellectual property (section 05): "The team retains all rights, title, and interest in any inventions, software, or work of authorship created during the competition. ... NASA may choose to negotiate for a non-exclusive license to use solutions developed as a result of this competition."

### 2.13 Inconsistencies on the site to keep in mind

- The rules define three divisions (High School, Two-Year Institution, Four-Year Institution). The prizes page says "across both divisions" and the phases page says "High School and Post-Secondary divisions".
- Section 13 is numbered 14.1 to 14.3 inside.
- Rule 9.1 says the paper is "5 to 7 pages in length, excluding cover page and references"; rule 9.1.6 requires "At least one dedicated page" of visuals. The rules do not say the visual page is excluded from the limit, so we should assume it counts.
- Section 02 says designs should "adhere to safety requirements that prohibit hazardous chemicals, pressurized vessels, or systems requiring complex crew operations", and excludes "concepts that depend on constant Earth communication, large terrestrial infrastructure, continuous human supervision". LunarHaul's "no Earth link" design assumption fits this directly.

---

## 3. The six topic pages

All six pages are undated. Figures are copied as printed. "Linked sources" lists every external link on the page with its link text.

### 3.1 Surface Mobility (https://moonbasechallenge.org/surface-mobility/)

Heading: "Rovers, robots, and getting around the roughest terrain". Challenge statement: "Create surface rovers, autonomous transport vehicles, extravehicular utility platforms, and robotic systems that traverse extreme lunar terrain and perform surface operations."

What NASA is planning (exact text):

| Phase | Text |
|---|---|
| Phase One (now–2029) | "VIPER (landing 2027) maps water ice; four MoonFall drones scout landing sites (2028); Astrolab’s CLV-1 and Lunar Outpost’s Pegasus Lunar Terrain Vehicles arrive by 2028 — drivable by crew, by teleoperation, or autonomously." |
| Phase Two (2029–2032) | "JAXA’s pressurized rover becomes a mobile habitat and lab, and NASA demonstrates regolith-handling and cable-laying rovers." |
| Phase Three (2032+) | "Long-life rovers for logistics, robotic manipulation, regolith handling, and exploring permanently shadowed regions." |

Technologies:

| # | Technology | What the page says | Numbers given | Link on the page |
|---|---|---|---|---|
| 01 | CADRE (Cooperative Autonomous Distributed Robotic Exploration), NASA JPL | "three suitcase-sized rovers that explore and map together using multi-agent autonomy." "The rovers talk over mesh-network radios and divide up tasks without step-by-step commands from Earth, driving in formation and building a shared terrain map." | three solar-powered four-wheeled rovers "about the size of a carry-on bag, plus a base station on the lander"; stereo cameras and ground-penetrating radar; Reiner Gamma region "for one lunar day aboard Intuitive Machines’ IM-3 lander, now expected no earlier than early 2027" | https://www.jpl.nasa.gov/missions/cadre |
| 02 | HI-RATE (High-speed Intelligent Robust Autonomous Terrain Exploration), led by NASA Ames | "self-driving-car-style perception so rovers can drive farther and faster on their own." Pairs "rover-ready LIDAR with high-performance space computers and onboard navigation software". | "Today’s planetary rovers drive at speeds measured in meters per hour and need large teams of human operators." | https://techport.nasa.gov/projects/184632 |
| 03 | M-Coor, ProtoInnovations (NASA SBIR and Tipping Point) | "software for slip estimation and traction control, with heritage in VIPER." Coordinates the whole vehicle on its path and "estimates how much each wheel is slipping in loose regolith and adjusts traction wheel by wheel"; senses when a rover is starting to get stuck. | "The software has reached TRL 6"; "parts of it are in VIPER’s flight software" | https://techport.nasa.gov/projects/147001 |
| 04 | COLDArm (Cold Operable Lunar Deployable Arm), NASA JPL and Motiv Space Systems | "a robotic arm that works through the lunar night without survival heaters." Gears of bulk metallic glass, "tougher than ceramic, about twice as strong as steel, and need no lubricant". | works "as low as −173°C without heaters"; arms on Curiosity and Perseverance "can spend about two hours, and up to 30% of a day’s energy, warming up before use"; "about 2 m long with four degrees of freedom"; "reached TRL 6 after testing in lunar simulant, with a flight targeted for the late 2020s" | https://www.nasa.gov/cold-operable-lunar-deployable-arm-coldarm/ |
| 05 | Terrain reality | "steep slopes, boulders, abrasive dust, and long shadows that confuse cameras and drain batteries." VIPER: "four independently steered wheels and active suspension that can crab-walk or pull itself out of soft soil, flexible dust socks on each wheel, and three kinds of seals on every motor; a dust-chamber test let no dust inside." | "NASA’s Lunar Terrain Vehicle requirements call for climbing 20° slopes, reaching 10 km/h, covering 900 km or more in a year, and surviving up to 150 hours in shadow." | https://www.nasa.gov/centers-and-facilities/ames/when-the-moon-dust-settles-it-wont-settle-in-vipers-wheels/ |

By the numbers (exact):

| Number | Meaning on the page |
|---|---|
| 20° | "Slopes NASA’s Lunar Terrain Vehicles must be able to climb" |
| 150 hours | "Time LTVs must survive in shadow" |
| 900+ km | "Traverse distance for crewed LTVs over one year of operation" |
| 10 km/h | "LTV top speed, about 6 mph" |

Putting it together (exact): "A strong mobility concept matches the vehicle to the job: small cooperating robots for scouting, faster autonomy for long traverses, smart traction control for soft soil, cold-tolerant arms for night work, and dust-proof wheels and seals for everything. Show your vehicle’s range, top speed, plan for surviving the night, and what it does when it loses contact with Earth."

Questions to explore (exact): "How will your vehicle navigate in long, moving shadows? How will wheels, joints, and seals handle abrasive dust? What is your power source, range, and plan for surviving the night? What level of autonomy do you need if communications drop out?"

Skills named: Python and robot autonomy; ROS 2 and sensor fusion; computer vision (OpenCV); motor control and soldering; CAD and 3D printing; mesh networking ("Link several small robots with Wi-Fi or LoRa radios so they can share tasks the way CADRE does."). Try-this exercise: a sandbox track with a 20° slope, comparing two wheel designs by slip. Key terms: autonomy, LIDAR, slip, teleoperation.

Linked sources:

| Link text | URL |
|---|---|
| Lunar Mobility Drivers and Needs (2024) | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-mobility-drivers-and-needs.pdf |
| Lunar Surface Cargo (2024) | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-surface-cargo.pdf |
| Surface Extravehicular Activity Architectural Drivers (2023) | https://www.nasa.gov/wp-content/uploads/2024/01/surface-eva-architectural-drivers.pdf |
| Moon Base User’s Guide (2026) | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf |
| Moon Base Systems: Mobility | https://www.nasa.gov/moonbase-systems/ |
| Moon Base Phases | https://www.nasa.gov/moonbase-phases/ |
| Lunar Terrain Vehicle | https://www.nasa.gov/suits-and-rovers/lunar-terrain-vehicle/ |
| NASA Challenge Tests Wheel Designs for Moon Base Mobility | https://www.nasa.gov/centers-and-facilities/johnson/nasa-challenge-tests-wheel-designs-for-moon-base-mobility/ |
| MoonFall Drones (JPL) | https://www.jpl.nasa.gov/missions/moonfall/ |

What I read in the linked NASA papers (these matter most for P1 and P2):

- Lunar Mobility Drivers and Needs (2024 Moon to Mars Architecture Concept Review white paper). Cargo must be moved away from landers; the listed relocation distances are "Separation from lander shadowing (tens of meters)", "Lander blast ejecta constraints (>1,000 m) due either to separation between the lander and existing infrastructure or lander ascent" and "Support for aggregation of elements in ideal habitation zones from available regional landing areas (up to 5,000 m)". "Current capabilities planned for lunar surface operations are limited to transporting approximately 1,500 kg of cargo." "Traverses from landing zones to habitation zones could encounter slopes of up to 20 degrees." Logistics "can total 2,000 to 6,000 kg per crewed surface mission"; habitation systems "could deploy in the 12,000-to-15,000 kg range"; the LTV "is limited to 800 kg of uncrewed cargo mass"; "current demand and mobility capacity are mismatched on the order of 1,000 to 15,000 kg per asset for ranges of 50 to 5,000 m." On standards: "Establishing shared standards that support autonomy would empower mission planners to better stage cargo and assets prior to crew arrival" and "The ability of multiple robotic mobility systems to work together may also be an enabling feature for future systems. This type of behavior would be additional motivation for standardization among robotic interfaces."
- Lunar Surface Cargo (2024 white paper). "NASA forecasts a cargo demand range of 2,500 to 10,000 kg per year for annual recurring logistics and some frequency of small to large elements during the Foundational Exploration campaign segment. This includes occasional large cargo deliveries of up to 15,000 kg". (The "Key Takeaways" box of the same paper says "on the order of 2,000 to 10,000 kg per year"; the two figures differ inside one document.) Lander capability table: CLPS current task orders 70 – 475 kg; HDL cargo lander 0 – 12,000 or 15,000 kg; ESA Argonaut up to 2,100 kg. "a gap in cargo lander delivery has been identified between 500 kg and 12,000 kg".
- Moon Base User's Guide (2026). Phase 1: "25 LAUNCHES", "21 LANDINGS", "~4,000 KG payload to surface". Phase 2: "27 LAUNCHES", "24 LANDINGS", "~60,000 KG payload to surface", "Increase CLPS payload mass capability to 5MT", "Semi-annual Crewed Missions". Phase 3: "29 LAUNCHES", "28 LANDINGS", "~150,000 KG payload to surface", "Increase CLPS payload mass capability to 8MT", "Continuous Crew Presence". Mobility capability target: "Deployment of large crewed and uncrewed rovers with speeds of 10 km/hr." On sharing: "NASA and its partners can start building scalable, shared systems for power, logistics, communications, and navigation." On logistics: "Fostering a marketplace for lunar logistics will empower government and industry to develop the capabilities and operational competencies needed to support crewed missions to the Red Planet." On interoperability: "The collaborative development of interoperability standards for lunar systems like power, docking, and communications will empower effective partnerships and foster an ecosystem of innovation at the Moon." Partnership areas listed include "LOGISTICS SERVICES", "SMALL MOBILITY AND ROBOTICS" and "HIGH CAPACITY MOBILITY SYSTEMS".

### 3.2 Communication Networks (https://moonbasechallenge.org/communication-networks/)

Heading: "Staying connected when Earth sits on the horizon". Challenge statement: "Engineer robust surface-to-surface and surface-to-orbit communication networks, data relay architecture, and high-reliability electronics that survive extreme lunar thermal and radiation environments."

What NASA is planning (exact text):

| Phase | Text |
|---|---|
| Phase One (now–2029) | "A five-satellite orbital relay constellation provides communications, positioning, navigation, and timing, followed by a second provider; LunaNet standards let every user connect." |
| Phase Two (2029–2032) | "Surface communications infrastructure supports asset-to- asset links and stronger uplinks, plus lunar timing demonstrations." |
| Phase Three (2032+) | "A coordinated lunar network provides persistent timing and navigation from advanced clocks." |

Technologies:

| # | Technology | What the page says | Numbers given | Link on the page |
|---|---|---|---|---|
| 01 | Line of sight; LunaNet; DTN | "near the South Pole, Earth sits low on the horizon and ridges block the view; the far side never sees Earth at all." "LunaNet is NASA’s answer: a shared set of standards, agreed with ESA and JAXA, so relays, landers, and rovers from any provider can connect. It uses delay/disruption-tolerant networking (DTN), which stores data and forwards it when a link opens up instead of dropping it." | Earth "can drop out of view for days at a time"; "Shackleton Crater alone is more than twice as deep as the Grand Canyon." | https://www.nasa.gov/communicating-with-missions/lunanet/ |
| 02 | Altus-1 (Intuitive Machines, IM-3) | "first satellite in a commercial lunar relay network." "In 2024, Intuitive Machines was selected under NASA’s Near Space Network contract to build lunar data relay satellites." | "The launch is now expected in early 2027 after earlier targets slipped, a reminder that real schedules move and network plans need backups." | https://www.nasa.gov/technology/space-comms/nasa-delivers-navigation-system-for-commercial-lunar-relay/ |
| 03 | NavCube3-mini (NASA Goddard); LuGRE | "tests using GPS and Galileo signals to navigate at the Moon." | "In 2025, NASA’s LuGRE experiment set successive distance records using those signals (up to about 391,000 km in lunar orbit) and then made the first navigation fix on the lunar surface on March 3."; NavCube3-mini "is about half the size of a shoebox, weighs 1.6 kg, and uses less than 20 W. NASA delivered it on July 13, 2026 ... to fly aboard Altus-1." | https://www.nasa.gov/general/nasa-successfully-acquires-gps-signals-on-moon/ |
| 04 | 4G/LTE on the Moon (Nokia Lunar Surface Communications System) | "Nokia’s Lunar Surface Communications System powered up and sent data in 2025." A "cellular “network in a box” built from hardened commercial parts on 14 thermally isolated mounts aboard the Athena lander." | "In March 2025 it powered on and ran for about 25 minutes, the first cellular network to operate on the Moon. It never completed its planned connection to a hopping vehicle, though: Athena landed on its side, its solar panels were poorly aimed, and the hopper’s device module got too cold. The lesson for your design: every remote device needs its own power and thermal plan." | https://www.nokia.com/newsroom/nokia-and-intuitive-machines-deliver-first-cellular-network-to-the-moon-achieve-some-key-mission-objectives/ |
| 05 | HPSC (High Performance Spaceflight Computing), NASA JPL and Microchip | "a radiation-hardened multicore processor with at least 100 times today’s spaceflight computing power." | "$50 million contract awarded in 2022"; "64-bit multicore chip with a built-in 240 Gbps Ethernet switch"; "at least 100 times the performance of current spaceflight computers; early tests suggest closer to 500 times"; "Hands-on “Hello Universe” testing began in February 2026." | https://www.jpl.nasa.gov/news/hello-universe-nasas-next-gen-space-processor-undergoes-testing/ |

By the numbers (exact):

| Number | Meaning on the page |
|---|---|
| 5 | "Satellites in the initial Moon Base relay constellation" |
| 2025 | "Year a 4G/LTE network first operated on the Moon" |
| −203°C (−334°F) | "Low temperature hardware may face in permanently shadowed regions" |
| 100× | "Computing boost from NASA’s High Performance Spaceflight Computing processor" |

Putting it together (exact): "A working lunar network stacks these pieces: relays for coverage, shared standards so everything can talk, navigation so users know where they are, surface links for local traffic, and computers tough enough to run it all. A strong solution shows where each piece sits, what happens when a link drops, and how much power and data each part needs."

Questions to explore (exact): "Where will you place relays or towers to beat terrain shadowing? What data rates and latency do crews, rovers, and science need? How will your network fail gracefully when a link drops? How will you protect electronics from radiation and thermal cycling?"

Skills named: antenna and RF design; link budgets; line-of-sight and orbit analysis; networking and DTN ("Design data routes, storage, and retries so messages survive dropped links."); embedded programming and soldering (LoRa); environmental testing. Try-this exercise: two LoRa or Wi-Fi boards, signal strength recorded every 10 m, then with an obstacle between them. Key terms: line of sight, relay, DTN, GNSS, link budget, radiation-hardened.

Linked sources:

| Link text | URL |
|---|---|
| Communications and Navigation Needs (2025) — NTRS 20250010953 | https://ntrs.nasa.gov/citations/20250010953 |
| Lunar Communications and Navigation Architecture (2023) | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-communications-and-navigation-architecture.pdf |
| Lunar Reference Frames (2024) | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-lunar-reference-frames.pdf |
| Moon Base User’s Guide (2026) | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf |
| Moon Base Systems: Communications | https://www.nasa.gov/moonbase-systems/ |
| SCaN Lunar Communications Support | https://www.nasa.gov/communicating-with-missions/scan-lunar-support/ |
| LunaNet & Lunar Relay Services | https://www.nasa.gov/goddard/esc/lcrns/ |
| Lunar Multi-GNSS Navigation | https://www.nasa.gov/communicating-with-missions/lunar-mgnss/ |
| NASA Delivers Navigation System for Commercial Lunar Relay | https://www.nasa.gov/technology/space-comms/nasa-delivers-navigation-system-for-commercial-lunar-relay/ |
| NASA Opens 2027 Human Lander Challenge for Lunar Communications | https://www.nasa.gov/directorates/esdmd/artemis-campaign-development-division/human-landing-system-program/nasa-opens-2027-human-lander-challenge-for-lunar-communications/ |

What the NASA LunaNet page adds (opened 2026-12-04): "Developed collaboratively by NASA, the European Space Agency (ESA), and the Japan Aerospace Exploration Agency (JAXA), LunaNet is a set of shared standards that will allow government, commercial, and international systems to operate together as one cooperative network supporting missions at the Moon." "LunaNet will offer missions four services: networking, navigation, detection and information, and radio/optical science." "The LunaNet Interoperability Specification (LNIS) defines the standards and interfaces that, when applied by service providers, form a cooperative network supporting missions traveling to, around, and on the Moon." "LunaNet detection and information services provide alerts and other critical information to users. ... LunaNet detection and information services will include a lunar search and rescue capability, LunaSAR". I did not open the LNIS documents themselves.

### 3.3 Astronaut Safety (https://moonbasechallenge.org/astronaut-safety/)

Challenge statement: "Engineer shielding, dust mitigation, micrometeoroid protection, personal safety gear, and emergency protocols that safeguard crews during long-duration lunar missions." Key hazards listed: lunar dust ("sharp, abrasive, and clingy; it coats suits, works into seals and mechanisms, obscures optics, and degrades radiators and solar arrays"), radiation, micrometeoroids, terrain and temperature. This page has no phase plan.

| # | Technology | What the page says | Numbers given | Link |
|---|---|---|---|---|
| 01 | Electrodynamic Dust Shield (NASA Kennedy) | "uses electric fields to lift dust off surfaces; proven on the Moon in 2025." | "launched on Firefly’s Blue Ghost lander on January 15, 2025, landed March 2, and cleared regolith from glass and thermal radiator surfaces on the Moon" | https://www.nasa.gov/image-article/nasas-dust-shield-successfully-repels-lunar-regolith-on-moon/ |
| 02 | LDES (Lunar Dust level sensor and Effects on Surfaces), NASA Johnson | "measures dust buildup on surfaces (flying on Griffin-1)." Measures "how much dust settles on surfaces and how that layer changes the performance of radiators and solar arrays". | rides "on Astrolab’s FLIP rover aboard Astrobotic’s Griffin-1 mission, targeted for no earlier than November 2026" | https://astrolab.space/2026/05/18/astrolab-announces-nasa-payloads-for-upcoming-mission-to-the-moon/ |
| 03 | SCALPSS cameras (NASA Langley) | "study how landing plumes blast regolith toward nearby hardware." | SCALPSS 1.1 "used six cameras"; "captured more than 3,000 images at 8 frames per second starting about 28 m up and showed the plume began disturbing the surface at about 15 m"; follow-on tests in "Langley’s 18-meter vacuum chamber, ongoing through 2026" | https://www.nasa.gov/general/nasa-cameras-on-blue-ghost-capture-first-of-its-kind-moon-landing-footage/ |
| 04 | DMEMS (Dust Mitigation and Environmental Material Solutions) | "testing hundreds of materials for dust tolerance in suits, visors, windows, and inflatable habitats." | Regolith Adherence Characterization on Blue Ghost "found that titanium samples collected the most dust and composite samples the least" | https://www.nasa.gov/lunar-surface-technology/ |
| 05 | Storm sheltering | "Artemis radiation measurements inform shelter and spacewalk planning." | Artemis I: "dose varied up to four times depending on location inside Orion, and turning the spacecraft 90° cut dose in half"; shelter plan keeps "a large storm’s dose to about 150 mSv"; Artemis II: "more than 40 space-weather watches, warnings, and alerts" | https://science.nasa.gov/missions/artemis/artemis-2/to-protect-artemis-ii-astronauts-nasa-experts-keep-eyes-on-sun/ |

By the numbers: "0" ("Atmosphere or global magnetic field to block space radiation"); "2025" ("Year NASA’s Electrodynamic Dust Shield cleared regolith on the Moon"); "−203°C (−334°F)" ("Low in permanently shadowed craters; sunlit areas exceed 54°C"); "~14.8 days" ("Length of the lunar night that crews and hardware must endure").

Putting it together (exact): "Astronaut safety works in layers: keep dust out with good materials and active cleaning, measure what gets through, place landing zones away from habitats, and give crews a shelter they can reach in minutes. A strong solution names each hazard, the barrier against it, and how you would test that barrier."

Questions to explore (exact): "How quickly can crew reach shelter during a solar particle event? How will you keep dust out of suits, airlocks, and lungs? What happens during a cabin leak, fire, or injury far from base? How will gear hold up after hundreds of hours of use?"

Linked sources: Surface Extravehicular Activity Architectural Drivers (2023), https://www.nasa.gov/wp-content/uploads/2024/01/surface-eva-architectural-drivers.pdf; Human Health and Performance for Mars Missions (2023), https://www.nasa.gov/wp-content/uploads/2024/01/human-health-and-performance.pdf; Crew Radiation Protection for the NASA Artemis Program (2025), NTRS 20250002757, https://ntrs.nasa.gov/citations/20250002757; Addressing the Myths: Health Risk Context for Lunar Dust, ICES 2025, NTRS 20250000173, https://ntrs.nasa.gov/citations/20250000173; The Lunar South Pole Region, https://www.nasa.gov/reference/moonbase-environment/; Lunar Surface Technology: Dust Mitigation, https://www.nasa.gov/lunar-surface-technology/; NASA’s Dust Shield Successfully Repels Lunar Regolith on Moon (URL as in row 01); SCALPSS: Blue Ghost Landing Footage (URL as in row 03); Pressurized Rover, https://www.nasa.gov/suits-and-rovers/pressurized-rover/.

Relevance to LunarHaul: "place landing zones away from habitats" and the SCALPSS and LDES rows are the page's support for P2 (plume keep-out windows) and for treating dust on radiators and arrays as a cost.

### 3.4 Power Generation & Storage (https://moonbasechallenge.org/power-generation-storage/)

Challenge statement: "Design reliable energy production, power distribution, and high-density energy storage that can support continuous Moon Base operations — including the roughly two-week lunar night."

| Phase | Text |
|---|---|
| Phase One (now–2029) | "Landers generate their own power, and Radioisotope Heater Units (RHUs) are demonstrated to help hardware survive cold and darkness." |
| Phase Two (2029–2032) | "First power infrastructure — solar array and radioisotope power stations, routine use of RHUs and radioisotope thermoelectric generators (RTGs), and demos of wireless rover charging, dust-tolerant connectors, and robotic cable laying." |
| Phase Three (2032+) | "Operational fission surface power delivers steady energy through lunar nights, with expanded distribution to habitats and surface assets." |

| # | Technology | What the page says | Numbers given | Link |
|---|---|---|---|---|
| 01 | Vertical Solar Array Technology (VSAT) | "arrays on masts about 10 meters tall catch the low polar Sun." | "NASA’s requirement is a mast of roughly 10 m; designs from Astrobotic, Honeybee Robotics, and Lockheed Martin reach up to about 20 m"; must "survive up to 96 hours of darkness"; prototypes tested in 2024 in Johnson Space Center’s Chamber A, "which can reach −253°C" | https://www.nasa.gov/news-release/three-companies-to-help-nasa-advance-solar-array-technology-for-moon/ |
| 02 | Regenerative Fuel Cells | "store energy as hydrogen and oxygen with higher energy density than today’s batteries; recharged by solar power." | NASA Glenn’s test unit "about the length of a car and fitted with roughly 270 sensors, was being readied in 2026 to run closed-loop" | https://www.nasa.gov/general/nasa-regenerative-fuel-cell-testing/ |
| 03 | SPEARS solid-state batteries | "prototypes ran from −60°C to 80°C (reduced output to −80°C) and survived −170°C to 100°C." Possible uses "include rovers, drills in shadowed craters, and astronaut emergency power packs". | as quoted; 2026 vacuum-chamber tests at NASA Langley | https://www.nasa.gov/centers-and-facilities/langley/nasa-develops-batteries-to-power-humanitys-return-to-moon/ |
| 04 | LunaGrid-Lite (Astrobotic) | "planned first tethered, high-voltage power transmission demo on the lunar surface, slated to fly on the Griffin-1 lander (late 2026)." | "$34.6 million NASA Tipping Point award"; cable "about 500 m in the current design"; "roughly 1 kW of power"; 2024 lab test "sent 1 kW through about 300 m of cable at about 1,000 volts"; Critical Design Review passed in 2025 | https://www.astrobotic.com/lunagrid-lite-completes-critical-design-review-flight-model-underway/ |
| 05 | Fission Surface Power | "continuous power regardless of sunlight or temperature, developed with the U.S. Department of Energy." | "Lunar Reactor-1, is targeted to land in 2030 with at least 20 kilowatts-electric (an earlier 2025 goal was 100 kWe)"; agreements "signed in January and October 2026"; builds on "the 2018 KRUSTY ground test" | https://www.nasa.gov/centers-and-facilities/glenn/nasa-seeks-industry-feedback-on-fission-surface-power/ |

By the numbers: "~14.8 days" ("Length of each lunar day and each lunar night, in Earth days (about 354 hours)"); "−203°C (−334°F)" ("Low temperature in permanently shadowed craters"); "~10 m" ("Mast height NASA requires for Vertical Solar Array Technology"); "2030" ("Target landing for Lunar Reactor-1, the first fission reactor on the lunar surface").

Questions to explore (exact): "How large is your power budget, and which loads must never go dark? How much storage mass does a 14-day night require? (energy = power × hours) How will dust, extreme cold, and shadows from nearby structures affect your system? What happens if one power source fails?"

Linked sources: Integrated Lunar Power Strategy Considerations (2025), NTRS 20250010948, https://ntrs.nasa.gov/citations/20250010948; Mars Surface Power Technology Decision (2024), https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-surface-power-decision.pdf; Moon Base User’s Guide (2026) (URL above); 2026 Civil Space Shortfall List, https://www.nasa.gov/wp-content/uploads/2026/03/2026-civil-space-shortfalls.pdf; Moon Base Systems: Power, https://www.nasa.gov/moonbase-systems/; Lunar Surface Technology: Surface Power, https://www.nasa.gov/lunar-surface-technology/; The Lunar South Pole Region, https://www.nasa.gov/reference/moonbase-environment/; NASA, Department of Energy to Develop Lunar Surface Reactor by 2030, https://www.nasa.gov/news-release/nasa-department-of-energy-to-develop-lunar-surface-reactor-by-2030/; NASA Develops Batteries to Power Humanity’s Return to Moon (URL as in row 03).

Relevance to LunarHaul: the Phase Two line "demos of wireless rover charging, dust-tolerant connectors, and robotic cable laying" and the User's Guide, which lists "Recharging mobility assets." first among the uses for which power "Provides a critical shared resource", support the charging and energy parts of P1 and P2.

### 3.5 Habitat Construction (https://moonbasechallenge.org/habitat-construction/)

Challenge statement: "Develop concepts that use lunar regolith, local resources, or additive manufacturing to build, assemble, and maintain habitats and protective enclosures on the lunar surface." Planning text: Phase Two (2029–2032) "Initial pressurized modules support short-duration crew stays and demonstrate early life-support capabilities." Phase Three (2032+) "Larger, interconnected long-duration habitats with 100-cubic- meter-class modules, airlocks, and aggregation nodes. Across all phases: robotic systems prepare landing pads, berms, roads, and foundations using local regolith." (No Phase One text on this page.)

| # | Technology | What the page says | Numbers given | Link |
|---|---|---|---|---|
| 01 | IPEx (Infrastructure Pilot Excavator), NASA Kennedy | "counter-rotating bucket drums dig and haul regolith in low gravity for pads, berms, and construction sites." | "NASA’s goal is to move up to about 10 metric tons of regolith in a single lunar day; past missions collected only tens of kilograms." | https://www.nasa.gov/infrastructure-pilot-excavator/ |
| 02 | MMPACT (NASA Marshall; partner ICON) | "develops robotic 3D-printing methods, including laser-melting regolith, to build landing pads, shelters, roadways, berms, and blast shields." | ICON "received a $57.2 million contract in 2022 for its Olympus system"; 2025 Duneflow suborbital experiment, "about two minutes of lunar gravity" | https://www.nasa.gov/directorates/stmd/nasa-enables-construction-technology-for-moon-and-mars-exploration/ |
| 03 | ARMADAS (NASA Ames) | "robots assemble structures from small modular building blocks called “voxels.”" | January 2024 demonstration: "three robots ... built a shed-sized shelter from hundreds of voxels in just over 100 hours of operation" | https://www.nasa.gov/general/robot-team-builds-high-performance-digital-structure-for-nasa/ |
| 04 | Mason (Redwire) | "grades, compacts, and microwave-sinters regolith into foundations, roads, and pads." Tools: BASE (grading blade), PACT (compaction tool), M3LT (microwave melter). "Hardened pads matter because rocket plumes blast dust and rocks at high speed, damaging nearby hardware and endangering crews." | "$12.9 million NASA Tipping Point award, passed Critical Design Review in 2025" | https://rdw.com/newsroom/redwire-receives-nasa-approval-to-advance-cutting-edge-manufacturing-technology-for-building-infrastructure-on-moon-and-mars/ |
| 05 | Molten Regolith Electrolysis | "extracts oxygen and metals from regolith; the leftover slag can feed manufacturing." | "Lunar regolith is more than 40% oxygen by weight"; "roughly 1,700°C (3,100°F)"; late 2024 NASA Kennedy test "kept 25 kg of simulant molten in vacuum for more than 12 hours, including about 9 hours of continuous electrolysis" | https://www.nasa.gov/general/nasa-kennedy-to-develop-tech-to-melt-moon-dust-extract-oxygen/ |

By the numbers: "1/6" ("Lunar gravity compared with Earth’s — less weight means less traction for digging"); "100 m³" ("Size of long-duration habitat modules planned for Phase Three"); "~10,000 kg" ("Regolith NASA’s IPEx excavator is designed to move in one lunar day"); "~258°C (464°F)" ("Temperature swing between sunlit areas (54°C) and shadowed craters (−203°C)"). (The swing between 54 °C and −203 °C is 257 °C; the page prints ~258 °C.)

Questions to explore (exact): "How thick must regolith shielding be to protect crews? How will your process work in vacuum, extreme temperatures, and 1/6 gravity? How much energy, autonomy, and Earth-supplied material does it need? How will rocket plumes and dust affect nearby structures?"

Linked sources: MMPACT Project: Overview and Status (2022), NTRS 20220013524, https://ntrs.nasa.gov/citations/20220013524; Moon to Mars Habitation Considerations (2022), NTRS 20220000524, https://ntrs.nasa.gov/citations/20220000524; Lunar Site Selection (2023), https://www.nasa.gov/wp-content/uploads/2024/01/lunar-site-selection.pdf; Moon Base User’s Guide (2026) (URL above); Moon Base Systems: Habitation, https://www.nasa.gov/moonbase-systems/; Lunar Surface Technology: Construction, https://www.nasa.gov/lunar-surface-technology/; Infrastructure Pilot Excavator (IPEx), https://www.nasa.gov/ipex/; ARMADAS Robotic Assembly, https://www.nasa.gov/automated-reconfigurable-mission-adaptive-digital-assembly-systems-armadas/; The Lunar South Pole Region, https://www.nasa.gov/reference/moonbase-environment/.

Relevance to LunarHaul: roads and landing pads are named NASA construction targets ("robotic systems prepare landing pads, berms, roads, and foundations"), which supports the road-segment model in P2.

### 3.6 Life-Support Systems (https://moonbasechallenge.org/life-support-systems/)

Challenge statement: "Design closed-loop environmental control and life support systems (ECLSS) that supply oxygen, process water, regulate atmosphere, manage waste, and maintain stable living conditions for astronauts." Planning text: Phase Two (2029–2032) "Initial pressurized modules demonstrate early life-support capabilities; the JAXA pressurized rover supports two astronauts in a shirt-sleeve environment." Phase Three (2032+) "Long-duration habitats with airlocks, resupplied by logistics deliveries of up to eight metric tons per 28-day mission." Local resources: "VIPER (landing 2027 on Blue Origin’s Blue Moon MK1) will map water ice in permanently shadowed craters."

| # | Technology | What the page says | Numbers given | Link |
|---|---|---|---|---|
| 01 | Core functions | "atmosphere control and supply, air revitalization (CO₂ and trace- contaminant removal), temperature and humidity control, water recovery, waste management, and fire detection and suppression." | "Each crew member needs about 4 liters of water a day."; Sabatier reactor "out of service since 2017" | https://www.nasa.gov/centers-and-facilities/marshall/the-bare-necessities-surviving-the-rigors-of-space-travel/ |
| 02 | Open vs. closed loop | "open-loop systems rely on supplies from Earth; closed-loop systems recycle air and water to cut resupply mass." | "In 2023 the ISS reached about 98% water recovery" (it "had been about 93– 94%"); the station "recovers at most about half the oxygen in exhaled CO₂"; SCOR "aims for more than 75%" | https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station |
| 03 | Carbothermal Reduction Demonstration (CaRD) | "uses concentrated sunlight to extract oxygen from simulated regolith." | integrated test "in August 2025 (announced February 2026)" | https://www.nasa.gov/centers-and-facilities/johnson/sunlight-extracts-oxygen-from-regolith-using-solar-chemistry/ |
| 04 | Molten Regolith Electrolysis | "produces oxygen and metals from lunar soil." | December 2024 test: "25 kg of simulant at about 1,700°C (3,100°F) for more than 12 hours, including 9 hours of continuous electrolysis, and gas analysis measured up to 80% oxygen by volume in the output stream"; goal "from TRL 3 to TRL 4" | https://www.nasa.gov/general/nasa-kennedy-to-develop-tech-to-melt-moon-dust-extract-oxygen/ |
| 05 | International Space Station | "NASA’s testbed for maturing exploration-class life support." | urine processor recovery cut "to about 75%" by calcium; "A distillation assembly rated for 4,380 hours lasted 5,394 hours before wearing out in 2015"; Thermal Amine Scrubber (2019), Four Bed CO₂ Scrubber (2021), Brine Processor (2021) | https://www.nasa.gov/humans-in-space/space-station-teaches-nasa-valuable-lessons-about-life-support-systems/ |

By the numbers: "7 days" ("First Artemis surface stay (Artemis IV, 2028), supported mainly by open-loop life support"); "30 days" ("Planned crew support for two astronauts in the pressurized rover"); "8,000 kg" ("Phase Three cargo goal per 28-day mission"); "1/6" ("Lunar gravity compared with Earth’s — changes how fluids and gases separate in hardware").

Questions to explore (exact): "What consumables does each crew member need per day? What percentage of water and oxygen will your system recover? How will crews repair it, and how will you keep dust out of the cabin air? How does the system stay safe while the base is uncrewed between missions?"

Linked sources: Reduced-Pressure ECLSS Architectures, NESC (2026), NTRS 20260003925, https://ntrs.nasa.gov/citations/20260003925; ISS as a Testbed for Exploration ECLSS (2023), NTRS 20230009137, https://ntrs.nasa.gov/citations/20230009137; Exploration Lessons Learned from the Space Station (2023), https://www.nasa.gov/wp-content/uploads/2024/01/exploration-lessons-from-the-international-space-station.pdf; Lunar Logistics Drivers and Needs (2023), https://www.nasa.gov/wp-content/uploads/2024/01/lunar-logistics-drivers-and-needs.pdf; Moon Base Systems: Habitation, https://www.nasa.gov/moonbase-systems/; Pressurized Rover, https://www.nasa.gov/suits-and-rovers/pressurized-rover/; Sunlight Extracts Oxygen from Regolith (CaRD) (URL as in row 03); VIPER: Mapping Lunar Water Ice, https://science.nasa.gov/mission/viper/; Lunar Surface Technology: ISRU, https://www.nasa.gov/lunar-surface-technology/.

Relevance to LunarHaul: "logistics deliveries of up to eight metric tons per 28-day mission" and "8,000 kg" are the page's demand figure for the cargo that P1 must move.

---

## 4. Literature by topic

### 4.0 How the search was done

- Google Scholar. The required start URL https://scholar.google.com/scholar?as_sdt=2007&q=Moon+Base&hl=en returned HTTP 429 and a "Our systems have detected unusual traffic from your computer network" page on three attempts between 02:01 and 02:45 UTC on 5 December 2026 (the evening of 4 December local time; the first block is stamped 2026-12-05T02:01:50Z by the page itself). No Google Scholar results could be recorded.
- Semantic Scholar API returned "429 Too Many Requests" on every attempt without an API key. Not used.
- Used instead: OpenAlex API (relevance search, 2019 to 2026 filter unless stated; cited-by counts below are OpenAlex counts on 2026-12-04), arXiv API, Crossref API, and publisher or repository pages for open-access full text. NASA ADS and IEEE Xplore were not queried.
- Full text opened and read in whole or in part (at least the sections quoted): 13 papers and 4 NASA documents; the "Read" column says how much. Everything else is "abstract only" or "title only".
- OpenAlex returns many non-reviewed Zenodo, SSRN and student items for lunar topics. I left them out unless stated.

Substitute for the first two pages of Google Scholar: the first 20 OpenAlex results for the query "Moon Base", all years, ranked by relevance.

| # | Title | Authors | Year | Venue | Cited by | DOI | Type |
|---|---|---|---|---|---|---|---|
| 1 | How to build a Moon base | Elizabeth Gibney | 2018 | Nature | 60 | doi:10.1038/d41586-018-07107-4 | article |
| 2 | Principles for a practical Moon base | Brent Sherwood | 2019 | Acta Astronautica | 60 | doi:10.1016/j.actaastro.2019.04.018 | article |
| 3 | The Influence of Moon-Based Sensor’s Location on Moon-Based Earth Observation | Guozhuang Shen; Huadong Guo; Guang Liu; Lu Zhang | 2019 | IEEE International Geoscience and Remote Sensing Symposium (IGARSS) | 1 | doi:10.1109/igarss.2019.8900308 | conference-paper |
| 4 | NASA's plans for Moon base | Sarah Zielinski | 2006 | Eos | 4 | doi:10.1029/2006eo520003 | article |
| 5 | The Role and Functions of an Analog Moon Base | Joseph A. Angelo | 1988 | (no venue listed) | 1 | no DOI | article |
| 6 | Degradation of the lunar vacuum by a moon base | Geoffrey A. Landis | 1990 | Acta Astronautica | 17 | doi:10.1016/0094-5765(90)90110-7 | article |
| 7 | Propose Moon Base | (no author listed) | 1959 | The Science News-Letter | 0 | doi:10.2307/3940408 | article |
| 8 | Moon Base and Beyond | Philip Robert Harris | 2013 | Space Policy | 0 | doi:10.1016/j.spacepol.2013.10.006 | book-review |
| 9 | Moon-based Earth observation: scientific concept and potential applications | Huadong Guo; Guang Liu; Yixing Ding | 2017 | International Journal of Digital Earth | 85 | doi:10.1080/17538947.2017.1356879 | article |
| 10 | Establishing a Moon Base and Exploring the Universe | Herbert F. Mataré | 2004 | (no venue listed) | 1 | no DOI | article |
| 11 | Building a Moon Base with Water | Garrick Ramsey Holmes | 2025 | Zenodo (CERN European Organization for Nuclear Research) | 0 | doi:10.5281/zenodo.17741651 | dataset |
| 12 | A Moon Base with Active Radiation Shielding | Giancarlo Genta; Carlo Caldera; Carlo Luigi Ostorero; Marco Peroni et al. | 2018 | PORTO@Iris | 3 | no DOI | conference-paper |
| 13 | Project moon base science | Stephen Cass | 2019 | IEEE Spectrum | 1 | doi:10.1109/mspec.2019.8747311 | article |
| 14 | Solenoid moon-base concept | Marco Peroni | 2017 | AIAA SPACE and Astronautics Forum and Exposition | 1 | doi:10.2514/6.2017-5205 | conference-paper |
| 15 | Three steps to a moon base | Eliza Strickland | 2019 | IEEE Spectrum | 0 | doi:10.1109/mspec.2019.8747309 | article |
| 16 | Best Spot for Moon Base | (no author listed) | 1962 | The Science News-Letter | 0 | doi:10.2307/3944392 | article |
| 17 | The Moon Base as a Commercial Hub | Carlos Manuel Entrena Utrilla | 2018 | Space and society | 0 | doi:10.1007/978-3-030-01000-3_25 | book-chapter |
| 18 | How to build a moon base | Ian Whittaker; Gareth D. Dorrian | 2019 | The Conversation | 0 | doi:10.64628/ab.ckx3c99pp | other |
| 19 | The moon base in science courses | Volker B. E. Thomsen | 1998 | The Physics Teacher | 0 | doi:10.1119/1.1539794 | article |
| 20 | A Moon Base/Mars Base Transportation Depot | P.W. Keaton | 1985 | (no venue listed) | 13 | no DOI | conference-paper |

Reading of this list: the bare phrase "Moon Base" returns magazine pieces, 1950s to 1990s items, Moon-based Earth observation, and habitat and life-support concept papers. Of the 2019 to 2026 hits, the ones nearest to our subject are Sherwood (2019), "Principles for a practical Moon base", Acta Astronautica, doi:10.1016/j.actaastro.2019.04.018 (cited by 60; title only, paywalled) and Kaschubek, Killian and Grill (2021), "System analysis of a Moon base at the south pole: Considering landing sites, ECLSS and ISRU", Acta Astronautica, doi:10.1016/j.actaastro.2021.05.004 (cited by 46; title only). None concerns surface traffic, logistics markets or vehicle protocols. Topic searches were needed.

### 4.1 Lunar surface logistics, cargo handling, supply chain and campaign logistics

What is known

- Demand. NASA forecasts "2,500 to 10,000 kg per year" of cargo to the surface with "occasional large cargo deliveries of up to 15,000 kg" (Lunar Surface Cargo, 2024, full text). Surface relocation needs are "1,000 to 15,000 kg per asset for ranges of 50 to 5,000 m", with "Lander blast ejecta constraints (>1,000 m)" as one cause of the distance (Lunar Mobility Drivers and Needs, 2024, full text). The Moon Base User's Guide (2026) plans ~4,000 kg, ~60,000 kg and ~150,000 kg of payload to the surface in Phases 1, 2 and 3.
- Earth-to-Moon campaign logistics is a mature optimisation field (network flow and mixed-integer programs). It stops at the lander: I found no campaign model that includes the surface leg from lander to point of use.
- Surface cargo handling is at the stage of concept papers and one field test with one rover.

Best papers

| Citation | Method | Key number (and where it is stated) | Read |
|---|---|---|---|
| Ho, K. (2024). Space Logistics Modeling and Optimization: Review of the State of the Art. Journal of Spacecraft and Rockets, 61(5), 1417–1427. doi:10.2514/1.A35982 (preprint arXiv:2306.01107) | Review, sorted by application question and by method (network flow, inventory, sparing) | No single figure. The preprint text contains no section on surface logistics: a search of the full text for "surface logistics", "surface mobility" and "rover" found one hit, in the reference list | Abstract, and keyword search of the arXiv full text |
| Gollins, N., & Ho, K. (2024). Hierarchical Framework for Space Exploration Campaign Schedule Optimization. Journal of Spacecraft and Rockets, 61(5), 1146–1164. doi:10.2514/1.A35828 (arXiv:2308.00632) | Two levels: an evolutionary algorithm searches campaign schedules; each schedule is scored by "a time-expanded multicommodity flow mixed-integer linear program"; Artemis case studies | Method paper; no headline number in the abstract | Abstract only |
| Chen, H., Sarton du Jonchay, T., Hou, L., & Ho, K. (2021). Multifidelity Space Mission Planning and Infrastructure Design Framework for Space Resource Logistics. Journal of Spacecraft and Rockets, 58(2), 538–551. doi:10.2514/1.A34666 (arXiv:1910.04265) | Joint optimisation of ISRU infrastructure and logistics network at two levels of commodity detail | Method paper; applied to "a multimission lunar exploration campaign" | Abstract only |
| Bienhoff, D., Dyke, S., Iacomini, C. S., Kobrick, R. L., Lordos, G. C., Moses, R. W., Neal, C. R., & O'Hara, B. (2026). Lunar surface exploration and development: logistics beyond crew mobility. Space and Planetary Resources, 2, 21. doi:10.1007/s44461-026-00025-8 | Position paper of the AIAA Lunar Surface Exploration and Development Task Force | Early logistics need "1,000 to 3,000 kg for 28 person-day surface missions"; LTV capacity "two suited astronauts plus 400 kg of cargo. An optional trailer may allow an additional 800 kg"; "the next critical step ... is to enable the ability to move 4,000 – 6,000 kg"; habitats "12,000 – 15,000 kg"; "deliver 10,000 – 100,000 kg of propellants to reusable landers" | Full text (open access) |
| Krawciw, A., Olmedo, N. A., Rehmatullah, F., Desjardins-Goulet, M., Toupin, P., & Barfoot, T. D. (2026). Lunar Rover Cargo Transport: Mission Concept and Field Test. IEEE Transactions on Field Robotics, 3, 162–176. doi:10.1109/TFR.2026.3652156 (arXiv:2601.03371) | Field test of Lidar Teach and Repeat on a one-tonne rover at the Canadian Space Agency analogue terrain, two weeks; taught network of paths, autonomous cargo pickup and delivery | Lander-to-habitat distance "currently estimated at 5 km"; rover "unloaded mass of 800 kg and can carry up to 300 kg at a maximum velocity of 13 km/h", batteries "12 kWh at 96V"; latching needs "±7.5 cm longitudinally and ±10 cm laterally"; "RMS path-tracking error at the GPS is 0.142 m and the maximum is 0.472 m" | Full text (arXiv) |
| Akin, D. L. (2023). Developing an Integrated Logistics Infrastructure for Lunar Surface Habitats. International Conference on Environmental Systems (ICES), July 2023. doi:10.32865/2346/94800 | Concept study of logistics element sizes, lander offloading and transport | ISS resupply is "6-8 dedicated cargo missions per year for a cumulative annual cargo mass of approximately twenty metric tons"; transport "up to a kilometer from the landing site to the base" | Abstract only |

Also relevant: Dyke et al. (2026), "Lunar surface exploration and development: ports and meeting the challenge of reusable surface access", Space and Planetary Resources, 2, 15, doi:10.1007/s44461-026-00023-w (abstract only): a lunar port offers "a reusable landing and launch pad (LLP), the ability to offload and onload cargo, and protection of nearby assets", and "the information needed to reliably design and construct such structures for repeated use is not now available."

What remains open

- No published model of the surface leg as a system: how many haulers of what capacity are needed for a given landing cadence, how jobs queue, and how lander keep-out distances (>1,000 m) and the 5 km haul change throughput.
- No published treatment of several owners sharing the surface haul capacity, although NASA's User's Guide speaks of "Fostering a marketplace for lunar logistics" and "shared systems for ... logistics".
- Offloading from tall landers and cargo interfaces are open hardware problems (Bienhoff et al.; NASA Lunar Mobility white paper: "A stated capability for mass relocation means little if the interfaces between the mobility element and the cargo are incompatible.").

### 4.2 Multi-robot task allocation and market or auction based coordination for planetary surfaces

What is known

- NASA's CADRE flight demonstration plans team autonomy with three rovers. Its planner is "a centralized-planning, distributed-execution paradigm" with leader election, not a market (Rabideau et al., 2025). All rovers have one owner.
- Auctions among lunar robots of different owners have been proposed and prototyped in simulation by one group (University of Luxembourg), for mapping tasks, with a blockchain as the shared record.
- Field tests of heterogeneous robot teams in lunar analogue sites exist and report integration and networking lessons.

Best papers

| Citation | Method | Key number (and where it is stated) | Read |
|---|---|---|---|
| Baima, R. L., Chovet, L., Hartwich, E., Bera, A., Sedlmeir, J., Fridgen, G., & Olivares-Mendez, M. A. (2024). Trustful Coopetitive Infrastructures for the New Space Exploration Era. Proc. ACM Symposium on Applied Computing (SAC '24, April 8–12, 2024, Avila, Spain), 612–621. doi:10.1145/3605098.3635887 (arXiv:2402.06014) | Requirements and architecture for robots of competing stakeholders: "a descending-price auction mechanism for robots to allocate mapping tasks", map data traded as NFTs on a distributed ledger, ROS 2 and Gazebo prototype with two robots | "the average bandwidth usage during uploads was less than 5 MB over 4 seconds, with a median of 4.7 MB"; "The time required for uploading maps and conducting sales transactions was approximately 10 seconds, with a median of 9 seconds." The smart contract was not implemented: "All communication flows, except for the smart contract, have been implemented". The paper names fake low bids as a threat and suggests bidder reputation | Full text (arXiv) |
| Chovet, L., Baima, R. L., Bera, A., Olivares-Mendez, M. A., & Fridgen, G. (2024). Coopetitive Lunar Mapping: A distributed non-proprietary Multi-Robot Coordination using Blockchain-based Cost Optimisation. IEEE International Conference on Automation Science and Engineering (CASE), 1276–1282. doi:10.1109/CASE59546.2024.10711434 | Single-item auctions in which each robot prices a mapping job with its own cost function; Algorand blockchain and ROS 2; Gazebo lunar scene | "our system outperforms traditional random task allocation methods by 17.5% on average"; the simulation has "2 robots owned by 2 companies" | Full text (author copy, orbilu.uni.lu) |
| Rabideau, G., Russino, J. A., Branch, A., Dhamani, N., Vaquero, T., Chien, S., de la Croix, J.-P., & Rossi, F. (2025). Planning, Scheduling, and Execution on the Moon: The CADRE Technology Demonstration Mission. Proc. AAMAS 2025, 1727–1735. doi:10.65109/ilfn7216 (arXiv:2502.14803) | Distributed planning, scheduling and execution; leader election; keeps each robot's "thermal and power resources ... within prescribed bounds" and respects "ground-prescribed sleep-wake cycles" | "a team of four agents, including three mobile rovers" and a base station | Abstract and parts of the full text |
| de la Croix, J.-P., Rossi, F., Brockers, R., et al. (2024). Multi-Agent Autonomy for Space Exploration on the CADRE Lunar Technology Demonstration. IEEE Aerospace Conference, 1–14. doi:10.1109/AERO58975.2024.10521425 | Autonomy architecture for multi-agent coordination and single-agent driving | Cited by 57 (OpenAlex) | Abstract only (paywalled) |
| Oberacker, D., Richter, J., Arm, P., et al. (2026). MOSAIC: Modular Supervised Autonomy for Intelligent Coordination of Heterogeneous Robotic Teams. IEEE Transactions on Field Robotics, 3, 637–664. doi:10.1109/TFR.2026.3710657 (arXiv:2601.23038) | Task allocation by robot capability over "Points of Interest"; lunar prospecting analogue field test with five robots and one operator | "Despite the complete failure of one robot during the mission, the team completed 82.3% of assigned tasks at an Autonomy Ratio of 86%, while the operator workload remained at only 78.2%." | Abstract; lessons section of the arXiv full text |
| Martinez Rocamora, B., Kilic, C., Tatsch, C., Pereira, G. A. S., & Gross, J. N. (2023). Multi-robot cooperation for lunar In-Situ resource utilization. Frontiers in Robotics and AI, 10, 1149080. doi:10.3389/frobt.2023.1149080 | Simulated robots that search for, excavate and transport resources in the NASA Space Robotics Challenge Phase 2; cooperative task planning, rover-to-rover docking | "sixth place among all participants of the challenge" | Abstract only |

Also relevant: Sakamoto, Bonardi and Kubota (2020), "A Routing Framework for Heterogeneous Multi-Robot Teams in Exploration Tasks", IEEE Robotics and Automation Letters, 5(4), 6662–6669, doi:10.1109/LRA.2020.3016285 (abstract only; routing as a Generalized Team Orienteering Problem). Baima, Chovet, Sedlmeir, Fridgen and Olivares-Mendez (2024), "Designing Trustful Cooperation Ecosystems is Key to the New Space Exploration Era", ICSE-NIER '24, doi:10.1145/3639476.3639760 (arXiv:2402.06036; abstract only), which states the blockchain weaknesses plainly: "increased energy consumption, low throughput, and full transparency through redundancy". Mishra et al. (2026), "Distributed Multi Robot Lunar Cargo Transportation via Phase Decomposed Reinforcement Learning", arXiv:2607.00160 (preprint, not peer reviewed; abstract only): several robot units lift, carry and place one payload, tested at a JAXA facility. The Baima paper cites Dias, Zlot, Kalra and Stentz (2006), "Market-Based Multirobot Coordination: A Survey and Analysis", as the base reference for market methods; I did not open it.

What remains open

- No auction for cargo hauling. The published multi-owner auctions allocate mapping cells, in simulation, with 2 robots.
- No analysis of incentives (truthful bidding, collusion, default) for lunar robots; Baima et al. list it as future work.
- No auction that prices physical limits specific to the Moon: battery state, moving shadow, slopes, lander keep-out windows, shared road capacity.
- No comparison of a market against a central planner (as in CADRE) on the same lunar scenario.

### 4.3 Traffic management for surface vehicles; roads, compaction and sintering; dust from wheels and plumes; ejecta distances

What is known

- Lander plumes. Ejecta leave at "hundreds to thousands of meters per second", with some particles likely "exceeding the lunar escape velocity of 2.38 km s−1" (Anderson et al., 2026; reference marks omitted). Apollo 12 sandblasted Surveyor III "located 180 m away" (same paper). A revised erosion model gives "between 11 and 26 t" of soil blown per Apollo landing, "4 to 10 times higher than the previous estimate" of 2.6 t (Metzger, 2024, part 2). Chang'e-5 imagery shows an ascent blast zone of "∼3,400 m2 in total", "nearly twice larger than that of the landing blast zone" (Qiao et al., 2023, abstract).
- Separation distances proposed in the literature and by NASA do not agree: a "previously proposed base-landing zone separation of 200 m", "though others have suggested that landing zones should be up to 2 or 3 km away from sensitive equipment" (Anderson et al., 2026; reference marks omitted); "Lander blast ejecta constraints (>1,000 m)" (NASA Lunar Mobility white paper, 2024).
- Landing pads and roads. Sintering or melting regolith is the leading route; the ESA PAVER project made interlocking tiles by laser melting. A cost model exists for pads, not for roads.
- Wheel dust. Apollo video analysis and new vacuum experiments exist, and reviews state that vehicle traffic raises dust, but I found no published dust emission rate per kilometre driven and no model of dust deposition on base equipment from routine rover traffic.
- Traffic rules. I found one three-page conference paper on regulating lunar surface traffic (policy, not algorithms) and nothing on scheduling or reserving road segments for lunar vehicles.

Best papers

| Citation | Method | Key number (and where it is stated) | Read |
|---|---|---|---|
| Metzger, P. T. (2024). Erosion rate of lunar soil under a landing rocket, part 2: Benchmarking and predictions. Icarus, 417, 116135. doi:10.1016/j.icarus.2024.116135 (arXiv:2403.18584); and part 1: Identifying the rate-limiting physics. Icarus, 417, 116136. doi:10.1016/j.icarus.2024.116136 (arXiv:2403.18583) | Erosion-rate equation from reduced-gravity experiments, calibrated on the optical density of blowing soil in an Apollo landing | "The new estimate of eroded soil during Apollo landings is 11 to 26 t, which is 4 to 10 times higher than prior estimates."; "a factor of 2.6 uncertainty in the total mass". Part 1 opens: "to deconflict lunar operations we must understand the sandblasting damage from rocket exhaust blowing soil" | Part 2 full text (arXiv); part 1 abstract |
| Anderson, S. L., Saxena, P., & Metzger, P. T. (2026). Mitigating plume surface interactions using lunar craters. npj Space Exploration. doi:10.1038/s44453-026-00045-w | Ballistic trajectories of ejecta from the centres of 238 small craters ("<1.5 km"); looks for shielded "umbrella zones" | Crater radii studied "from 65 m to 630 m"; "the 100 m landing precision required for the Artemis program"; separation figures quoted above | Full text (open access) |
| Qiao, L., Hess, M., Xu, L., Wöhler, C., Head, J. W., Chen, J., Wang, Y., Bugiolacchi, R., et al. (2023). Extensive Lunar Surface Disturbance at the Chang'e-5 Mission Landing Site: Implications for Future Lunar Base Design and Construction. Journal of Geophysical Research: Planets, 128(6), e2022JE007730. doi:10.1029/2022JE007730 | Photometric analysis of surface and orbital images before and after landing and liftoff | Final disturbed surface: "a central main zone (∼2,300 m2) surrounded by a marginal diffuse zone (∼15,300 m2)"; future large landers "may cause significant lunar surface disturbances over an area of square kilometers" | Abstract only (publisher blocked the PDF) |
| Metzger, P. T., & Autry, G. (2023). The Cost of Lunar Landing Pads with a Trade Study of Construction Methods. New Space, 11(2), 94–123. doi:10.1089/space.2022.0015 (arXiv:2205.00378) | Cost trade study of pad construction methods including transport cost and programme delay cost | "the Artemis Basecamp could build a landing pad with a budgeted line-item cost of $229M assuming ... $300K/kg. It drops to $130M when the transportation cost drops further to $100K/kg, or to $47M if transportation costs fall below $10K/kg"; "microwave sintering is currently the most favorable method to build the inner, high temperature zone"; pad zones: the paper says earlier work used an inner radius of 5 m and an outer radius of 20 m for the plume of a 40 t lander, and that here "7 m has been added to each radius" | Full text (arXiv), abstract and section 2 |
| Ginés-Palomares, J.-C., Fateri, M., Kalhöfer, E., Schubert, T., Meyer, L., Kolsch, N., Brandić Lipińska, M., Davenport, R., et al. (2023). Laser melting manufacturing of large elements of lunar regolith simulant for paving on the Moon. Scientific Reports, 13, 15593. doi:10.1038/s41598-023-42008-1 | ESA PAVER project: CO2 laser ("maximum power of 12 kW and spot diameter up to 100 mm") melting EAC-1A simulant into interlocking tiles "approximately 250 × 250 mm" | "The compressive strength of the samples varied between 216.29 and 56.19 MPa with a mean value of 93.97 MPa, with standard deviation of 55.88 MPa."; a Fresnel lens "of approximately 2.37 m2" is estimated for a solar version. Motivation stated in the abstract: "the suspended dust generated when lunar rovers move across the lunar soil is a significant risk for lunar missions" | Full text (open access) |
| Kim, K., Li, B., & Wang, Y. (2025). Lunar Surface Space Traffic Management: Considerations for Future Regulations. Space Policy, Sustainability and Legal Aspects, IAF Global Space Exploration Conference (GLEX 2025), New Delhi, 243–245. doi:10.52202/080562-0026 | Policy paper, three pages; first author's affiliation is ispace, inc. (Crossref record) | None available | Title and metadata only; no abstract online |

Also relevant.
Roads and pads: Farries, Visintin, Smith and van Eyk (2021), "Sintered or melted regolith for lunar construction: state-of-the-art review and future research directions", Construction and Building Materials, 296, 123627, doi:10.1016/j.conbuildmat.2021.123627 (cited by 189; title only, paywalled).
Plume reviews: Watkins, Metzger, Mehta, Han, Prem, Sibille, Dove, Jolliff, et al. (2021), "Understanding and Mitigating Plume Effects During Powered Descents on the Moon and Mars", Bulletin of the AAS, 53(4), doi:10.3847/25c2cfeb.f9243994 (abstract only), whose first recommendation is "to include dedicated descent imagers on every surface mission so that PSI can be directly recorded and reviewed by ground teams" and second "to make all data related to PSI effects publicly accessible"; Jimenez Cuesta, Davies, Worrall, Cammarano and Zare-Behtash (2024), "Plume-surface interactions: A review of experimental work", Acta Astronautica, 226, 892–912, doi:10.1016/j.actaastro.2024.09.021 (abstract only).
Wheel dust: Hsu and Horányi (2012), "Ballistic motion of dust particles in the Lunar Roving Vehicle dust trails", American Journal of Physics, 80(5), 452–456, doi:10.1119/1.3699957 (abstract only; older than 2019; Apollo 16 video used to estimate dust velocity); Matsuura, Kawamura, Noda, Tanishima and Fujioka (2026), "Behavior Analysis of Charged Lunar Regolith Simulants Lifted by Metal Wheel in Vacuum Environment", IEEE Aerospace Conference, 1–11, doi:10.1109/AERO66936.2026.11519912 (abstract only; vacuum tests and discrete-element simulation for the pressurized rover; the abstract gives no lofting rate); Horányi, Szalay and Wang (2024), "The lunar dust environment: concerns for Moon-based astronomy", Philosophical Transactions of the Royal Society A, 382(2271), 20230075, doi:10.1098/rsta.2023.0075 (abstract only): "rocket firings during landings and take-offs, pedestrian and motorized vehicle traffic will also liberate copious amounts of dust".
Measured on the Moon in 2025 (from the challenge page, section 3.3): the plume "began disturbing the surface at about 15 m" altitude during the Blue Ghost landing.

What remains open

- A keep-out rule for surface traffic during landings and ascents: radius and duration as functions of lander mass and distance. Published separation figures range from 200 m to 2 or 3 km and none is expressed as a time window.
- A dust source term for wheels (mass lofted per kilometre as a function of speed and wheel load) and its deposition on arrays and radiators. The LDES instrument (section 3.3) is meant to measure deposition but had not flown when the challenge page was written.
- Road wear and compaction under repeated passes: the searches "lunar regolith compaction trafficability repeated wheel passes rutting" and "regolith road wear rover traffic maintenance lunar base unpaved" returned no relevant paper.
- Any lunar surface traffic management method. The only item found is the GLEX 2025 policy paper.

### 4.4 Lunar surface communications networks, LunaNet interoperability, lunar PNT and lunar time

What is known

- Architecture. NASA wants a 3GPP (LTE/5G) based surface network and LunaNet standards across providers (Edwards et al., 2023; NASA LunaNet page). One cellular network has run on the Moon, for "about 25 minutes" (challenge page, section 3.2).
- Coverage. Terrain-aware propagation studies of the south pole now exist; they are simulations, with no measured lunar surface-to-surface propagation data behind them.
- Mesh and middleware. Analogue tests show which ROS 2 middleware copes with a moving mesh.
- DTN has been tested in lunar orbit (Korea Pathfinder Lunar Orbiter).
- PNT. LunaNet defines a shared navigation signal; with few satellites, a terrain model helps a rover: "a 3-sigma position accuracy of less than 10 m" (Melman et al., 2022). Rover-to-rover radio ranging has been shown in an analogue mission.
- Time. A clock on the Moon runs fast relative to one on Earth by "56.02 microseconds per day" (Ashby and Patla, 2024, arXiv abstract); several definitions of a lunar reference time are under discussion (Bourgoin et al., 2026).

Best papers

| Citation | Method | Key number (and where it is stated) | Read |
|---|---|---|---|
| Edwards, B. L., Wagner, R. S., Zemba, M. J., Millard, W. P., Braham, S. P., Gifford, K. K., & Somerlock, O. F. (2023). 3GPP Mobile Telecommunications Technology on the Moon. IEEE Aerospace Conference, 1–12. doi:10.1109/AERO55745.2023.10115746 | NASA architecture paper on using 3GPP 5G for lunar surface communications and navigation | No figure in the abstract; cited by 24 | Abstract only (paywalled) |
| Santorelli, C. J., & Wyglinski, A. M. (2026). LunarRF: A Terrain-Aware Propagation Engine and Pole-Wide 3GPP Surface Coverage Atlas of the Lunar South Pole. arXiv:2610.34554 (preprint, not yet peer reviewed) | GPU viewshed plus ITU-R P.1812 propagation from "11,827 candidate masts" on the LOLA elevation model, 20 m cells south of 80°S, bands 1.8 to 25.375 GHz | "With every candidate active, 90.5% of the disc is coverable at 1.8 GHz, 59% at 5.855 GHz and 10% at 25.375 GHz, or 84, 43 and 5% after the measured 3-4 dB engine optimism."; "The nine current Artemis regions are 85-99% coverable at 1.8 GHz and 22-85% at 5.855 GHz." | Abstract only |
| Adebowale, Q. R., & Ostermann, S. (2026). Sub-6-GHz 5G Large-Scale Path Loss Model for Shoemaker Rim F: Sensitivity to Transmitter Antenna Pattern. Telecom, 7(1), 21. doi:10.3390/telecom7010021 | 3D ray tracing at 5.855 GHz on a lunar elevation map; close-in and floating-intercept path-loss fits | "a path loss exponent of 2.5378" (dipole to dipole) and "4.3280" (omni to dipole) | Abstract only |
| Chovet, L., Garcia, G. M., Bera, A., Richard, A., Yoshida, K., & Olivares-Mendez, M. A. (2025). Performance Comparison of ROS2 Middlewares for Multi-robot Mesh Networks in Planetary Exploration. Journal of Intelligent & Robotic Systems, 111, 18. doi:10.1007/s10846-024-02211-2 | Field comparison of FastRTPS, CycloneDDS and Zenoh over a mesh with changing topology | Qualitative: "highlights Zenoh as a potential solution ... showing a reduced delay, reachability, data overhead and CPU usage"; cited by 34 | Abstract only |
| Melman, F. T., Zoccarato, P., Orgel, C., Swinden, R., Giordano, P., & Ventura-Traveset, J. (2022). LCNS Positioning of a Lunar Surface Rover Using a DEM-Based Altitude Constraint. Remote Sensing, 14(16), 3942. doi:10.3390/rs14163942 | Covariance analysis of an extended Kalman filter using relay-satellite ranging plus terrain-model altitude | "a 3-sigma position accuracy of less than 10 m can be obtained"; a position solution "in case of only 3 visible satellites" | Abstract only |
| Ashby, N., & Patla, B. R. (2024). A Relativistic Framework to Estimate Clock Rates on the Moon. The Astronomical Journal. doi:10.3847/1538-3881/ad643a (preprint arXiv:2402.11150 under the title "A Relativistic Framework to Establish Coordinate Time on the Moon and Beyond") | General-relativistic clock comparison between the Earth's geoid and the Moon | "A clock near the Moon's equator ticks faster than one near the Earth's equator, accumulating an extra 56.02 microseconds per day over the duration of a lunar orbit." (abstract of the arXiv version) | Abstract only |

Also relevant.
Lunar time: Bourgoin, Defraigne and Meynadier (2026), "Lunar reference timescale", Metrologia, 63, 015003, doi:10.1088/1681-7575/ae2c03 (full text, open access; reviews options for a lunar reference timescale and its traceability to UTC; a table in the paper lists for the Moon a mean rate of "−2.7µs d−1" for a surface clock against the body's coordinate time and "58.7µs d−1" for that coordinate time against Terrestrial Time); Kopeikin and Kaplan (2024), "Lunar time in general relativity", Physical Review D, 110, 084047, doi:10.1103/PhysRevD.110.084047 (abstract only; a conversion "achieving a precision of several nanoseconds").
PNT: Giordano, Swinden, Gramling, Crenshaw, et al. (2023), "LunaNet Position, Navigation, and Timing Services and Signals, Enabling the Future of Lunar Exploration", Proc. ION GNSS+ 2023, doi:10.33012/2023.19345 (abstract only); Pöhlmann, Staudinger, Zhang and Dammann (2025), "Radio Localization for Robotic Planetary Exploration: Lessons Learned from a Space-Analogue Mission", Journal of Intelligent & Robotic Systems, 111, 99, doi:10.1007/s10846-025-02296-3 (abstract only; round-trip-time and direction-of-arrival ranging between two rovers on Mt Etna; "estimation biases as the main error source").
DTN: Kim, Han and Har (2024), "Operational Tests for Delay-Tolerant Network between the Moon and Earth Using the Korea Pathfinder Lunar Orbiter in Lunar Orbit", Electronics, 13(15), 3088, doi:10.3390/electronics13153088 (abstract only; "the first-ever test of delay-tolerant network (DTN) technology for satellites in lunar orbit": message, file and video transfer); Rimani, Mascolo and Fraire (2021), "A parametric data handling evaluation framework for autonomous lunar networks", CEAS Space Journal, 14, 365–376, doi:10.1007/s12567-021-00390-4 (abstract only).
From the challenge page (section 3.2): GPS and Galileo signals were used "up to about 391,000 km" and gave "the first navigation fix on the lunar surface on March 3" 2025.

What remains open

- Measured surface-to-surface radio propagation on the Moon. All coverage results above are simulations.
- The application layer between vehicles. LunaNet and 3GPP give links, routing, a navigation signal and alerts; I found no published message set for vehicle position, intent or right of way (see 4.6 and 5 (vi)).
- Time distribution to surface vehicles when no relay satellite is in view, and its integrity. At about 56 µs per day of drift against Earth time, a common surface time base is needed for any reservation scheme; I found no paper on rover-to-rover time transfer.
- DTN on the lunar surface between rovers has not been reported; the lunar test was in orbit.

### 4.5 Rover energy: night survival, mobile charging, power beaming, shadow-aware path planning

What is known

- Requirements. LTVs must survive "up to 150 hours in shadow"; solar towers "up to 96 hours of darkness" (challenge pages, sections 3.1 and 3.4).
- Planning for one solar rover in space and time over the moving shadow map is well developed, including risk bounds.
- Charging is studied from the power system's side (when to charge rovers so the microgrid is not overloaded) and from the hardware side (laser or optical beaming into shadow). NASA plans "demos of wireless rover charging" in Phase Two.
- Multi-vehicle energy cooperation appears only in one simulation paper (Li et al., 2025) and one preprint (Jeger et al., 2026).

Best papers

| Citation | Method | Key number (and where it is stated) | Read |
|---|---|---|---|
| Lamarre, O., Malhotra, S., & Kelly, J. W. (2024). Safe Mission-Level Path Planning for Exploration of Lunar Shadowed Regions by a Solar-Powered Rover. IEEE Aerospace Conference, 1–14. doi:10.1109/AERO58975.2024.10521136 (arXiv:2401.08558). Companion: Recovery policies for safe exploration of lunar permanently shadowed regions by a solar-powered rover. Acta Astronautica, 213, 708–724 (2023). doi:10.1016/j.actaastro.2023.09.028 | Chance-constrained planning in space and time: visit as many waypoints as possible with an upper bound on the probability of mission failure, with random faults that delay the rover; orbital terrain and illumination maps of Cabeus Crater | Method paper; the number that matters is the risk bound itself, set by the user | 2024 paper: abstract and parts of full text (arXiv). 2023 paper: title only |
| Miao, Q., & Wei, G. (2026). A Dynamic Illumination-Constrained Spatio-Temporal A* Algorithm for Path Planning in Lunar South Pole Exploration. Remote Sensing, 18(2), 310. doi:10.3390/rs18020310 | Time-dependent A* over slope, distance and hourly solar visibility; "a 1300 m × 1300 m terrain model with 5 m/pixel spatial resolution"; visibility "for November–December 2026" | "improves CSDV by 106.1% and 115.1%" against two plain A* variants and "reduces the average terrain roughness index by 17.2%" (the abstract does not expand "CSDV") | Abstract only (publisher blocked the PDF) |
| Tanaka, T. P., & Malki, H. (2024). A Deep Learning Approach to Lunar Rover Global Path Planning Using Environmental Constraints and the Rover Internal Resource Status. Sensors, 24(3), 844. doi:10.3390/s24030844 | Reinforcement learning for a resource-constrained shortest path with static, time-varying and path-dependent constraints on real lunar elevation data | No headline number in the abstract | Abstract only |
| Saha, D. (2026). Optimal Scheduling of Rover EVA Periods in Lunar Power Systems. IEEE Transactions on Aerospace and Electronic Systems, 62, 15048–15059. doi:10.1109/TAES.2026.3716213; and Saha, D., Vasquez, J. C., Guerrero, J. M., & Bazmohammadi, N. (2025). Optimal Scheduling of Rover Charging for Lunar Power Systems. IAF Space Power Symposium, 252–263. doi:10.52202/083089-0025 | Optimisation of when rovers charge and go out, against a photovoltaic-battery microgrid near the south pole | No headline number in the abstracts. The problem statement is the useful part: "Suboptimal scheduling of rover EVA periods can cause rover charging demands to overlap with high industrial power demands, potentially overloading the LPSs" | Abstracts only |
| Naqbi, M., Loranger, S., & Karabulut Kurt, G. (2025). Optical Power Beaming in the Lunar Environment. IEEE Transactions on Aerospace and Electronic Systems, 61(4), 10608–10618. doi:10.1109/TAES.2025.3563439 (arXiv:2412.14083) | T-matrix model of attenuation by lofted lunar dust plus Gaussian beam design | Qualitative result: lofted dust "significantly attenuates ground-to-ground optical power transmission in illuminated regions, thus making OPB more suitable in darker areas, such as permanently shadowed regions or during the lunar night" | Abstract only |
| Landis, G. A. (2020). Laser Power Beaming for Lunar Polar Exploration. AIAA Propulsion and Energy Forum. doi:10.2514/6.2020-3538 | Concept: laser at an illuminated crater rim beams power to a rover in permanent shadow; proposed flight demonstration | Cited by 36; no figure in the abstract | Abstract only (paywalled) |

Also relevant: Tian, Yu, Zhang, Wang, Guo, Li, Gao and Deng (2026), "Optimal laser power beaming network for powering Lunar permanently shadowed regions: a coverage–connectivity–cost trade-off", Planet, 2(1), 26008, doi:10.15302/planet.2026.26008 (abstract only; siting of laser stations with a genetic algorithm over terrain and illumination). Li, Li, Ding, Bao, et al. (2025), "Intelligent Wireless Power Scheduling for Lunar Multienergy Systems: Deep Reinforcement Learning for Real-Time Adaptive Beam Steering and Vehicle-to-Grid Energy Optimization", International Transactions on Electrical Energy Systems, doi:10.1155/etep/9877968 (abstract only; reinforcement learning for beam steering and charging priority among moving rovers; simulation). Jeger, Holt and Puck (2026), "Emergent Cooperative Thermoregulation in Lunar Swarm Robotics", arXiv:2610.31868 (preprint; abstract only): twenty small robots learn to huddle and rotate through "the 354 h lunar night"; the survival threshold is "155.6 +/- 1.3 pcm-h, where one pcm-h is 7.2 kJ of stored heat", "37% below a motionless huddle". Saha et al. (2021), "Space Microgrids for Future Manned Lunar Bases: A Review", IEEE Open Access Journal of Power and Energy, 8, 570–583, doi:10.1109/OAJPE.2021.3116674 (abstract only; cited by 71). Older base reference: Otten, N. (2018), "Planning for Sun-Synchronous Lunar Polar Roving", doctoral thesis, Carnegie Mellon University, doi:10.1184/R1/6721082 (title only; before 2019).

What remains open

- Shadow-aware planning for a fleet, where vehicles compete for the same sunlit parking spots and chargers.
- Energy exchange between vehicles (a charged hauler meeting a depleted one) or a mobile charger that follows the light. No peer-reviewed lunar study found.
- The link between routing and the power system: Saha schedules charging but takes the trips as given; the path planners take charging as given.
- Night survival for small cargo rovers without radioisotope heat.

### 4.6 Interoperability standards between vehicles of different makers, and terrestrial analogues

What is known

- In space, interoperability standards exist for docking, power, communications, avionics, robotics, thermal, life support, rendezvous and software. The International Deep Space Interoperability Standards site lists exactly "Nine Interoperability Discipline Areas": Avionics, Communications, Docking, ECLSS, Power, Rendezvous, Robotics, Thermal, Software (https://www.internationaldeepspacestandards.com/, opened 2026-12-04; latest revisions shown: Communications "B – April 2024", Docking "G – January 2026", Power "A – July 2022", others baseline 2019 to 2020). None covers surface vehicle traffic or vehicle-to-vehicle messages.
- LunaNet covers networking, navigation, "detection and information" (alerts, LunaSAR) and science (section 3.2).
- NASA states the need for more: "Establishing shared standards that support autonomy" and "standardization among robotic interfaces" (Lunar Mobility Drivers and Needs, 2024).
- On Earth, four industries have solved parts of the same problem, each with a published standard or a mature literature: mining (ISO 23725), factory and warehouse vehicles (VDA 5050), road vehicles (V2X awareness and manoeuvre messages) and airports (surface movement routing).

Best papers

| Citation | Method | Key point or number | Read |
|---|---|---|---|
| Choi, Y. (2026). A Review of ISO 23725:2024 for Smart Mining Interoperability: Implications and Implementation Pathways in Korea. Journal of the Korean Society of Mineral and Energy Resources Engineers, 63(3), 370–380. doi:10.32390/ksmer.2026.63.3.370 | Review of the standard's structure | "ISO 23725 defines standardized interfaces for real-time communication, map sharing, dispatching, and production monitoring using WebSocket-and JSON-based event-driven architectures"; it "formalizes system-level interactions between heterogeneous platforms without prescribing autonomous driving algorithms or safety requirements of individual equipment"; the motive is "high integration costs and vendor lock-in due to proprietary interfaces between Autonomous Haulage Systems (AHS) and Fleet Management Systems (FMS)" | Abstract only. I did not open ISO 23725 itself |
| Dresner, K., & Stone, P. (2008). A Multiagent Approach to Autonomous Intersection Management. Journal of Artificial Intelligence Research, 31, 591–656. doi:10.1613/jair.2502 | Reservation-based control of an intersection by software agents, going by the titles (the 2004 precursor by the same authors is "Multiagent Traffic Management: A Reservation-Based Intersection Control Mechanism", AAMAS). Paper not opened | Cited by 1,621 (OpenAlex). The base reference for reservation-based right of way | Title only; before 2019 |
| Khayatian, M., Mehrabian, M., Andert, E., et al. (2020). A Survey on Intersection Management of Connected Autonomous Vehicles. ACM Transactions on Cyber-Physical Systems, 4(4), 1–27. doi:10.1145/3407903 | Survey under eleven headings, among them interface, scheduling policy, conflict detection, "graceful degradation and recovery for emergency scenarios" and "security concerns and attack models" | Checklist of design questions that transfers directly | Abstract only |
| Weiszer, M., Burke, E. K., & Chen, J. (2020). Multi-objective routing and scheduling for airport ground movement. Transportation Research Part C, 119, 102734. doi:10.1016/j.trc.2020.102734 | Routing and scheduling on a taxiway graph where each edge has several costs ("taxi time, fuel consumption and emissions") | Method paper; shows how to carry several costs per road segment, which is the form needed for a dust or wear cost | Abstract only |
| Molina-Masegosa, R., Avedisov, S. S., Sepulcre, M., Gozalvez, J., Farid, Y. Z., & Altintas, O. (2025). Importance of Intent-Sharing for V2X-based Maneuver Coordination. IEEE Vehicular Technology Conference (VTC2025-Fall), 1–5. doi:10.1109/VTC2025-Fall65116.2025.11310180 | Simulation comparing shared intent with trajectory prediction for coordinated lane changes | Qualitative: "substantial improvements in maneuver coordination when CAVs have direct access to the nearby vehicles’ driving intentions through intent sharing" | Abstract only |
| Lackner, T., Hermann, J., Kühn, C., & Palm, D. (2024). Review of autonomous mobile robots in intralogistics: state-of-the-art, limitations and research gaps. Procedia CIRP, 130, 930–935. doi:10.1016/j.procir.2024.10.187 | Literature review | Interoperability is one of "five main research subjects" identified; cited by 87 | Abstract only |

Also relevant: Lopes, Pereira, Gonçalves, Cunha, et al. (2025), "Integrated Fleet Management of Mobile Robots for Enhancing Industrial Efficiency: A Case Study on Interoperability in Multi-Brand Environments Within the Automotive Sector", Applied Sciences, 15(13), 7235, doi:10.3390/app15137235 (abstract only): one fleet manager for robots "of different makes and models from various manufacturers, each using distinct data formats", "with an average latency of 120 ms for task status updates". VDA 5050, an interface standard for mobile robot fleets, appears in titles such as Migallón Ramírez (2026), "Standardising Communications via VDA 5050 for Interoperability in Mobile Robots", University of Alicante thesis; Wagner et al. (2026), "Teleoperating Mobile Robots Via VDA 5050 - a First Middleware Evaluation Within Open Industrial Networks", IEEE WFCS, and Javed (2026), "Extending VDA 5050 for mixed-fleet interoperability between overhead cranes and autonomous mobile robots", Aalto University thesis; I read titles only and did not open the standard. De Ryck, Versteyhe and Debrouwere (2019), "Automated guided vehicle systems, state-of-the-art control algorithms and techniques", Journal of Manufacturing Systems, 54, 152–173, doi:10.1016/j.jmsy.2019.12.002 (title only; cited by 498). Field evidence from a lunar analogue (Oberacker et al., 2026, MOSAIC, full text): "While, on a technical level, multiple robot systems can be integrated using standardized interfaces and middleware, such as ROS 2, in practice this is seldom straightforward."

What remains open

- No space standard and no paper defines messages between surface vehicles of different makers for position, intent, right of way or hazard.
- The Earth standards assume a continuous site network and a central fleet server (ISO 23725: WebSocket and JSON to a fleet management system). None is designed for broken links, no site server, or a missing Earth link.
- No published mapping from any of these standards to LunaNet services or to DTN.

---

## 5. Novelty check

Scale of confidence: high = searched several indexes and read the nearest papers in full; medium = searched OpenAlex and arXiv with several phrasings and read abstracts; low = thin search or the relevant literature is poorly indexed (conference papers of IAC and ASCE Earth & Space, standards bodies, law journals). Google Scholar and Semantic Scholar were unavailable, which lowers every rating by one notch from what a full search would support.

| # | Candidate idea | Prior work found | Verdict | Confidence |
|---|---|---|---|---|
| (i) | A market or auction that assigns cargo jobs across rovers of several owners on the Moon | Yes, for the general idea. Baima et al. (2024, doi:10.1145/3605098.3635887) and Chovet et al. (2024, doi:10.1109/CASE59546.2024.10711434) build an auction among lunar robots of competing owners, with a ledger for trust. Their jobs are mapping cells, the test is a simulation with "2 robots owned by 2 companies", the smart contract was not implemented, and the result is "17.5% on average" better than random allocation. NASA's User's Guide (2026) itself speaks of "Fostering a marketplace for lunar logistics". No paper found that auctions cargo hauling, or that includes energy, shadow, slopes or road capacity in the bids | The multi-owner auction on the Moon is not new and must be cited. Applying it to cargo jobs with physical constraints, and testing incentives, appears new | Medium to high |
| (ii) | Rules of the road with road-segment reservations for surface vehicles | Not for the Moon. One policy paper raises regulation of lunar surface traffic (Kim, Li and Wang, 2025, doi:10.52202/080562-0026; title only, content unknown). Reservation-based right of way is long established on Earth (Dresner and Stone, 2008, doi:10.1613/jair.2502; survey by Khayatian et al., 2020, doi:10.1145/3407903), as is routing on taxiway graphs (Weiszer et al., 2020) | The mechanism is borrowed and must be cited. Its design for the Moon (no Earth link, broken links, low speeds, few vehicles, moving shadow) appears new. The GLEX paper must be obtained and read before we claim it | Medium |
| (iii) | Scheduling surface traffic around lander plume and ejecta keep-out windows | None found. The inputs exist: NASA's ">1,000 m" constraint (Lunar Mobility white paper, 2024), separation figures of 200 m to 2 or 3 km (Anderson et al., 2026), the erosion model (Metzger, 2024) and Chang'e-5 blast areas (Qiao et al., 2023). Metzger's part 1 abstract states the aim "to deconflict lunar operations". No paper turns these into time windows or a traffic schedule | Appears new | Medium |
| (iv) | Routing and scheduling that treats dust and road wear as a shared cost | None found. Dust from rover traffic is named as a risk (Ginés-Palomares et al., 2023; Horányi et al., 2024) and lofted dust is shown to attenuate optical power links (Naqbi et al., 2025). Multi-cost edges are standard in airport routing (Weiszer et al., 2020). No paper prices dust or rutting in a route or charges it to the vehicle that causes it. The search "dust-aware path planning lunar rover" returned nothing relevant | Appears new. The weak point is data: no published dust emission rate per kilometre or road wear rate, so any model will be parametric | Medium |
| (v) | Energy-aware convoying or relay charging tied to the moving shadow map | Partly. Single-rover planning over the moving shadow is mature (Lamarre et al., 2023 and 2024; Miao and Wei, 2026; Tanaka and Malki, 2024; Otten, 2018). Charging schedules against a microgrid exist (Saha, 2026). Beaming and its scheduling among moving rovers exist as simulations (Tian et al., 2026; Li et al., 2025). A swarm that shares heat by huddling exists as a preprint (Jeger et al., 2026). No paper found on convoys, vehicle-to-vehicle energy transfer or relay charging planned on the shadow map | The fleet version appears new; the single-rover base and the charging schedulers must be cited | Medium |
| (vi) | A common open message standard for rovers of different makers (position, intent, right of way, hazard) that works with no Earth link | None found. LunaNet (LNIS) standardises networking, navigation, alerts and science services; the International Deep Space Interoperability Standards cover nine other areas and no surface mobility; NASA's 2024 white paper asks for "shared standards that support autonomy". Earth analogues exist (ISO 23725 via Choi, 2026; VDA 5050; V2X intent sharing via Molina-Masegosa et al., 2025) but assume a site network and server | Appears new, and NASA has stated the need in writing. Caveat: I did not read the LNIS documents; its "detection and information" alerts may overlap our hazard message | Medium to high |
| (vii) | A "black box" or shared incident record for surface vehicles | None found for lunar vehicles. Nearest: the "ethical black box" for robots (Winfield and Jirotka, 2017, doi:10.1007/978-3-319-64107-2_21; title only), a data recorder for a healthcare robot (Škerlj et al., 2023, doi:10.1109/ARSO56563.2023.10187414; abstract only), a shared ledger for lunar robot data integrity (Baima et al., 2024), the call to record every landing and publish the data (Watkins et al., 2021), and Bienhoff et al. (2026): every surface logistics system "should fulfill an operational need and be instrumented to capture operational performance and environmental wear data. This data should be compiled and disseminated to the community". The searches "lunar rover flight data recorder anomaly logging provenance tamper-evident" and "accident investigation lunar surface vehicles liability data recording" returned nothing relevant | Appears new for the Moon | Low to medium (law and standards literature is poorly indexed) |

---

## 6. What this means for LunarHaul

### 6.1 Prior work we must cite

P1 (logistics marketplace)

- NASA demand and gap figures: Lunar Surface Cargo (2024); Lunar Mobility Drivers and Needs (2024); Lunar Logistics Drivers and Needs (2023); Moon Base User's Guide (2026), including "Fostering a marketplace for lunar logistics".
- Baima et al. (2024) and Chovet et al. (2024): the existing multi-owner lunar auction. We must say how we differ (cargo, physical constraints, more than two robots, incentive tests) and compare against their random-allocation baseline as well as against a central planner.
- Rabideau et al. (2025) and de la Croix et al. (2024): CADRE as the single-owner, centrally planned alternative.
- Ho (2024) and Gollins and Ho (2024): campaign logistics, to show that the surface leg is the missing piece.
- Bienhoff et al. (2026), Krawciw et al. (2026), Akin (2023): surface cargo needs and the one field test.

P2 (Lunar ATC)

- Dresner and Stone (2008) and Khayatian et al. (2020) for reservations; Weiszer et al. (2020) for multi-cost routing; Kim, Li and Wang (2025) once read.
- Metzger (2024, parts 1 and 2), Anderson et al. (2026), Qiao et al. (2023), Watkins et al. (2021) and the NASA ">1,000 m" figure for keep-out distances.
- Ginés-Palomares et al. (2023), Farries et al. (2021), Metzger and Autry (2023) for roads and pads; Horányi et al. (2024), Matsuura et al. (2026), Hsu and Horányi (2012) for wheel dust.
- Lamarre et al. (2023, 2024), Miao and Wei (2026), Saha (2026) for shadow and charging.

P3 (LRIP)

- NASA LunaNet and LNIS; the International Deep Space Interoperability Standards; Edwards et al. (2023); Giordano et al. (2023).
- Melman et al. (2022) and Pöhlmann et al. (2025) for positioning without GPS; Ashby and Patla (2024), Bourgoin et al. (2026), Kopeikin and Kaplan (2024) for time.
- Chovet et al. (2025) and Oberacker et al. (2026) for mesh and middleware lessons; Kim, Han and Har (2024) for DTN.
- Choi (2026) on ISO 23725, VDA 5050, and Molina-Masegosa et al. (2025) as the Earth analogues.
- Winfield and Jirotka (2017) and Škerlj et al. (2023) for the incident recorder.

### 6.2 The most promising unsolved problems

1. The surface leg as a queueing system. Given NASA's cadence and masses (2,500 to 10,000 kg per year; hauls of 50 to 5,000 m; keep-out over 1,000 m), how many haulers of what size keep cargo from piling up at the landers? No published model.
2. An auction for cargo jobs that prices physics. Bids that include battery state, the moving shadow, slopes up to 20° and reserved road time; tested for truthful bidding and default. Baima et al. leave incentives as future work and tested 2 robots.
3. Market against central planner. The same scenario run under a CADRE-style planner and under an auction, with owners who have different goals. Not done anywhere.
4. Plume keep-out as a time window. Turn the published distances (200 m to 2 or 3 km; >1,000 m) and the erosion model into a rule: which road segments close, when, and for how long, per lander class; then measure the cost to traffic. The literature gives distances only.
5. Dust and wear as a charged cost. A parametric model of dust raised per kilometre and deposited on arrays, radiators and optics, entered as an edge cost, with the sensitivity shown because no measured rate exists. LDES results, when published, would calibrate it.
6. When does a road pay for itself? Extend the Metzger and Autry cost method from pads to haul roads, with PAVER tile properties, traffic volume and the dust cost from item 5.
7. Fleet planning on the shadow map. Convoys, shared sunlit parking and relay charging for several vehicles; the single-rover methods and the microgrid schedulers have not been joined.
8. A vehicle message set that needs no Earth link. Position, intent, right of way and hazard, carried over LunaNet-compatible links and DTN, with defined behaviour when a link drops (the challenge asks "what it does when it loses contact with Earth"). NASA has asked for such standards; none is published.
9. A common surface time and its integrity. With about 56 µs per day of drift against Earth and position errors near 10 m (3-sigma) from relay ranging with a terrain model, what safety margins must a reservation carry, and how do vehicles agree on time with no orbiter in view?
10. A shared incident record. The minimum data each vehicle must keep and release after a collision, near miss or plume event, with tamper evidence and access rules between owners. Nothing published for the Moon.

### 6.3 Fit to the challenge

- A team chooses one category (rules 6.2). P1 and P2 fit "Surface Mobility" ("autonomous transport vehicles"); P3 fits "Communication Networks" ("surface to surface ... communication networks"). Several teams from one organisation may enter different categories (4.1.4), but each student may be on one team only (4.3.5).
- The rubric rewards cited facts (12.1.1.5), step-by-step operation (12.1.2.1), failure handling (12.1.2.5), operation through the two-week light and dark cycle (12.1.3.3) and independence from Earth and from continuous supervision (12.1.3.4, 12.1.3.5). Problems 4, 7 and 8 above map onto these directly.
- The paper is 5 to 7 pages with at least one visual page, anonymous, PDF, at most 6 MB, due 22 February 2027; AI use must be declared (8.6).

---

## 7. Source list

All opened 2026-12-04. "Date" is the document's own date; "n.d." means the page shows none.

### 7.1 Challenge pages (Institute of Competition Sciences for NASA)

| Source | URL | Date | Read |
|---|---|---|---|
| How to Conduct Scholarly Research | https://moonbasechallenge.org/how-to-conduct-scholarly-research/ | n.d. | Full page |
| Rules & Eligibility | https://moonbasechallenge.org/rules/ | n.d. | Full page |
| Timeline | https://moonbasechallenge.org/timeline/ | n.d. | Full page |
| Phases | https://moonbasechallenge.org/phases/ | n.d. | Full page |
| Prizes | https://moonbasechallenge.org/prizes/ | n.d. | Full page |
| Surface Mobility | https://moonbasechallenge.org/surface-mobility/ | n.d. | Full page |
| Communication Networks | https://moonbasechallenge.org/communication-networks/ | n.d. | Full page |
| Astronaut Safety | https://moonbasechallenge.org/astronaut-safety/ | n.d. | Full page |
| Power Generation & Storage | https://moonbasechallenge.org/power-generation-storage/ | n.d. | Full page |
| Habitat Construction | https://moonbasechallenge.org/habitat-construction/ | n.d. | Full page |
| Life-Support Systems | https://moonbasechallenge.org/life-support-systems/ | n.d. | Full page |

### 7.2 NASA and standards documents

| Source | URL | Date | Read |
|---|---|---|---|
| NASA, Lunar Mobility Drivers and Needs (Moon to Mars Architecture white paper) | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-mobility-drivers-and-needs.pdf | 2024 | Full text (5 pages) |
| NASA, Lunar Surface Cargo (Moon to Mars Architecture white paper) | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-surface-cargo.pdf | 2024 | Full text (6 pages) |
| NASA, Lunar Logistics Drivers and Needs (white paper) | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-logistics-drivers-and-needs.pdf | 2023 | Skimmed (3 pages); no figures taken from it |
| NASA, Moon Base User's Guide | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf | 2026 (file path dated 2026/04) | Full text (16 pages), keyword-guided |
| NASA, LunaNet page | https://www.nasa.gov/communicating-with-missions/lunanet/ | n.d. | Page text |
| International Deep Space Interoperability Standards | https://www.internationaldeepspacestandards.com/ | Revisions 2019 to January 2026 | Home page only; standards themselves not opened |

All other NASA links in section 3 were recorded from the challenge pages and not opened.

### 7.3 Papers

| Short reference | DOI or arXiv ID | Date | Read |
|---|---|---|---|
| Akin (2023), ICES | doi:10.32865/2346/94800 | 2023-07 | Abstract only |
| Anderson, Saxena, Metzger (2026), npj Space Exploration | doi:10.1038/s44453-026-00045-w | 2026 | Full text |
| Adebowale, Ostermann (2026), Telecom | doi:10.3390/telecom7010021 | 2026-02 | Abstract only |
| Ashby, Patla (2024), Astronomical Journal | doi:10.3847/1538-3881/ad643a; arXiv:2402.11150 | 2024 | Abstract only (arXiv version) |
| Baima et al. (2024), ACM SAC | doi:10.1145/3605098.3635887; arXiv:2402.06014 | 2024-04 | Full text |
| Baima et al. (2024), ICSE-NIER | doi:10.1145/3639476.3639760; arXiv:2402.06036 | 2024 | Abstract only |
| Bienhoff et al. (2026), Space and Planetary Resources | doi:10.1007/s44461-026-00025-8 | 2026-12 | Full text |
| Bourgoin, Defraigne, Meynadier (2026), Metrologia | doi:10.1088/1681-7575/ae2c03 | 2026-01 | Full text (introduction and summary table) |
| Chen, Sarton du Jonchay, Hou, Ho (2021), J. Spacecraft and Rockets | doi:10.2514/1.A34666 | 2021-03 | Abstract only |
| Choi (2026), J. Korean Soc. Mineral and Energy Resources Engineers | doi:10.32390/ksmer.2026.63.3.370 | 2026-06 | Abstract only |
| Chovet et al. (2024), IEEE CASE | doi:10.1109/CASE59546.2024.10711434 | 2024-08 | Full text (author copy) |
| Chovet et al. (2025), J. Intelligent & Robotic Systems | doi:10.1007/s10846-024-02211-2 | 2025-01 | Abstract only |
| de la Croix et al. (2024), IEEE Aerospace | doi:10.1109/AERO58975.2024.10521425 | 2024-03 | Abstract only |
| De Ryck, Versteyhe, Debrouwere (2019), J. Manufacturing Systems | doi:10.1016/j.jmsy.2019.12.002 | 2019-12 | Title only |
| Dresner, Stone (2008), JAIR | doi:10.1613/jair.2502 | 2008-03 | Title only |
| Dyke et al. (2026), Space and Planetary Resources | doi:10.1007/s44461-026-00023-w | 2026-11 | Abstract only |
| Edwards et al. (2023), IEEE Aerospace | doi:10.1109/AERO55745.2023.10115746 | 2023-03 | Abstract only |
| Farries et al. (2021), Construction and Building Materials | doi:10.1016/j.conbuildmat.2021.123627 | 2021-05 | Title only |
| Ginés-Palomares et al. (2023), Scientific Reports | doi:10.1038/s41598-023-42008-1 | 2023-10 | Full text |
| Giordano et al. (2023), ION GNSS+ | doi:10.33012/2023.19345 | 2023 | Abstract only |
| Gollins, Ho (2024), J. Spacecraft and Rockets | doi:10.2514/1.A35828 | 2024-04 | Abstract only |
| Ho (2024), J. Spacecraft and Rockets | doi:10.2514/1.A35982; arXiv:2306.01107 | 2024-09 | Abstract; keyword search of arXiv text |
| Horányi, Szalay, Wang (2024), Phil. Trans. R. Soc. A | doi:10.1098/rsta.2023.0075 | 2024-03 | Abstract only |
| Hsu, Horányi (2012), American Journal of Physics | doi:10.1119/1.3699957 | 2012-04 | Abstract only |
| Jeger, Holt, Puck (2026), preprint | arXiv:2610.31868 | 2026-10 | Abstract only |
| Jimenez Cuesta et al. (2024), Acta Astronautica | doi:10.1016/j.actaastro.2024.09.021 | 2024-10 | Abstract only |
| Khayatian et al. (2020), ACM TCPS | doi:10.1145/3407903 | 2020-08 | Abstract only |
| Kim, Han, Har (2024), Electronics | doi:10.3390/electronics13153088 | 2024-08 | Abstract only |
| Kim, Li, Wang (2025), IAF GLEX 2025 | doi:10.52202/080562-0026 | 2025-05 | Title and metadata only |
| Kopeikin, Kaplan (2024), Physical Review D | doi:10.1103/PhysRevD.110.084047 | 2024-10 | Abstract only |
| Krawciw et al. (2026), IEEE Trans. Field Robotics | doi:10.1109/TFR.2026.3652156; arXiv:2601.03371 | 2026-01 | Full text |
| Lackner et al. (2024), Procedia CIRP | doi:10.1016/j.procir.2024.10.187 | 2024 | Abstract only |
| Lamarre, Malhotra, Kelly (2023), Acta Astronautica | doi:10.1016/j.actaastro.2023.09.028 | 2023-09 | Title only |
| Lamarre, Malhotra, Kelly (2024), IEEE Aerospace | doi:10.1109/AERO58975.2024.10521136; arXiv:2401.08558 | 2024-03 | Abstract; parts of full text |
| Landis (2020), AIAA Propulsion and Energy Forum | doi:10.2514/6.2020-3538 | 2020-08 | Abstract only |
| Li et al. (2025), Int. Trans. Electrical Energy Systems | doi:10.1155/etep/9877968 | 2025 | Abstract only |
| Lopes et al. (2025), Applied Sciences | doi:10.3390/app15137235 | 2025-06 | Abstract only |
| Martinez Rocamora et al. (2023), Frontiers in Robotics and AI | doi:10.3389/frobt.2023.1149080 | 2023-03 | Abstract only |
| Matsuura et al. (2026), IEEE Aerospace | doi:10.1109/AERO66936.2026.11519912 | 2026-03 | Abstract only |
| Melman et al. (2022), Remote Sensing | doi:10.3390/rs14163942 | 2022-08 | Abstract only |
| Metzger (2024), Icarus, part 1 | doi:10.1016/j.icarus.2024.116136; arXiv:2403.18583 | 2024-05 | Abstract only |
| Metzger (2024), Icarus, part 2 | doi:10.1016/j.icarus.2024.116135; arXiv:2403.18584 | 2024-05 | Full text (arXiv) |
| Metzger, Autry (2023), New Space | doi:10.1089/space.2022.0015; arXiv:2205.00378 | 2023-06 | Full text (abstract and section 2) |
| Miao, Wei (2026), Remote Sensing | doi:10.3390/rs18020310 | 2026-01 | Abstract only |
| Mishra et al. (2026), preprint | arXiv:2607.00160 | 2026-06 | Abstract only |
| Molina-Masegosa et al. (2025), IEEE VTC-Fall | doi:10.1109/VTC2025-Fall65116.2025.11310180 | 2025-10 | Abstract only |
| Naqbi, Loranger, Karabulut Kurt (2025), IEEE TAES | doi:10.1109/TAES.2025.3563439; arXiv:2412.14083 | 2025-04 | Abstract only |
| Oberacker et al. (2026), IEEE Trans. Field Robotics | doi:10.1109/TFR.2026.3710657; arXiv:2601.23038 | 2026 | Abstract; lessons section |
| Otten (2018), CMU thesis | doi:10.1184/R1/6721082 | 2018 | Title only |
| Pöhlmann et al. (2025), J. Intelligent & Robotic Systems | doi:10.1007/s10846-025-02296-3 | 2025-09 | Abstract only |
| Qiao et al. (2023), JGR Planets | doi:10.1029/2022JE007730 | 2023-06 | Abstract only |
| Rabideau et al. (2025), AAMAS | doi:10.65109/ilfn7216; arXiv:2502.14803 | 2025-05 | Abstract; parts of full text |
| Rimani, Mascolo, Fraire (2021), CEAS Space Journal | doi:10.1007/s12567-021-00390-4 | 2021-09 | Abstract only |
| Saha (2026), IEEE TAES | doi:10.1109/TAES.2026.3716213 | 2026 | Abstract only |
| Saha et al. (2025), IAF Space Power Symposium | doi:10.52202/083089-0025 | 2025 | Abstract only |
| Saha et al. (2021), IEEE OAJPE | doi:10.1109/OAJPE.2021.3116674 | 2021 | Abstract only |
| Sakamoto, Bonardi, Kubota (2020), IEEE RA-L | doi:10.1109/LRA.2020.3016285 | 2020-08 | Abstract only |
| Santorelli, Wyglinski (2026), preprint | arXiv:2610.34554 | 2026-10 | Abstract only |
| Škerlj et al. (2023), IEEE ARSO | doi:10.1109/ARSO56563.2023.10187414 | 2023-06 | Abstract only |
| Tanaka, Malki (2024), Sensors | doi:10.3390/s24030844 | 2024-01 | Abstract only |
| Tian et al. (2026), Planet | doi:10.15302/planet.2026.26008 | 2026 | Abstract only |
| Watkins et al. (2021), Bulletin of the AAS | doi:10.3847/25c2cfeb.f9243994 | 2021-03 | Abstract only |
| Weiszer, Burke, Chen (2020), Transportation Research Part C | doi:10.1016/j.trc.2020.102734 | 2020-08 | Abstract only |
| Winfield, Jirotka (2017), LNCS (TAROS) | doi:10.1007/978-3-319-64107-2_21 | 2017-07 | Title only |

Indexes: OpenAlex (https://api.openalex.org/), arXiv API (http://export.arxiv.org/api/query), Crossref (https://api.crossref.org/). Citation counts are OpenAlex values on 2026-12-04.

---

## 8. What was blocked or not found

- Google Scholar: blocked (HTTP 429, "unusual traffic") on three attempts. The first two pages of results for "Moon Base" could not be recorded; the OpenAlex list in 4.0 stands in for them.
- Semantic Scholar API: "429 Too Many Requests" on every attempt. Not used.
- NASA ADS and IEEE Xplore: not queried.
- Full text blocked: Miao and Wei (2026) at mdpi.com ("Access Denied"); Qiao et al. (2023) at Wiley and Watkins et al. (2021) at baas.aas.org (JavaScript and cookie wall); Guardabasso et al. (2022), "Lunar landing necessary building blocks and good practices for a sustainable development of human lunar activities", Acta Astronautica, 202, 782–790, doi:10.1016/j.actaastro.2022.10.025 at hal.science (bot check; no abstract in OpenAlex either, so it is not used above).
- Paywalled and cited from the abstract: all IEEE Aerospace Conference papers, AIAA papers, Journal of Spacecraft and Rockets papers, Farries et al. (2021), Sherwood (2019).
- No abstract available anywhere I could reach: Kim, Li and Wang (2025), the only paper found on lunar surface traffic management. It should be obtained from the IAF GLEX 2025 proceedings before P2 is submitted.
- Not found at all (searches returned nothing relevant): a traffic management algorithm for lunar surface vehicles; scheduling around plume windows; a dust or road-wear cost in routing; lunar road rutting or compaction under repeated passes; a measured wheel dust emission rate; vehicle-to-vehicle energy transfer or relay charging for lunar rovers; a vehicle-to-vehicle message standard for the lunar surface; an incident recorder for lunar surface vehicles.
- Not opened: the LunaNet Interoperability Specification documents, the International Deep Space Interoperability Standards documents, ISO 23725:2024 and VDA 5050 themselves, and the NASA links in section 3 other than the four documents listed in 7.2.
- Limits of the search: OpenAlex relevance ranking misses many IAC, ASCE Earth & Space and ICES conference papers and most standards documents. A negative result here means "not found in OpenAlex and arXiv with the phrasings tried", not "does not exist".
