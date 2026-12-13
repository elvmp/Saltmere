# Development master plan for PC and VR

> Planning archive · 13 December 2026 · [Current status](../STATUS.md) · [Project guide](../../README.md)
>
> This document records the original research and planning assumptions. Estimates, examples and milestones describe intent. See the status page for the playable features and test results.

**Start with five human players.** A merchant ship arrives as two of the five ask for the last room at the harbor inn. One speaks, the other types. The other three players test the innkeeper’s handoff, a private invitation and what a passerby can hear. The ship’s crew are NPCs.

The first playable PC region will center on a coastal town where someone can spend a whole evening making friends, earning a living or sailing to an island. The proposed tests below build toward 50–100 simultaneous human players plus NPCs and offline residents, then access to the same world from PC VR.

Read the [game brief](world-brief.md) for the agreed choices. Adjust available time, expenses and speech traffic in [Team, costs and operating assumptions](budget.md). You and AI assistants will build the first prototype. The proposed timings and test thresholds need validation.

## Decisions at a glance

**You and AI assistants will build the prototype.** The first result is a private Windows build for five human players. Use one provisional room, one fictional voice and the ship’s arrival to test a complete interaction before producing the quay. No paid developer, outsourced artwork or additional hardware is assumed.

| Outcome | Decision before expanding |
| --- | --- |
| 1. One booking | Can five people share one event, interrupt the AI and see only what each should know? |
| 2. The quay and inn | Is one evening worth repeating, even without taking a job? |
| 3. An island supply route | Does a late boat create interesting decisions on both shores? |
| 4. The living town | Can all eleven trades and multiple generations coexist with meaningful room for newcomers? |
| 5. The 100-player trial | Can one square handle the crowd, live conversations and offline residents together? |
| 6. PC release candidate | Can the team restore, moderate, afford and update the live town? |
| 7. Shared PC VR | Can desktop and headset players do equivalent work together comfortably? |
| 8. Standalone VR study | Can a headset running the client locally preserve the same opportunities? |

**Schedule the first experiment, then measure.** Allow a provisional 4–8 weeks and $250–$1,500 in incremental cash, assuming existing computers, skills and service access. Start locally with the tools already available. Record time spent, actual charges, working connections and missing dependencies after two weeks. Update the estimate from that evidence.

**Plan the quay after the five-player review.** Keep the same five people for early visits. Reuse the booking, privacy, speech and recovery work that passed. Estimate the next stage from measured hours per interaction and per finished location. The longer paid-team calendar in the cost study offers a comparison only.

### How the work fits together

| Track | Start when | Result needed for the next step |
| --- | --- | --- |
| Story and simulation | The port, player freedom and world rules are agreed. | Original mythology and founding constraints inform the history generator. The chosen history informs characters, architecture, trade and local memory. |
| Multiplayer and persistence | The first booking has a price, an owner, a deadline and a way to cancel. | One authoritative result, recoverable saves and a switch between human and AI control. Every profession reuses these rules. |
| Characters, conversation and safety | One resident has a reason to answer and a rule about what stays private. | Text and fictional speech, recognition, interruption, consent and reporting. Personal voice research proceeds independently. |
| Art and device testing | The size of one room, one body and one shared object is known. | A tested face, body rig, room, water surface and lighting budget. Measure them before commissioning the rest of the town. |
| Production and operations | The first test build can be packaged. | Costs per change, asset production rates, a repeatable release process, backup tests and support workload. |

**Dependency that matters most.** The innkeeper can greet a visitor immediately. Only the server can promise a room. Establish that distinction before expanding the same behavior to wages, freight, property, insurance, training and autonomous spending.

## Building the five-player prototype with AI assistance

**Division of work.** You direct the story, visual quality and player experience, decide on spending and judge the playtest. AI assistants help prepare the original story outline, implement the client and server, integrate speech, run repeatable checks and document results. The five testers provide real observations about trust, timing and whether they want to return. Later references to specialist roles describe responsibilities that one creator can cover in sequence during the prototype.

