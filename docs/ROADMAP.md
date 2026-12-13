# Development roadmap

[Playable status](STATUS.md) · [Original eight-milestone plan](research/master-plan.md) · [Planning estimates](research/budget.md)

The immediate priority is the visible PC world. The inn experiment preserves the five-player work while the Unreal team focuses on being present in a place, looking at your own hands and touching something that responds.

## What to build next

| Order | Change | Evidence required to finish |
| --- | --- | --- |
| 1 | Improve the same hand and leaf shot. Match palm creases, the nail rim, transmitted light under the leaf and the contact shadow. | Save the current take. Compare frames 8, 65, 105, 123, 177 and 232 at full size and in motion. Keep the camera and grip timing fixed. View the real reference in color and grayscale. |
| 2 | Join the inspection hands to the contact pose. Give the thumb and index finger independent joints and continuous contact. | Record the approach, stroke, release and interruption from the player view. No visible swaps, floating contact or nail clipping. The player can always walk away. |
| 3 | Expand touch to multiple plants, then add an everyday task. Start with picking up the inn key and turning it over. | The nearest visible target wins. A wall blocks touch. An unreachable key cannot be picked up. Test left and right approaches, plus different view angles. |
| 4 | Improve the quay at player height. Revisit bark, foliage, stone, rope fibers, fittings, faces, hair, cloth, sails, water and contact with boats. | Preserve the six waterfront cameras and time of day. Compare stills and real-time movement. Record actual frame times, memory, resolution and hardware separately from offline footage. |
| 5 | Run a graphics and controls trial on another Windows PC and a physical Linux gaming PC. | Start from the release download. Log renderer, drivers, startup time, active and idle frame times, stalls and visual differences. Retest after a completely fresh installation. |

The film reference is live-action daylight, convincing skin, convincing water and coherent movement. Keep film assets out of the game. Scalable PC rendering starts now. The cinematic 4K goal is aspirational. A 24 fps exported movie is not a frame-rate benchmark.

## Eight milestones for the shared world

| Milestone | What a player can do | Gate |
| --- | --- | --- |
| 1 · The inn | Five people visit, speak or type, compete for the last room and take back control from an offline character. | One transaction wins even on retry. Private details stay private. Test two people talking at once, reconnects and AI handoff. The browser test covers only part of this. |
| 2 · Quay and inn | Follow the crew from the ship, carry a crate, hand over the key and make a living. | Preserve item identity, money and work across both buildings, disconnects and saving. |
| 3 · One island route | Sail for supplies or wait at the inn for the delivery. | Delaying the boat changes prices, work and supper. Make an alternative delivery possible. |
| 4 · A living region | Walk into the wilderness, settle, trade and follow local history. | Eleven professions interact under the same rules for all actors. People age, jobs change, cargo moves and businesses can recover while players are away. |
| 5 · One gathering | Bring everyone to the harbor without splitting friends. | Increase from five in measured steps toward 50–100 humans. Check who can hear each other, service cost and consistency under load. |
| 6 · PC candidate | Return to a durable world on supported hardware. | Validate installation, migration, backups, restore, accessibility, moderation, ownership, asset rights and operating costs. |
| 7 · PC VR | Handle the same plant, parcel and key beside desktop players. | Match reach, results and authority across mouse, controllers and tracked hands. Check comfort, headset timing, handedness and seated access. |
| 8 · Standalone VR | Try a lighter client in the shared world. | Preserve shared rules and friends. Require device measurements and an acceptable visual and thermal budget before committing. |

## Systems to design alongside the town

**Residents.** Keep reactions, gaze and interruption on a fast local path. Measure time to visible reaction, first words, first sound and interruption separately. Test offline fallbacks. Verify what an NPC actually witnessed before allowing it to tell a story. A model can propose a sale. The simulation owns the transaction.

**Offline characters.** Display AI control clearly. Let players set budgets, permitted work, progression and social boundaries, review summaries, inspect allowed history and revoke learning. Apply privacy by segment. A person taking control cannot inherit another person's confidential exchange. Personal voice work proceeds as an opt-in research track with revocation and fictional alternatives. [Detailed acceptance tests](research/residents.md).

**History and loss.** Build a written mythology before simulating centuries of local history. Reproduce a starting state from a seed, evidence and ownership records. Test losing the inn, returning after a long absence, protecting a sentimental letter and rebuilding under insurance. Follow one household, one landmark and one imported object through the event.

**People and money.** The current team is the owner and AI assistants. The first shared test is five people. The original staffing and cost figures are scenarios. Revise them from measured workload and service usage before making spending decisions.
