# R2: Coordinating rovers from different makers (interoperability standards)

Written 2026-12-14. Every source in the list at the end was read on 2026-12-14. A tag such as [S3] points to that list.
"Snippet only" means I saw the fact in a search result quoting the page but could not open the page itself.

## 0. Bottom line

- Factory robotics already solved "one fleet manager, many vendors" with a thin, vendor-neutral status-and-order interface.
  VDA 5050 is the most complete; MassRobotics is the minimum; Open-RMF shows the adapter pattern and task bidding.
- All three agree on a small core: who am I, where am I (with a named map or datum), how fast, how much battery, what state,
  what errors, what can I carry. That core is about a dozen fields.
- All three use JSON, which is too large for a narrow lunar link or an 8-byte CAN frame. The fields transfer; the encoding
  does not.
- On the space side the lower layers are standardised (Space Packet, Bundle Protocol v7, LunaNet). LunaNet version 5 says in
  its own text that surface-to-surface links are not specified in that version. Nothing I found standardises the fleet
  messages between rovers of different makers.
- For a microcontroller the practical encodings are fixed binary structs (MAVLink style) or CBOR. Both have clear rules for
  adding fields without breaking old receivers.

## 0.1 What the earlier notes already cover

`research_notes/Lunar Rover Interaction Protocol/03_comms_protocol_security.md` already covers most of the ground at the
message level: channels and link budgets, existing standards (question Q4), VDA 5050, MassRobotics and MAVLink compared
(Q5 to Q8), byte-by-byte message sizes in bit-packed, CBOR and protobuf forms (Q9, E2), security, lost-link behaviour, and
our own LRIP v0.1 design with its versioning rule (C4). `Moon Base/05_lucci_lunanet_and_lrip.md` compares LuCCI, LunaNet and
ICSIS with LRIP. `phase8/R5_comms_spec.md` documents the simulator's `lunarsim.comms` module (Earth-link windows), not
vehicle messages. `phase8/R3_network_intelligence.md` covers the dispatcher model, not interfaces. This note does not repeat
those; it adds Open-RMF, ROS 2/DDS, ISO 3691-4, CAN limits, nanopb, the current VDA 5050 state, and a field-level comparison
aimed at the adapter layer the fleet model will sit behind.

## 1. Terrestrial standards for mixed-vendor fleets

### VDA 5050

- **Version.** The GitHub main branch is at 3.0.1; a 3.1.0 (non-breaking) is planned and a 4.0.0 is "not planned" [S1].
  VDA announced version 3.0 in a press release dated 20 April 2026, published with VDMA and supervised by KIT [S2]. The
  earlier note gives 19 March 2026 for 3.0.0; a search snippet shows the document labelled "March 2026". I could not
  reconcile the exact day.
- **Transport.** MQTT 3.1.1 or later, JSON payloads. QoS 0 for all topics except `connection`, which is QoS 1 [S3].
- **Topic path.** `interfaceName/majorVersion/manufacturer/serialNumber/topic`, for example `vda5050/v3/KIT/0001/order` [S3].

| Topic | Direction | Required |
|---|---|---|
| `order` | fleet control to robot | yes |
| `instantActions` | fleet control to robot | yes |
| `state` | robot to fleet control | yes |
| `factsheet` | robot to fleet control | yes |
| `connection` | robot or broker to fleet control | yes |
| `zoneSet`, `responses` | fleet control to robot | optional |
| `visualization` | robot to display systems | optional |

- **Header on every message.** `headerId` (uint32 counter), `timestamp` (ISO 8601 UTC), `version`, `manufacturer`,
  `serialNumber` [S3].
- **State.** Position `x`, `y`, `theta`, `mapId`; velocity `vx`, `vy` in m/s and `omega` in rad/s; power supply
  `stateOfCharge` in %, `batteryVoltage` in V, `batteryCurrent` in A, `batteryHealth` in %, `charging`, `range` in m; loads
  with `weight` in kg; errors with level WARNING, URGENT, CRITICAL or FATAL; safety state with emergency stop MANUAL, REMOTE
  or NONE; operating mode (AUTOMATIC, SEMIAUTOMATIC, MANUAL, SERVICE and others); `driving`, `paused`; order progress
  (`orderId`, `orderUpdateId`, `lastNodeId`, node and edge states) [S3].
- **Timing.** State is sent on relevant events and at least every 30 seconds [S3].
- **Connection.** States ONLINE, OFFLINE, HIBERNATING, CONNECTION_BROKEN; sent retained; the broker publishes the robot's
  last-will message if it drops unexpectedly [S3].
