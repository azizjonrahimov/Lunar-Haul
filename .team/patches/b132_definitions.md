# B-132 step 1: proposed definitions for E66 (cargo custody messages in LRIP)

Written by BACKEND on 6 December 2026, before any run of E66. No file under `lunarsim/` is changed and none needs to be.
Part 1 is what was known when this was written. Part 2 is the text proposed for PREREG7 (a new section 23). Part 3 lists
six choices that are LEAD's, with what each alternative would change. Part 4 says what was looked at to write this.

The short of it, before the detail: **on the leg from a vehicle to the base, a custody message cannot arrive sooner than
the delivery report the protocol already has**, because both leave the same vehicle at the same moment over the same
contact plan. E54's stored rows already give that leg. What a receipt adds is content (a second signature, the cargo's
identity, its condition), and a replay does not measure content. So I propose that E66 stays a description, and I say
in Part 3 why running it is still defensible and what it would and would not show.

## Part 1. What is already known (read this before the definitions)

**The protocol already reports a pick-up and a delivery, from one side.** TASK_STATE (40 bits; 33 B with an 8-byte MAC)
carries `task_id` and a `state` of "claimed, started, loaded, delivered, failed, abandoned, ack" (protocol note 03,
section C2, the lines after the bid table). Its subscribers are "task owner, base, ledger" (note 03, C5, published
topics). It is sent by the vehicle that won the task and is authenticated by that vehicle alone. It names the task, not
the cargo item; it has no field for the other party, for the item's condition or for a second signature.

**E54 already replays that report, at the end of each job.** `tools/atc/run_e54.py messages()` sends one TASK_STATE from
each vehicle of a job to the base when the vehicle's last leg ends (lifetime 1 h), and one ledger bundle a day from the
base to Earth (10 kB, Assumed; lifetime 14 days). The stored rows (`results/E54_dtn.json`, 30 seeds, 6,022 task-state
messages; a 14-day Earth blackout over days 8 to 22 of the month):

| Per-hop loss | Transport | TASK_STATE lost within its hour | Delay to the base, mean | 95th percentile |
|---|---|---|---|---|
| 0.10 | drop and retry | 32.0 % | 29 s | 221 s |
| 0.10 | store and forward | 1.4 % | 540 s | 2,258 s |
| 0.10 | store and forward with the lost-link rule | 0 | 1.1 s | 9.7 s |
| 0.25 | drop and retry | 32.3 % | 69 s | 349 s |
| 0.25 | store and forward | 1.4 % | 543 s | 2,260 s |
| 0.25 | store and forward with the lost-link rule | 0 | 3.4 s | 16.5 s |
| 0.40 | drop and retry | 33.2 % | 119 s | 488 s |
| 0.40 | store and forward | 1.4 % | 546 s | 2,262 s |
| 0.40 | store and forward with the lost-link rule | 0 | 6.8 s | 28.3 s |

The losses under drop and retry come from where the jobs end: vehicles have a radio path to the base mast 93.2 % of all
time but 56.6 % of driving time (`link_shares`, mean of 30 seeds).

**The Earth leg is ruled by the blackout and by the bundle's lifetime, not by the kind of message.**
`results/E54_ledger.json` (61 days, loss 0.25, store and forward): with a lifetime of 14 days 35.5 % of the daily
ledger bundles expire; with 30 days none does, and a bundle reaches Earth after 10.8 days on average and 24.8 days at
most (the longest time without an Earth link, with the blackout, is 24.8 days). Drop and retry loses 93.5 % at every
lifetime.