| Step · allow 1–2 weeks each | Work and prerequisites | Evidence to keep |
| --- | --- | --- |
| 1. Establish the baseline | Check the workspace, PCs, existing licenses and service access. Outline the original ship visit and give the innkeeper a reason to cooperate or refuse. Select a stable Unreal build for the trial. Package a desktop client and dedicated server. Confirm five clients can connect. Prepare a temporary room, a single bed inventory and a fictional innkeeper. | A repeatable build, engine and plugin versions, hardware inventory, service access checklist and baseline frame and network timings. |
| 2. Make a promise reliable | Let two automated clients race to book. Validate availability, price, funds and permissions together. Store one result with a unique request ID. Retry after a dropped response and restart. | A replay showing who owns the room, one charge, one receipt and the same result after reconnecting. |
| 3. Make conversation interruptible | Start with text and a simulated service, then test one authorized fictional voice. Start gestures locally. Stream a server-approved reply, interrupt mid-sentence and switch from AI to human control. Simulate a provider outage. | Time to first useful sound and text, interruption delay, cost per turn, error cases and a private conversation that stays private. |
| 4. Try to break the experience | Invite the five players. Signal the arrival with a ship’s bell and an NPC request at the inn. Reverse the winner, interrupt at confirmation and restore a save. Review the face, body and voice together. | A playable review session, failure log, costs, recordings made with consent and a recommendation to start the quay, revise the room or stop. |

**Five-player session.** Two guests compete for one room. A third player, the innkeeper, signs out and lets their identified AI handle the requests. A fourth, an invited friend, joins a private exchange. A fifth stands nearby and hears only public news. The innkeeper returns mid-sentence. Pause the private exchange, ask permission to resume and keep the earlier private comments out of the owner’s recap.

**Pass the booking and privacy tests.** Rotate roles and reconnect all five. Exactly one guest should hold the room, with one debit and one receipt. The friend can confirm what they heard. The passerby must receive no private audio, text or captions. Separately, automate 100 booking races across restarts and require zero duplicate reservations or charges. Measure 100 conversation turns per condition across repeated trials and count failed turns.

| Signal | Proposed target to investigate |
| --- | --- |
| First visible reaction | Within 100 ms in 95% of attempts |
| First meaningful text after sending | Median at most 500 ms and 95% within 1 second |
| First meaningful audio after the player finishes | Median at most 800 ms and 95% within 1.5 seconds |
| Silence after the player interrupts | Within 150 ms in 95% of attempts |

**If speech is slow.** Measure turn detection, memory retrieval, model delay, speech synthesis, transport and playback separately. Try shorter relevant context, nearby services and prewritten confirmations grounded in server state. Remeasure with player corrections. Keep text available. Never use a greeting or a nod to hide a late answer.

## From the inn to a complete region

### 2. The quay and inn

**Deliver a full evening for the same five.** A merchant ship arrives with a proposal for supper and lodging for twelve NPC crew members. One player can help the farmer deliver vegetables. A second can skip work, meet someone and eat. Test the same arrival with only NPCs at work. The twelve guests are a proposed story detail.

**Parallel work.** The art lead builds a wet quay, market entrance and lantern-lit inn. The character lead compares one original optimized human and one supernatural body. The design lead tests a simple character creator with independent ancestry and homeland choices. The team tries the same mug and doorway with mouse, controller and tracked hands early to catch scale and reach problems.

**Pass when** all five players can verify their part in the evening, including who accepted the delivery, who was paid and which guests got beds. A visitor can spend half an hour socializing without taking a task. On a second visit, a regular remembers the right interaction. Fix the route, activity or conversation if people cannot find a reason to return.

**Test whether the town draws people back.** Offer the five testers a second visit without a reward. Record who chooses to return, which character or place they remember and what they want to do next. Ask anyone who declines what got in the way. Follow up individually. Five accounts can reveal a problem but cannot establish a reliable retention rate.