- **Factsheet.** The robot declares its type, kinematics, maximum load mass, maximum and minimum speed (m/s), acceleration
  limits (m/s^2), dimensions (m), and protocol limits such as maximum string and message lengths [S3].
- **Conventions.** Metres; radians in -pi to +pi; right-handed map frame with z up; camelCase names; upper-case enums; NaN
  and infinity not allowed [S3].
- **Unknown and optional fields.** Fleet control sends only the optional fields the robot declared in its factsheet. A
  malformed order is rejected with VALIDATION_FAILURE; an order with optional fields the robot cannot use is rejected with
  UNSUPPORTED_PARAMETER [S3]. So VDA 5050 rejects where most binary formats skip.
- **New in 3.0.** Zones for free-navigating robots (restricted areas, one-way routes, areas needing approval), robots
  planning their own routes between waypoints, a standard power-saving action [S2].

### MassRobotics AMR Interoperability Standard

JSON over WebSocket; version 1.0 was released in May 2021 (snippet only) [S5]. The schema has two messages [S4]:

- `identityReport`, required: `uuid`, `timestamp`, `manufacturerName`, `robotModel`, `robotSerialNumber`,
  `baseRobotEnvelope`. Optional: `maxSpeed` (m/s), `maxRunTime` (hours), `cargoType`, `cargoMaxVolume` (m), `cargoMaxWeight`
  (kg), `chargerType`, contact details.
- `statusReport`, required: `uuid`, `timestamp`, `operationalState`, `location` (`x`, `y`, `angle` as a quaternion,
  `planarDatum` as a UUID). Optional: `velocity`, `batteryPercentage` (0 to 100), `remainingRunTime` (hours),
  `loadPercentageStillAvailable`, `errorCodes`, `destinations` and `path` (at most 10 points each).
- `operationalState` values: navigating, idle, disabled, offline, charging, waitingHumanEvent, waitingExternalEvent,
  waitingInternalEvent, manualOverride.

The schema sets `additionalProperties` to false, so extra fields fail validation, and it carries no version field [S4]. A
version 2.0 adding missions was described as in progress in 2022 (snippet only) [S5]; I could not confirm a release.

### Open-RMF

Open-RMF does not ask vendors to change their robots. Each fleet gets a **fleet adapter** that translates between the
vendor's fleet manager and RMF [S6]. Levels of control described: Full Control (RMF sends paths it can interrupt and
replace), Easy Full Control (the same, built from a config file and callbacks for navigate, stop and execute-action), and
Traffic Light (RMF can only pause and resume) [S6]. The adapter must keep RMF supplied with each robot's position, map,
battery level and whether its last request finished [S6]. Adapters plan against the shared traffic schedule of all other
vehicles and negotiate when routes conflict [S6].

Task allocation is an auction: the dispatcher broadcasts a `BidNotice`; each fleet adapter that can do the task replies with
a `BidProposal` carrying a cost; the dispatcher picks a winner (examples given: fastest to finish, lowest cost) and sends a
`DispatchRequest`. The task planner inserts a charging task when a robot lacks charge [S7]. This is the same shape as
LunarHaul's marketplace, and it is the natural seam for a learned scorer: the model produces the bid cost.

### ROS 2 and DDS

ROS 2 sits on DDS, whose RTPS wire protocol and standard API let several vendors' implementations be swapped [S8]. The
source I could open is the 2014 design article (last modified 2019). The current middleware documentation blocked my
request, so I could not confirm today's default implementation or cross-vendor caveats. DDS is a transport and typing layer;
it does not define what a rover says.

### ISO 3691-4

ISO 3691-4:2023 (second edition, June 2023) is a **safety** standard for driverless industrial trucks, including AGVs and
AMRs: requirements and how to verify them. It is not a communication interface (snippet only; the ISO page returned
HTTP 403) [S9]. It matters only as the model for what a safety case looks like.

## 2. What a fleet manager needs from a vehicle