**The size of the thing.** The replayed scenario (E50's, at one times the fleet) has 8 vehicles of three owners
(A: 2, B: 2, C: 4), cargo owned in equal thirds, the robots' auction with message loss 0.10, and a window of 31 days
(hours 4,368 to 5,112 of the year, July 2028). A seed has 199.3 jobs, 1.63 of them team lifts of two vehicles, and
87.6 road reservations (`E54_dtn.json`). The window holds one whole night of the engine's one-night model, 106.3 h
(hours 4,854.7 to 4,961.0); the blackout covers hours 4,560 to 4,896. The cargo is of two kinds
(`lunarsim/atc/p5.py build`): items from landers (22.4 landings a year in all) and regolith in 500 kg lots from the
construction site to the base and to the ISRU plant (six flows, priority 3). How many items a job carries, and how
often the carrier's owner is not the cargo's owner, is in no stored file: both are counted in the run.

**Three things the E54 tool does not offer as it stands.**
1. *The contact plans are not stored.* `.cache/atc/e54/` holds each seed's results and link shares only. A replay on
   "E54's contact plans" means building them again with `run_e54.prepare(seed)`: one engine run, the trajectories and
   three plans. E54 took 43.8 s a seed on this machine with its twelve replays; its peak memory is in no file.
2. *E54's recorder keeps jobs, not cargo.* `run_e54.record()` returns each job's commit time, its vehicles and the end
   of each vehicle's last leg. It does not return the items, their owners, or when and where an item changed hands.
   `run_e54.py`'s producing functions are inside E54's code stamp, so they cannot be edited without moving the stamp
   that was renewed this morning.
3. *The engine's `t_picked` is not the hand-off.* The engine stamps `t_picked` when the job is awarded
   (`lunarsim/engine.py`, three places, `c.t_picked = self.t`), before the vehicle has driven to the pad. The moment of
   the pick-up has to be read from the job's segments (arrival at the item's origin plus the loading time). The
   delivery time `t_delivered` is the time at the destination and can be used as it is.

All three can be met in `tools/` alone (Part 2, item 5, and choice 5 of Part 3). I stopped here to tell you, as the task
says.

**The places are not radio nodes.** The contact plan's nodes are the 8 vehicles and the base mast. A lander, a pad, the
ISRU plant and the construction site are not nodes. So "the receipt reaches the other party" is not a number the replay
can give for a hand-off at a fixed place, unless the other party is taken to be reached through the base (choice 1).

**What the sources give.**
- NASA describes no scheme. "No message-level custody transfer, cargo identity, or proof-of-delivery scheme is
  described"; the "Logistics Carrier and Interface Strategy" is an open task (Moon Base note 02, open question 7, citing
  the Architecture Definition Document, p. 195). None of the 208 lunar function texts has the words "track" or
  "inventory"; "there is no function for ... tracking cargo" (Moon Base note 08, item 10 of its findings). For tracking
  NASA's logistics catalogue lists one item, RFID inventory (REALM), TRL 7 (Moon Base note 10, the TechPort table and
  the catalogue paragraph after it).
- LuCCI is unread. Its requirements (M2M-43025, 229 pages) and concept of operations are not public; the two public
  decks show no message definition and name no cargo or custody message (Moon Base note 05, section 1 and its list of
  what could not be read). Nothing below may be called new against LuCCI, only "not found in public documents".
- NASA's requirement on the transport is "shall implement DTN BPv7 with custody transfer" and "reliable delivery of
  bundles at or exceeding 95% (TBR)" (Moon Base note 06, SRD 3.0520 and 3.0530).
- Bundle custody. In Bundle Protocol version 6 a custody signal is sent by the node that takes custody to the node
  that held it: a one-bit "custody transfer succeeded" flag, a 7-bit reason code, the time of the signal, and a copy
  of the bundle's creation timestamp and source (RFC 5050, section 6.1.2, read today); the earlier custodian may then
  release the bundle (section 5.10.2). Version 7 moved custody out of the base protocol ("Migrates custody transfer to
  the bundle-in-bundle encapsulation specification", RFC 9171, appendix on changes, read today; protocol note 03,
  section B, the row "Custody"). Version 7 keeps status reports, sent to a "report-to" endpoint, with four assertions:
  the reporting node received, forwarded, delivered or deleted the bundle, each with a time (RFC 9171, section 6.1.1,
  read today). A hand-off receipt is modelled on the first, a proof of delivery on the "delivered" assertion of the
  second. Both concern a bundle of bytes; applying them to a crate is ours.
- For the freight practice of a delivery note signed by the receiver, the notes have no source. The fields that come
  from it are marked "ours".

## Part 2. Proposed text for PREREG7

### 23. Definitions for E66 (cargo custody messages in LRIP), fixed on 6 December 2026 before any run of E66