### 3. An island supply route

**Test an entire supply chain with the same five players.** Split the group across the island and port, then exchange roles. Connect an island fishery, an NPC vessel, a small player boat, a mainland farm, one wilderness trail, a trader and the inn. A newcomer can learn of one real opening through a referral, a conversation or a notice. When filled, the job is no longer available even if a stale notice remains.

**Pass when** the same fish travels from source to customer with auditable quantity, payment and labor. Delay the supply boat and see whether the innkeeper changes the menu or negotiates a later meal. Compare an observed and an unobserved trial using identical inputs. A passive observer should never be enough to change a transaction.

**Change course if** boat travel loses passengers, duplicates freight or turns a return shortcut into free bulk delivery. Keep one authoritative route, trace every handoff and delay expansion until a passenger can reconnect mid-crossing and resume at the correct point.

### 4. The living town

**Deliver the whole first PC area.** Expand the harbor, forest, farmland, beaches, caves, open water and nearby islands from the verified route. Use the [eleven professions and test orders](social-worlds.md) to link food, lodging, transport, repairs and provisions. A player can practice by hand, delegate authorized work or use a learned routine.

**Run an unattended town.** Residents change careers, businesses, relationships and the environment. Compare a week with observers against a week without them. Stress a late delivery, a lost home, a business claim, a paid apprenticeship, an old character seeking longevity and an owner signing in at the exact moment an action completes.

**Pass when** workers share limits, prices and access rules across human and AI control. Stock changes balance against production, consumption and loss. A marked cup and a private letter return exactly once. A co-owner cannot read the letter. A character can decline a permanent transformation, continue a peaceful life and recover a valid home destination.

**Test the pace twice.** Use controllable time for centuries of prehistory and for edge cases such as aging. Then run the five-real-hour daylight cycle continuously. Verify that a delayed delivery can change a bridge project intended to take one to two real weeks. Construction, aging and training must keep independent clocks.

**Measure content production.** Time how long it takes to bring one street, an inhabited interior and an island landing from first sketch to playable condition on all three PC tiers. Include collisions, navigation, lighting, crowd behavior, sound and interaction tests. Price the remaining locations using that observed effort. If the estimate exceeds available capacity, revise the schedule or agree on a smaller footprint before repeating the work.

### 5. The 100-player trial

**Progress from rehearsals to real people.** Keep the initial tests to five humans. After those sessions work reliably, try synthetic loads separately. For the later regional trial, propose 10, 25, 50 and 100 human participants in successive sessions. Bring the full group into one square with visible NPCs and offline characters. Record their counts separately. Repeat with people spread across the islands, then in a crowded market with conversations, trades and AI takeovers in progress.

**Stress simultaneous speech.** Record one, two and five active speakers in the pilot. For later capacity planning, simulate 10, 25 and 50 people speaking to distinct AI residents at the same time. Test provider limits with a simulator before any authorized live trial. Capture active streams, rejected requests, wait times and costs. Preserve text and explicit transaction status if speech becomes unavailable. Report which loads were simulated and which ran end to end.

**Pass when** all 100 can share the gathering, find friends, see consistent gestures, buy the last item once and switch to a private conversation without leaking audio or captions. Run a two-hour peak session and a proposed 72-hour endurance test. Report frame time distributions, network delay, server work per update, worst pauses, memory growth, concurrent conversations and cost per player-hour.

**If the trial misses a target,** reduce the cost of distant animation, character appearance, replication and background work first. Retest the exact crowd and weather. If capacity still fails, report the measured ceiling and revise the architecture before promising that capacity. Splitting friends into invisible copies of the market fails the shared gathering test.

## PC release and VR

### 6. PC release candidate