| Field | VDA 5050 [S3] | MassRobotics [S4] | Open-RMF adapter [S6] |
|---|---|---|---|
| Identity | manufacturer + serialNumber | uuid, manufacturer, model, serial | fleet and robot name |
| Time of report | timestamp (ISO 8601 UTC) | timestamp | yes |
| Position and heading | x, y, theta + mapId | x, y, quaternion + planarDatum | position + map |
| Velocity | vx, vy, omega | linear, angular | not stated |
| Battery | stateOfCharge %, range m, charging | batteryPercentage, remainingRunTime h | battery level |
| Load | loads[], weight kg | loadPercentageStillAvailable | not stated |
| State | operatingMode, driving, paused | operationalState | request completed or interrupted |
| Errors | errors[] with four levels | errorCodes[] | interruption reports |
| Safety | emergency stop, field violation | none | none |
| Capabilities | factsheet | identityReport | fleet configuration file |
| Intent | node and edge states of the order | destinations, path (10 points) | planned route in the schedule |
| Link health | connection topic + last will | offline state | not stated |

## 3. Space-side standards

- **CCSDS Space Packet Protocol** (133.0-B-2, June 2020). A packet is a 6-octet primary header plus a data field of 1 to
  65,536 octets, so 7 to 65,542 octets in total. The application process identifier (APID) is bits 5 to 15 of the header,
  which is 11 bits [S10].
- **CCSDS Mission Operations.** The Message Abstraction Layer blue book is at issue 521.0-B-3, March 2024 (snippet only)
  [S11]. I did not open it or the monitor-and-control service books.
- **Bundle Protocol version 7** (RFC 9171, January 2022). Bundles are CBOR. The primary block holds version 7, control
  flags, CRC type, destination, source, report-to, creation timestamp and lifetime. Time is milliseconds since 2000-01-01
  UTC; lifetime is in milliseconds. CRC options: none, CRC-16 (X.25) or CRC-32C. Extension blocks include previous node,
  bundle age and hop count. For a block it does not understand, a node follows that block's flags: delete the bundle,
  discard the block, or report [S12].
- **LunaNet Interoperability Specification (LNIS).** Latest is version 5, dated 29 January 2025 and published 7 February
  2025, by NASA, ESA and JAXA, with Applicable Document 1 Volume A (the Augmented Forward Signal for navigation) [S13][S14].
  It covers communication services (real-time and delay-tolerant), position/navigation/timing services, messaging services,
  detection and information services, service access, provider-to-provider interfaces, and signal definitions for S-band
  and K-band proximity links [S14]. It states that Bundle Protocol version 7 "shall be used" for delay-tolerant service,
  with a CCSDS profile of RFC 9171 still in draft at the time [S14]. It lists IP over Wi-Fi and IP over 3GPP as lunar-surface
  wireless interfaces, says 3GPP frequency bands are "under investigation", and says connectivity over surface-to-surface
  links is "not specified in LNIS version 5" [S14].