E66 is in the plan as a stretch experiment with no hypothesis. This section fixes what is run and what is reported
before any number exists. **E66 is a description: it has no hypothesis and no verdict** (the reason is in item 7).

**1. What custody is here.** A cargo item is in the custody of whoever physically holds it and answers for it. Custody
changes at a hand-off. The scenarios have three kinds:

| Hand-off | Who hands over | Who takes | Where the engine has it |
|---|---|---|---|
| Pick-up of landed cargo | the lander (its provider) at the pad | the carrying vehicle | the vehicle leaves the item's origin pad with the item |
| Pick-up of a regolith lot or of a return load | the site's equipment (its operator) | the carrying vehicle | the same, at the construction site or at the last stop |
| Delivery | the carrying vehicle | the receiver at the destination (base, ISRU plant, pad for a return load) | the engine's `t_delivered` |

A team lift is not a hand-off: two vehicles hold one item jointly from pick-up to delivery, and each of them is a
taker at the pick-up and a giver at the delivery. The engine has no hand-off from one hauler to another on the way (no
transshipment), so every chain here has exactly two links. This is a limit of E66 and is stated wherever E66 is
reported.

The parties differ in owner whenever the vehicle's owner is not the cargo's owner, or the two vehicles of a team have
different owners. That is the case in which a receipt can matter, because one organisation's liability ends and
another's begins. The share of hand-offs with parties of different owners is reported (item 6).

**2. The two messages.** Both are LRIP messages with the common framing of LRIP v0.2 and a signature, sent as bundles.
They are defined here for the replay only: they are **not** added to `lunarsim/schemas/lrip-v0.2.json` or to the codec,
and their sizes are computed in the runner from the codec's fixed overhead for a signed message (84 B: 6 B packet
header, 8 B LRIP header, 6 B security header, 64 B signature; `codec.size_table()`, signed less payload).

| Field | Bits | Meaning | Modelled on |
|---|---|---|---|
| `task_id` | 16 | the task the hand-off belongs to | TASK_AWARD and TASK_STATE (note 03, C2) |
| `cargo_id` | 24 | the item's number in the site's cargo register | ours (NASA describes no cargo identity; Moon Base note 02, question 7) |
| `from_id` | 16 | the party handing over (a vehicle number, or the number of a lander or site in the same register) | the "source" copied into a custody signal (RFC 5050, 6.1.2); the number space is LRIP's `sender_id` |
| `place` | 16 | the pad or site | the `resource_id` of RESERVE_REQ (note 03, C2) |
| `kind` | 3 | lander to vehicle, site to vehicle, vehicle to receiver, vehicle to vehicle, joint | ours |
| `result` | 4 | accepted, accepted with a remark, refused | the "custody transfer succeeded" flag and its reason code (RFC 5050, 6.1.2) |
| `condition` | 4 | intact, seal broken, damaged, short | ours |
| `mass` | 12 | kg as the taker measures it, 0 to 4,095 | STATUS `cargo_mass` (11 bits, to 2,047 kg; note 03, C2), one bit more for 2,000 kg loads and team lifts |
| `co_id` | 16 | the second vehicle of a team lift, 0 if none | ours |
| `prev` | 32 | a truncated hash of the item's previous receipt, 0 at the first | ours (it makes the two links one chain) |
| `seq`, spare | 4, 5 | replaces an earlier receipt with a lower number | `award_seq` of TASK_AWARD |

The time of the hand-off is the header's `t_valid`; the taker is the header's `sender_id`.

- **CUSTODY_RECEIPT** is sent at a pick-up. Payload 152 bits = 19 B. It is signed by the taker (the vehicle), as a
  custody signal comes from the node that takes custody. On the air: 19 + 84 = **103 B**.
- **PROOF_OF_DELIVERY** is sent at a delivery. The same 19 B, signed by the receiver and countersigned by the carrying
  vehicle (a second signature of 64 B), because it closes the chain and is what a payment would rest on. On the air:
  19 + 84 + 64 = **167 B**. It is modelled on the "delivered" assertion of a bundle status report (RFC 9171, 6.1.1).