**Deliver a version the team can operate.** Test installation and patching on clean Windows PCs. Introduce live support, voice and text reporting, blocking, muting, appeal handling, accessible menus, subtitles and input remapping. Assign an operator for outages and a human reviewer for reports about AI or other players. Rehearse a database restore and a rollback without duplicating purchases or resurrecting deleted voice data.

**Before public enrollment,** choose launch territories, age policy, service languages, distribution, pricing and support hours. Have qualified reviewers check the proposed consent, speech processing, disclosures, retention, moderation and rights for those territories. For any wider test, extend the personal voice pilot only to verified, consenting adults until a broader policy has been reviewed. The team must be able to disable individual or global personal voice playback and preserve text access during an incident.

**Distribution assumption.** Steam is a candidate. If selected, allow a planning buffer of eight to ten weeks inside this stage. [Steam onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) lists a 21-day wait after paying the fee for initial titles and at least two weeks with a public Coming Soon page. [Steam Direct](https://partner.steamgames.com/doc/gettingstarted/appfee) lists $100 per product plus applicable taxes. Recheck these terms before booking a release.

**AI and engine checks.** Review [Steam’s content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) for AI-created material and live dialogue safeguards. If using Unreal, review the [current license and royalty rules](https://www.unrealengine.com/eula/unrealengine) and [Epic’s release process](https://www.unrealengine.com/release) before earning revenue. Model the standard 5% on eligible royalty revenue after the first $1 million lifetime exclusion, then check other exclusions and store terms. Distribution and licensing depend on decisions still to come.

**Pass when** a new tester can install, get help, leave a conversation, return to a reliable save and remove consent. A support drill should show who owns each alert, when to disable a service and how to recover. Require a reviewed operating budget, tested backup, clear disclosures and a separate release decision. A missed cinematic stretch target alone should not block the review.

### 7. PC-powered VR in the same world

**Preserve the character and the economy.** After desktop PC, add a headset client using [OpenXR through Unreal](https://dev.epicgames.com/documentation/unreal-engine/developing-for-steamvr-in-unreal-engine). Support seated and standing play, adjustable reach, turning options, legible captions, voice controls and an equivalent way to work with the microphone off. Test wired and wireless PC connections. If using Steam, evaluate its [VR launch settings](https://partner.steamgames.com/doc/features/steamvr/settings).

**Pass when** a PC player and a headset user can swap jobs halfway through serving twelve meals. Both see twelve servings, the same guests, one payment per worker and the correct remaining stock. Compare comfort and frame delivery at each chosen headset’s refresh rate. At 90 Hz, the interval is about 11.1 ms before overhead. Test hand tracking loss, putting the headset down and a return via desktop.

**If performance falls short,** change the headset lighting profile, shadows, hair, distant geometry and texture budgets. [Epic describes Nanite and Lumen in XR as experimental](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-and-lumen-for-xr-in-unreal-engine). Retain a path that works without them. Profiles may differ in detail while the same people, objects and abilities remain available.

### 8. Standalone VR feasibility and later growth

**Study one real headset after PC VR works.** Pick the device at that point. Test the inn, quay and busiest crowd in a build running on the headset, with speech and world simulation still served remotely. Run for at least 30 minutes per condition and log frame pacing, sustained temperature behavior, memory, battery, comfort and readable faces. Repeat the handoff and private conversation tests.

**Decision.** If the device sustains its selected refresh rate and social parity, estimate a full standalone port using the measured art conversion and testing effort. Otherwise reduce rendering demands and retest, or defer. The estimate ends with the study. A full standalone release would need a separate plan.

**Before shipping another region,** run the ferry route both ways. A visitor should be able to meet friends immediately, prepare for a dangerous trip and move home without losing possessions. Close a crossing mid-journey. The visitor must be able to reach their primary home with personal belongings and permitted discoveries, while commercial cargo and future access still follow local rules.

**Expanding the planet.** After the first region is stable, cost a second district from measured staff weeks per street, interior, profession, ancestry and local custom. Test one route to a culturally distinct settlement, then a different technology level and a supernatural crossing. Use the same identity, trade, privacy and history records across every border.

**Future settings.** Compare mountains, redwood forest and oasis settlements, a 1950s region, a contemporary harbor and a metropolis inspired by New York. A first modern district must demonstrate why local homes, work, transport, communication and costs differ. The region order and total city count remain future product decisions.

## The work that spans milestones

### An original history with an open future

**Before building the district,** use the [story research](story-research.md) to identify the human stakes of leaving home, making friends and choosing a life. Write an original premise, creation stories, ancestry and culture guides, founding events and the initial reason this ship visits. Give the captain, innkeeper and local suppliers conflicting needs and credible alternatives. Leave the outcome to the inhabitants.

**Before populating the town,** generate centuries of decisions from those starting conditions. Keep a reproducible starting state, dated events and family and ownership records. Preserve the difference between fact, witness testimony and local myth. Try multiple histories and reject a world where the port cannot support trade or the planned civilizations have no plausible way to coexist.

**Before the first regional trial,** follow three threads from history into play. Trace one landmark to its builders, one family obligation to its living participants and one imported object to its trade route. Verify that a new arrival can discover a story, take paid work and make a friend using text alone. See the [realm and travel studies](realms.md).

### Technical ownership

| Part of the game | Proposed responsibility | Failure the test must expose |
| --- | --- | --- |
| Unreal client | Show the world, animate early reactions, display the AI label and send requested actions. Use shared actions for PC and VR controls. | A local animation succeeds while the server refuses the sale. Restore the correct object and explain what happened. |
| Dedicated game server | Check identity, reach, current control, commitments, price and inventory. Decide each transaction once. | Two people ask for the last room, or a stale AI command arrives after human takeover. |
| Persistent simulation | Advance work, resources, relationships, aging and construction at meaningful events. Use the same ownership and time accounting on both sides of the visibility boundary. | Restart just before a lesson completes or join a ship in transit. Confirm no skipped or duplicated event. |
| Durable records | Keep transactions, current assignments and history in a relational database. Use snapshots to restore a region. Keep personal speech, model versions and deletion records separate. | Restoring an old snapshot brings back revoked permissions, lost work or a deleted voice. |
| Dialogue and speech | Select authorized memories, generate interruptible speech and text, and ask the game server to perform actions. | A model invents a booking or a hidden listener hears private audio. |
| Operations and review | Track service health, cost, reports, privacy requests and build versions. Limit access to the staff who need it. | An outage or a complaint cannot be traced without recording everyone’s conversations. |

**One source of truth for actions.** Each booking request names the character, the authority currently controlling it, the intended action and a unique request ID. The server verifies the terms and returns the recorded outcome for repeated requests. On takeover, change the control version, cancel the pending speech stream and reject actions still carrying the old version.

**Separate routine life from conversation.** A resident who catches fish, eats lunch or pays rent can follow ordinary simulation rules without generating speech. Store the intent, relevant time and outcome. When someone approaches, reconstruct where the resident should be and what they know. Use dialogue generation for the exchange and validate any proposed change against the same rules as a human action.

**Protect the handoff.** Try a character authorized to spend up to 30 coins a day, pursue a trade and decline relocation. Give them two simultaneous 20-coin offers. Only one can succeed. Confirm the owner can inspect that commitment without reading private remarks. Then revoke the budget, sign in while the AI is talking and replay the pending request after a restart.

**Infrastructure proposal.** Start in one test region near the invited cohort. Separate a Windows desktop client from a Linux dedicated game process, simulation worker, database and encrypted storage for approved voice samples. Measure actual service latency before selecting a region. [Epic’s dedicated server guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-dedicated-servers-in-unreal-engine) describes the source build and C++ setup for its example. Verify the chosen engine and plugin versions with a packaged build early.

**Build and recovery.** Keep large binary art under version control with a locking workflow. Produce repeatable builds on a clean machine. Separate development, staging and live data, track schema versions and test forward and backward compatibility. Restore to a separate environment and reconcile the latest consent and deletion records before anyone can connect.

**Proposed recovery drill.** Interrupt one running region after a settlement. Preserve every acknowledged transfer and restore service in a test environment within one hour. Reconcile balances and ownership, replay no payment twice and confirm withdrawn consent stays withdrawn. If the payment record cannot be trusted, pause new transfers and let players inspect their last confirmed receipts while the team reconciles the records.

### Faces, voices and player safety

**Character production.** Inspect the earlier Marcus Blender study as a reference for gaze, facial deformation and dialogue timing. Use original, rights-cleared bodies, clothing, hair and faces. Compare [Unreal’s optimized MetaHuman assemblies](https://dev.epicgames.com/documentation/en-us/metahuman/assembly) at close, conversational and crowd distances. Check the shortest and tallest bodies against the same chair, door, deck and table. Validate motion, teeth, hands and eye contact on both PC and VR.

**Rendering comparison.** From the first build, target 1080p on RTX 4060 and 1440p on RTX 5070 Ti at 60 rendered frames per second. Pursue 4K at 60 on RTX 5090 as a stretch. Use the same weather, crowd and route. Record internal resolution, slowest frames, CPU and GPU times, memory and visible changes. Keep frame generation off for the baseline. Compare reflections and skin with path-traced reference stills and test advanced lighting separately.

**Voice and text.** Test Deepgram for streaming recognition, Claude for dialogue and Azure Speech or Deepgram for fictional voices. Keep voice and text tied to the same permitted facts. The game must respond to a typed correction even while earlier audio is playing. Measure every step, then decide which provider combination earns its cost.

**Test what people remember.** Stage a public rumor about an overdue ship and give one witness a private correction. Change consent halfway through a conversation, then return as the owner. Check the usual recap, requested detail, learned style, the witness’s public replies and an unrelated resident’s account. They should reflect who could hear each part and who agreed to each use. Keep confirmed trade records separate from gossip.

**Personal voice pilot in parallel.** Check service terms, verification, unscripted offline dialogue and update support before enrolling volunteers. Use a private preview and one activation, then versioned automatic improvements from eligible speech. Compare against the last approved model, preserve rollback and prove deletion. If managed options fall short, evaluate a suitably licensed model that the team hosts. Personal speech can stay off while the PC town runs.

**Test harm and recovery.** Block, mute and report a player and their offline AI. Confirm an invitation cannot override a block. Check a misleading AI reply, a private conversation that changes audience, a revoked clip, an interrupted booking and a text-only session. Use opt-in evaluation data and avoid raw voice in ordinary logs. The [technical studies](residents.md) detail provider limitations, fallback and timed tests.

## What should change the plan

| Evidence | Owner and action |
| --- | --- |
| The opening is impressive but people have no reason to return. | Design lead tests recognition, recurring work, home and friendships before adding travel destinations. |
| Residents crowd out new players or earn endlessly. | Economy lead compares wages, working hours, first orders and price changes with and without human intervention. Correct the shared labor and resource rules. |
| The 100-person market slows down. | Engineering and art leads isolate simulation, network, GPU and animation costs. Repeat with the same crowd after each change. |
| A voice provider is too slow, too costly or cannot support the intended use. | Speech lead keeps fictional voices and text available, reports the missing capability and evaluates the self-hosted alternative. |
| A payment, personal item or private exchange appears twice or reaches the wrong person. | Services lead pauses expansion, reproduces the failure, corrects the authority or privacy rule and repeats the recovery tests. |
| The schedule assumes more people or funding than are available. | Producer keeps the one-room experiment, revises the calendar from actual throughput and leaves the full town as the objective. |

**Review each commitment separately.** Keep the playable build, a short recording made with consent, a cost summary, a list of defects and the test results. Confirm the next commitment after reviewing that evidence. No project implementation, voice recording, purchase or public release is authorized by this planning document.