- **3GPP on the Moon.** Nokia's LTE system flew on Intuitive Machines' IM-2 lander, which landed on 6 March 2025. Nokia
  said on 10 March 2025 that the system powered up and sent operational data to Earth; the planned first cellular call did
  not happen (snippet only; Nokia's pages returned HTTP 403 and 410) [S15]. One secondary source says the lander ran for about
  25 minutes; I could not confirm that. A NASA-funded Nokia study recommends LTE Release 12, 5G Release 15 and 5G sidelink
  Release 17 as minimums (snippet only) [S16]. I found no 3GPP study item specific to the lunar surface.
- **NASA Lunar Terrain Vehicle.** In May 2026 NASA awarded Phase 1 task orders of $219 million to Astrolab and
  $220 million to Lunar Outpost, for delivery by 2028 (snippet only) [S17]. I found no public LTV requirement document
  that defines a fleet or robot-to-robot message interface.
- **Other efforts.** NASA's Moon to Mars Interoperability Working Group manages standards including an International
  External Robotic Interface Interoperability Standard; NASA's LuCCI project and the DARPA-backed LOGIC consortium work on
  lunar interoperability (snippets only) [S18]. I found no IEEE working group on lunar surface fleet interoperability.

## 4. Compact binary encodings for microcontrollers

| Encoding | Size facts | Unknown data | Notes |
|---|---|---|---|
| CBOR (RFC 8949, STD 94, Dec 2020) | Integers 0 to 23 take one byte; self-describing, no schema needed | Decoders need not understand every tag; passing unknown items up is the recommended forward-compatible behaviour | Deterministic encoding: shortest forms, no indefinite lengths, sorted map keys [S19] |
| Protocol Buffers | Field numbers 1 to 15 take one byte of tag | Unknown fields are preserved by full implementations; never reuse a field number; mark deleted ones `reserved` [S20] | Needs the schema to decode |
| nanopb (protobuf in C) | 5 to 20 kB code; about 1 kB stack plus message structs; no malloc needed | Unknown fields are skipped and not preserved on re-encode | C99 required from version 1.0 [S21] |
| MAVLink 2 | 12 bytes of framing; payload 0 to 255 bytes; maximum 280 bytes with the optional 13-byte signature | Unknown incompatibility flag: drop packet. Unknown compatibility flag: ignore | Little-endian; CRC-16/MCRF4XX seeded with a per-message CRC_EXTRA byte derived from the field layout; trailing zero bytes are cut; extension fields are appended and excluded from CRC_EXTRA [S22] |
| CCSDS Space Packet | 6-byte header, 11-bit APID | Length field lets a receiver skip the rest | Payload layout is mission-defined [S10] |

**CAN bus.** Classical CAN carries 8 bytes per frame at up to 1 Mbit/s; CAN FD up to 64 bytes (with only the sizes 12, 16,
20, 24, 32, 48 and 64 above 8) at up to 8 Mbit/s in the data phase (snippets only) [S23]. CAN XL carries 1 to 2,048 bytes
[S24]. A status record must therefore fit in 8 bytes, or 64, or be split across frames.

**Versioning practice the sources agree on.** Put a version in every message or topic (VDA 5050 does both). Major version
changes may break; minor ones only add [S1]. Add new fields at the end (MAVLink extensions) or under new numbers (protobuf)
and never reuse a number [S20][S22]. Let the receiver detect a schema mismatch cheaply (MAVLink's CRC_EXTRA) [S22].

## 5. What this suggests for a vendor-neutral adapter layer

**Pattern.** Follow Open-RMF: one adapter per maker, translating the maker's native telemetry into one canonical record.
The fleet model reads only the canonical record and writes only bid costs or assignments.

**Minimum fields** (the intersection of section 2):

1. Identity: maker, model, serial or UUID.
2. Timestamp of the measurement, plus a sequence counter.
3. Position x, y, heading, and the identifier of the map or datum they refer to.
4. Velocity (linear and angular).
5. Energy: state of charge in %, and either remaining range in m or remaining run time.
6. Load: current mass in kg or percentage of capacity free.
7. Operational state from a small closed list (idle, moving, charging, waiting, manual, fault, offline).
8. Error list with severity.
9. Capabilities, sent once: maximum speed, maximum load, envelope, charger type.
10. Link state, with a last-will style "gone" signal.

**Units.** SI throughout: m, m/s, rad, kg, V, A; percentages 0 to 100; UTC time. VDA 5050 uses radians in -pi to +pi and a
right-handed frame with z up [S3]. No NaN or infinity on the wire; use an explicit "unknown". VDA 5050 separates "field
omitted" (cannot measure) from "empty array" (measured, nothing there) for loads [S3]; keep that distinction.

**Versioning.** Major.minor.patch in every message; adapters declare supported optional features up front (the factsheet
idea); fields are only ever appended; numbers are never reused.

**Failure handling.**

- *Unknown fields.* The standards split: VDA 5050 and MassRobotics reject, protobuf, CBOR and MAVLink extensions skip. For
  telemetry flowing up, skip and count. For commands flowing down, reject, as VDA 5050 does, because a half-understood
  command is unsafe.
- *Stale data.* Every record has a timestamp. VDA 5050 guarantees a state at least every 30 s [S3]; Bundle Protocol drops
  data past its lifetime [S12]. The adapter should attach an age to every record and the model should receive that age as
  an input or mask the vehicle out past a limit.
- *Lost link.* Use an explicit connection state rather than inferring it from silence.
- *Out-of-range values.* Clamp and flag in the adapter, so the integer model on the board never sees an input outside the
  range it was quantized for (see R1).

## Sources (all read 2026-12-14)

- [S1] VDA 5050 repository README. https://github.com/VDA5050/VDA5050
- [S2] VDA press release, "Version 3.0 of VDA 5050 released", 20 April 2026. https://www.vda.de/en/press/press-releases/2026/260421_PM_VDA_5050_EN
- [S3] VDA 5050 specification text, version 3.0.1 (characters 0 to 200,000 read; the last 15,417 not read). https://raw.githubusercontent.com/VDA5050/VDA5050/main/VDA5050_EN.md
- [S4] MassRobotics AMR Interop Standard JSON schema. https://raw.githubusercontent.com/MassRobotics-AMR/AMR_Interop_Standard/main/AMR_Interop_Standard.json
- [S5] MassRobotics, "Autonomous mobile robot standards published by MassRobotics" and Logistics Viewpoints on version 2.0 (snippets only). https://www.massrobotics.org/autonomous-mobile-robot-standards-published-by-massrobotics/ ; https://logisticsviewpoints.com/2022/09/14/massrobotics-amr-interoperability-version-2-0/
- [S6] Open-RMF book, "Mobile Robot Fleets". https://osrf.github.io/ros2multirobotbook/integration_fleets.html
- [S7] Open-RMF book, "Tasks". https://osrf.github.io/ros2multirobotbook/task.html
- [S8] "ROS on DDS" design article (2014, modified 2019). https://design.ros2.org/articles/ros_on_dds.html (the current page https://docs.ros.org/en/rolling/Concepts/Intermediate/About-Different-Middleware-Vendors.html refused access)
- [S9] ISO 3691-4:2023 catalogue page (snippet only). https://www.iso.org/standard/83545.html
- [S10] CCSDS 133.0-B-2, Space Packet Protocol, June 2020, sections 3.2.2, 4.1.2 and 4.1.3. https://ccsds.org/Pubs/133x0b2e2.pdf
- [S11] CCSDS 521.0-B-3, Mission Operations Message Abstraction Layer, March 2024 (snippet only). https://public.ccsds.org/Pubs/521x0b3.pdf
- [S12] RFC 9171, Bundle Protocol Version 7 (first 100,000 characters read). https://www.rfc-editor.org/rfc/rfc9171.html
- [S13] NASA, LunaNet Interoperability Specification page. https://www.nasa.gov/directorates/somd/space-communications-navigation-program/lunanet-interoperability-specification/
- [S14] LunaNet Interoperability Specification, version 5, 29 January 2025 (contents and pages 19, 21, 22, 39, 47 read). https://www.nasa.gov/wp-content/uploads/2025/02/lunanet-interoperability-specification-v5-baseline.pdf
- [S15] Nokia press release, 10 March 2025 (snippet only; HTTP 403). https://www.nokia.com/newsroom/nokia-and-intuitive-machines-deliver-first-cellular-network-to-the-moon-achieve-some-key-mission-objectives/
- [S16] Nokia SE&I study final review slides, NASA NTRS 20240003821 (snippet only). https://ntrs.nasa.gov/api/citations/20240003821/downloads/Nokia%20SEI%20Study%20Final%20Project%20Review%20Slides%20UDR.pdf
- [S17] NASA news release on Moon Base rovers and landers, May 2026 (snippet only). https://www.nasa.gov/news-release/nasa-provides-update-on-moon-base-rovers-landers-missions/
- [S18] NASA interoperability lecture, NTRS 20240010829, and DARPA LOGIC announcement (snippets only). https://ntrs.nasa.gov/api/citations/20240010829/downloads/Interoperability%20Lecture%208%2029%2024.pdf ; https://www.darpa.mil/news/2023/interoperability-lunar-infrastructure
- [S19] RFC 8949, Concise Binary Object Representation (first 100,000 characters read). https://www.rfc-editor.org/rfc/rfc8949.html
- [S20] Protocol Buffers language guide (proto3). https://protobuf.dev/programming-guides/proto3/
- [S21] nanopb overview. https://raw.githubusercontent.com/nanopb/nanopb/master/docs/index.md
- [S22] MAVLink packet serialization guide. https://mavlink.io/en/guide/serialization.html
- [S23] CAN in Automation brochure "CAN 1986 to 2021" and Bosch CAN protocols page (snippets only). https://www.can-cia.org/fileadmin/cia/documents/brochures/25_can_1986_to_2021.pdf ; https://bosch-semiconductors.com/ip-modules/can-protocols/
- [S24] CAN in Automation, "CAN data link layers: three generations". https://www.can-cia.org/can-knowledge/can-data-link-layer-generations

## Could not verify

- The exact release day of VDA 5050 3.0.0 (19 March 2026 in the earlier note; press release dated 20 April 2026).
- Whether MassRobotics 2.0 was ever released; its recommended report rate.
- The current default ROS 2 middleware and cross-vendor DDS caveats.
- Nokia IM-2 operating duration and LTE band; Nokia's own pages were blocked.
- Any public NASA LTV requirement on fleet or rover-to-rover messaging; any 3GPP lunar-surface study item; any IEEE effort.
- CCSDS Mission Operations service content beyond the title and issue date of the MAL book.
- Classical CAN and CAN FD figures against ISO 11898-1 itself (paid standard; trade-body and vendor pages only).