Both sizes are ours. With the 48 B of bundle overhead that note 03 (section D) gives, they are 151 B and 215 B; E54
counts LRIP packet bytes without that overhead, and E66 does the same so that its bytes can stand beside E54's, and
gives the figure with the overhead once.

Priority class: the class of TASK_STATE (a bundle, below alerts, awards and grants). The store-and-forward model of
`lunarsim/atc/dtn.py` has no priorities, so the class has no effect in the replay; this is said in the result.

Lifetime: **14 days** (note 03, section D, "logs 14 d"), not the one hour of TASK_STATE, because a receipt that expires
leaves custody unsettled for good. A variant with one hour is reported as a description, to separate the effect of the
lifetime from the effect of the message.

Who must hear them, and what "settled" means. Three levels, each with its own number:
- *Between the two parties.* They are within metres of each other at the hand-off, and a place is not a node of the
  contact plan. The exchange between them is taken as made at the hand-off. It is **not measured**, and no share is
  printed for it.
- *At the site.* Custody is settled at the site when the base holds the message. This is the level at which the base
  can release the earlier holder, and in the papers' market pay the carrier.
- *For the owners.* Custody is settled for the owners when Earth holds the message. The cargo's owner and the
  vehicle's owner are organisations on Earth and are reached through the base's direct link to Earth, as E54's ledger.

No acknowledgement from the base back to the vehicle is replayed: under store and forward the hop's own custody does
that job, and under drop and retry the vehicle does not know whether the message arrived, which is said in the result.

**3. The hand-off events.** One engine run a seed, E54's: `run_e54.prepare(seed)` unchanged, seeds 1 to 30, the same
window. The items are read with a recorder in `tools/atc/run_e66.py` that changes nothing in the run: a subclass of the
engine's `Simulation` that only notes, for every job the engine starts, its vehicles, its items (number, owner, mass,
origin, destination, priority), its return load and each vehicle's segments. `prepare` is called with that subclass in
place of `Simulation`.
- Pick-up time of an item: the time its carrying vehicle leaves the item's origin with it, read from the job's
  segments (the arrival at the origin plus the engine's loading time). The engine's `t_picked` is the time of the
  award and is not used.
- Delivery time: the engine's `t_delivered`.
- One message for each item at each hand-off, from each vehicle that carries it (two in a team lift). Hand-offs whose
  time lies in the window are replayed; the others are counted and left out.

**4. Two pins, before any custody message is replayed.**
- Pin 1: for every seed, the jobs, the reservations and the three contact plans made with the noting subclass give,
  replayed with E54's own messages and E54's random streams, the cells stored for that seed in
  `.cache/atc/e54/s<seed>.json`, value for value. If one value differs, E66 stops and the difference is reported.
- Pin 2: for every seed, every item delivered in the window has exactly one pick-up before its delivery, at its
  origin, by the vehicle that delivers it. If not, E66 stops.

**5. The replay.** `lunarsim.atc.dtn.simulate`, unchanged, on E54's three transports: drop and retry on the plain
contact plan, store and forward on the plain plan, store and forward on the plan with the lost-link rule (rule
"papers"). Per-hop loss 0.10, 0.25 and 0.40. E54's 14-day Earth blackout over days 8 to 22. Random streams of E66's
own (`[seed, 132, loss in percent, transport]`), apart from E54's.
- Site leg: each message from its vehicle, at the hand-off time, to the base.
- Earth leg, two ways. *Own bundle*: a bundle from the base to Earth created when the message reaches the base.
  *Daily ledger*: the message leaves with the next daily ledger bundle (E54's, one at each 24 h mark of the window).
  The Earth leg is simulated over 61 days from the window's start, as `run_e54.ledger` does, with lifetimes of 14 and
  30 days, so that a bundle created in the window arrives or truly expires.
- Beside it, from the same seeds: E54's stored TASK_STATE and ledger numbers of the same cell. They are the record
  that exists already.

Nothing under `lunarsim/` is changed; `run_e54.py` is imported and not edited, so E54's stamp does not move. The
result carries E54's code stamp and the hash of `run_e66.py`.

**6. What is reported** (every number is named here; each for the nine cells of transport and loss, mean over seeds
with a 95 % percentile bootstrap interval over seeds, 20,000 resamples, seed 20261206):

*Counts, per seed.* Hand-offs in the window by kind (pick-up from a lander, pick-up at a site, delivery); items per
job; team lifts; the share of hand-offs whose two parties have different owners, and the same for the two vehicles of
a team.

*Site leg.* The share of messages that the base holds within 60 s, within 600 s, within 1 h and within their
lifetime; the share lost (expired) and the share censored at the window's end, with E54's definitions; the time from
the hand-off to the base, mean, median, 95th percentile and largest, with censored messages counted up to the
window's end in a second, censored mean. All of it separately for pick-ups and deliveries.

*Custody unsettled.* For an item, the hours in the window during which someone holds it and the base does not yet
hold the message that says so (from each hand-off to the base holding its message; an expired message counts to the
window's end). Per seed: the sum over items, and the largest for one item.

*Earth leg.* The share of messages that Earth holds within 1 h, 24 h and 14 days of the hand-off, and the time from
hand-off to Earth, for the own bundle and for the daily ledger, at both lifetimes; the difference between the two
ways, paired by message.

*Over the blackout and at night.* The site-leg and Earth-leg numbers again for hand-offs whose time falls inside the
Earth blackout and outside it, and inside the engine's night (hours 4,854.7 to 4,961.0) and outside it; and the
number of hand-offs in each, which may be small or zero at night.

*Load.* Bytes of custody messages per seed and month (103 B and 167 B a message); the same with the 48 B bundle
overhead; as a multiple of the bytes of E54's task messages of the same seed (awards, grants and task states: 44 kB a
seed) and of its daily ledgers (310 kB a seed); and as a mean bit rate beside one rover's beacons in E53 (0.39 kbit/s
at one position report a second, `results/E53_bitrate.json`).

*The record that exists.* In the same table rows: E54's TASK_STATE (loss within its hour, delay to the base) and E54's
daily ledger (loss and delay to Earth), from the stored files.

*The lifetime variant.* The site-leg loss and delay with a lifetime of one hour in place of 14 days.

**7. What would count against the idea, and why there is no test.** Written before any run:
- (a) *Nothing sooner at the site.* A proof of delivery leaves the same vehicle at the same moment over the same plan
  as the TASK_STATE that E54 replays. If its time to the base is the same as TASK_STATE's in the same cell (within the
  interval over seeds), a receipt settles nothing sooner at the site than the report the protocol has. We expect this
  to be so, from the table of Part 1 and from how the replay is built.
- (b) *Nobody to settle with.* If the two parties of a hand-off have the same owner in most hand-offs, few receipts
  mark a change of liability.
- (c) *Nothing sooner on Earth.* If the own bundle reaches Earth less than one hour sooner than the daily ledger at
  the median outside the blackout, or if inside the blackout neither arrives sooner, the gain on the Earth leg is a
  matter of when the ledger is cut, not of the message.
- (d) *The existing record already does the job.* If (a) and (c) hold, then on transport the TASK_STATE and the
  ledger already carry the fact of a delivery as fast as a receipt could. What a receipt would still add is content:
  the receiver's signature, the item's identity and its condition. E66 does not measure the worth of that content,
  and its result is then stated as the price of it: so many bytes a month, nothing settled sooner at the site.

No hypothesis is registered. A bar fixed today would be fixed knowing the answer: for the site leg the answer is
implied by E54's stored rows, and for the Earth leg it is the arithmetic of a daily bundle against a bundle sent at
once. The one number that is open today, the share of hand-offs between different owners, is a property of the
auction and not of the messages. NASA's "95% (TBR)" delivery (SRD 3.0530) could serve as a bar, but under store and
forward with a 14-day lifetime the stored rows already put delivery above it.

## Part 3. Six choices that are LEAD's

1. **The other party at a fixed place.** Proposed: the exchange between the two parties is taken as made at the
   hand-off and is not measured; the levels measured are the base and Earth. The task asks for "the share of hand-offs
   whose receipt reaches the other party"; with the places not being radio nodes that share would be 100 % by
   construction, so I print none. Alternative: take the fixed party to be reached through the base (then "the other
   party" and "the base" are one number). A third reading, to give the places antennas of their own in the contact
   plan, would need new line-of-sight tables for five places and is not E54's plan any more; I advise against it.
2. **One message an item, or one a stop.** Proposed: one an item, because the item is what custody is about; it is
   the upper reading of the load. One a stop (a list of items) would be smaller on the air and identical in timing.
   If you prefer, the load can be given both ways at no cost.
3. **The lifetime.** Proposed: 14 days, with one hour as a labelled variant. With one hour as the main value the
   receipts would lose what TASK_STATE loses (1.4 % under store and forward, a third under drop and retry), and E66
   would mostly re-measure E54.
4. **Whether to run it at all.** The honest forecast is in item 7: nothing sooner at the site, a gain on Earth that
   depends on when the ledger is cut, a load that is small beside the beacons. If that forecast is enough for the
   papers, one sentence from E54's stored rows says it and E66 need not run. What a run would add that no stored file
   has: the number of hand-offs and the share between different owners, the pick-up receipts (E54 replays nothing at a
   pick-up), the hours of custody unsettled, and the Earth-leg comparison item by item. About 25 minutes of compute in
   three or four chunks, if a seed costs what E54's did (43.8 s); the peak memory is unknown and would be probed on
   one seed first, as for the agreement runs.
5. **The recorder.** E54's recorder does not keep the items (Part 1). Proposed: a subclass of `Simulation` in
   `tools/atc/run_e66.py` that only notes, put in place of `Simulation` while `run_e54.prepare` runs, and held to
   E54's stored cells by pin 1. This is the pattern of E65's `SafeSim`. Alternative: a copy of `record()` with more
   fields, which would be a second recorder to keep equal to the first. Not possible without moving E54's stamp:
   editing `run_e54.record()`.
6. **Description or test.** Proposed: a description, for the reason in item 7. If you want a test all the same, the
   only bar I could defend is on a number that is open today and worth knowing, for example "at least half of the
   hand-offs are between parties of different owners"; but that tests the auction, not custody messages, and I would
   not call it H23.

## Part 4. What was looked at to write this (no run of E66, no engine run, no replay)

- `tools/atc/run_e54.py` (the docstring, `record`, `messages`, `prepare`, `_replay`, `run_seed`, `ledger`,
  `code_fingerprint`), `lunarsim/atc/dtn.py` (the docstring, `Msg`, `simulate`'s contract), `tools/atc/run_e50.py`
  (`DESIGN`, `_scenario`, `record`), `lunarsim/atc/p5.py` (`OWNER_MIXES`, `build`), `lunarsim/entities.py` (`Cargo`,
  `Vehicle`), `lunarsim/engine.py` (`Job`, where `t_picked` and `t_delivered` are set),
  `lunarsim/atc/lrip/codec.py` (`size_table`).
- Stored files, read only: `results/E54_dtn.json`, `results/E54_ledger.json`, `results/E53_bitrate.json`,
  `.cache/atc/e54/s1.json` to `s30.json` (jobs, team sizes, message counts and bytes, `run_s`).
- The scenario object of E50 at one times the fleet was built to read its window, night share, fleet and cargo flows
  (`run_e50._window()`, `_scenario(1, t1)`); nothing was simulated.
- Protocol note 03 (`research_notes/Lunar Rover Interaction Protocol/03_comms_protocol_security.md`): sections B
  (bundles and custody), C2 (framing, the catalogue, TASK_AWARD, TASK_STATE, RESERVE_REQ), C5 (topics and calls) and D
  (parameters). Moon Base notes 02 (open question 7), 05 (LuCCI, sections 1 and the list of what could not be read),
  06 (SRD 3.0520 and 3.0530), 08 (item 10), 10 (REALM and the logistics catalogue).
- RFC 5050 (sections 5.10.2 and 6.1.2) and RFC 9171 (section 6.1.1 and the list of changes from RFC 5050), fetched
  today as text from rfc-editor.org and read at those sections only. The CCSDS custody extension for version 7 and
  the bundle-in-bundle draft were not read; note 03 records that the CCSDS book's publication is unverified.
- Not known today and named for the run: the number of items and hand-offs a seed, the share between different
  owners, the pick-up times, the peak memory of one seed.
