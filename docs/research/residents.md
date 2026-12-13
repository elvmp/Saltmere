# Believable characters on PC and VR

> Planning archive · 13 December 2026 · [Current status](../STATUS.md) · [Project guide](../../README.md)
>
> This document records the original research and planning assumptions. Estimates, examples and milestones describe intent. See the status page for the playable features and test results.

A resident can turn toward a player immediately, remember an earlier promise and act on it at the right moment. Each behavior has a different technical cost. The main uncertainty is how soon a player will hear a meaningful answer during a busy multiplayer session.

## One conversation to test

A traveler reaches a dock and asks a familiar ferryman, “Did my sister make the crossing?” A friend stands nearby. The player starts to correct the name halfway through the answer.

1. **Notice the speaker.** A local animation turns the ferryman’s eyes and head as the player approaches. His routine continues until there is a reason to interrupt it. [Unreal StateTree](https://dev.epicgames.com/documentation/unreal-engine/overview-of-state-tree-in-unreal-engine?lang=en-US) is one option for managing these transitions.

2. **Work out what he knows.** The [game server](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine) checks what the ferryman witnessed, who can hear the answer and what he may disclose. If he never saw the passenger, he can say so. A convincing reply can express uncertainty.

3. **Answer in the chosen medium.** Typed input can go straight to the conversation service. For voice, [Deepgram Flux](https://developers.deepgram.com/docs/flux/quickstart) can detect the end of a turn. [Claude](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-latency) can stream a response. [Azure Speech](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-lower-speech-synthesis-latency) can start processing text in pieces. These are candidates for testing.

4. **Let the player interrupt.** Stop audio and mouth movement together, cancel unfinished work and listen to the correction. Save only what the player actually heard and what the game confirmed. A spoken promise should lead to an action the ferryman can carry out.

5. **Come back tomorrow.** The ferryman still has a schedule and a relationship with each player. Verify that a friend who was absent cannot extract private details by asking the same question.

### Who can follow a conversation

**Public and private speech have different audiences.** Nearby people, including NPCs and offline AI characters, can follow public speech or text and join in. Only invited participants receive a private exchange. Moving closer cannot grant access.

**Proposed design.** Show the audience before the player speaks or types. Check membership before sending voice, text, captions or requests to an AI character. When the audience changes, wait for the change to take effect before sending the next words. Keep the decision to remember or share information separate from permission to hear it.

| Market test | Expected result |
| --- | --- |
| Ask publicly for a herb. | A nearby herbalist can offer help. A character across town receives nothing. |
| Switch to a private conversation with a friend. Name a price. | The friend receives the price. A nearby merchant and an uninvited offline character receive no audio, text or captions and cannot use it to set a price or add it to a recap. |
| Resume public conversation and ask what the herb costs. | The merchant can offer a price using public information. No part of the private exchange appears in the reply. |

[Vivox for Unreal](https://docs.unity.com/en-us/vivox-unreal/developer-guide/channels/positional-channel-properties) supports voice that fades with distance. Its [crowd guidance](https://docs.unity.com/en-us/vivox-unreal/developer-guide/channels/large-3d-channel-settings) warns of audio problems when many participants cluster together. [LiveKit’s track permissions](https://docs.livekit.io/transport/media/publish/) and [selective subscriptions](https://docs.livekit.io/transport/media/subscribe/#selective-subscription) illustrate how to control who receives audio. These are separate candidates for testing. A quiet voice may still reach a bystander’s device, so test actual delivery.

## How to judge speed

Measure from the player’s device, including network transit, queueing and playback. Candidate limits below are goals for a trial. The 95th percentile is the time within which 95 out of 100 comparable attempts should finish.

| Player experience | Start and finish | Proposed target |
| --- | --- | --- |
| A visible reaction | Local cue to first visible movement | Within 100 ms in 95% of attempts |
| Typed reply | Send to first meaningful words | Median 500 ms or less, 95% within 1 second |
| Spoken reply | Last sound from the player to first meaningful audio | Median 800 ms or less, 95% within 1.5 seconds |
| Interruption | Player resumes speaking to silence from the character | Within 150 ms in 95% of attempts |

Report long pauses, canned lines, failures and misheard interruptions separately. A nod cannot count as a spoken answer. Treat either reply target as open until players judge it and end-to-end trials confirm it.

Deepgram advertises roughly 260 ms for turn detection alone. [Starting to generate early](https://developers.deepgram.com/docs/flux/configuration) risks wasted calls if the player resumes. [Push to talk](https://developers.deepgram.com/docs/flux/agent) offers an explicit end signal. Confirm support for the intended [languages and models](https://developers.deepgram.com/docs/models-languages-overview) before choosing a service.

Test first use and repeated calls, slow networks, overlapping voices, a crowded square and an outage. Record simultaneous conversations separately from logged-in players. Include recognition minutes, model tokens, synthesized speech, retries and memory processing in cost estimates. [Deepgram limits](https://developers.deepgram.com/reference/api-rate-limits), [Anthropic limits](https://platform.claude.com/docs/en/api/rate-limits) and [Azure quotas](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-services-quotas-and-limits) apply to different units. Account access, pricing and performance still need verification.

## What makes characters feel alive

A [study of 25 simulated agents](https://arxiv.org/abs/2304.03442) found that observation, planning and reflection contributed to believability. It leaves large multiplayer worlds untested. [The Lord of the Rings Online’s Neighbours](https://www.lotro.com/news/lotro-neighbours-intro-en) shows another route. Visits, shared experiences and personal stories make a relationship visible over time.

**Autonomy is a requirement.** Residents can take action and complete major projects while nobody is connected. The town’s ability to change must continue when no one is present to hear a conversation.

**Proposal to evaluate.** Keep track of people’s goals, resources, work and relationships on the server. Advance jobs and trade even when no one can see them. Use a language model for conversations that need it. Keep public events separate from personal memories, and let the game validate bookings, transfers and construction before a resident reports the result.

**Proposed test.** Compare the same town with one silent observer and with no connected players. Check that residents can pursue the same goals and that actions, goods and payments occur only once when someone reconnects. Record the cost of running an unoccupied town separately from the cost of live conversations.

### How to distinguish a report from an event

In the [Generative Agents experiment](https://dlab.epfl.ch/teaching/spring2024/cs727/papers/park2023generative.pdf#page=15), researchers followed news of a mayoral candidate and a party through a town of 25 agents. They also observed agents inventing details. That makes it worth checking how a story changes as people repeat it.

**Proposed design.** For a memorable public report, keep a short account of the claim, who heard it from whom, when it was heard and whether anyone witnessed the event. Give each character access only to what they could know. The game can track the original source without revealing it to every listener.

**Proposed check.** Three people repeat a single traveler’s story about a flood. Count one original report. Let a buyer change an order, but verify that the story alone cannot damage the mill or destroy its stock. A correction should reach characters through their own experiences or contacts. Check that forgotten details and private remarks stay out of later retellings.

## From five players to a crowded market

**Start with five human players in a private PC session.** Count nearby NPCs and AI characters of offline players separately. Measure single, overlapping and five-way conversations. Track how many people are visible from a stall and how many are logged in. Use the results as a baseline for the later target of 50–100 humans across the port, mainland, coastal waters and nearby islands.

**One square at any distance.** Keep everyone in the same gathering. Show the richest facial, clothing and animation detail available on each PC for people nearby. Simplify distant characters gradually while preserving identity, position and actions.

**Proposed test with two friends.** One wears a distinctive coat, waves across the market and walks toward the other. Check both screens for sudden changes in the face, clothing or gesture. The friends meet at a stall and watch someone buy the last item. Verify that both see the same buyer and the same empty shelf.

**Proposed test.** Repeat the same market day with the initial five and later with 50 and 100 players. Hold the weather, crowd behavior and starting inventory steady. Run each tier on its reference PC, then compare all tiers on the same machine to isolate differences in settings.

| Trial | What changes | What to check |
| --- | --- | --- |
| Players spread out | Some explore the woods while others trade. | Measure server update time, network traffic per player and PC frame times. |
| Everyone meets in the square | Move the same players together. Keep the number of conversations fixed. | Check movement, recognizable faces and gestures at several distances. Can two friends find one another? |
| Trading and speaking | Add simultaneous trades and overlapping conversations in steps. | Measure time to confirm a sale and time to the first meaningful spoken reply. Verify that only one buyer receives the last item. |
| More residents offscreen | Add NPCs and offline workers outside the market while holding the visible crowd steady. | Check server cost and whether the same hours of work still produce the same pay and stock. |

**Proposed crossing test.** Repeat the dispersed trial with an NPC ship and a player piloting a small boat toward the same island. Compare what a passenger, the pilot and a friend on the quay see and hear as the boats depart. Confirm that each arrival registers once, the correct travelers unlock the destination and a shipment stays on its vessel when a player takes a faster return trip.

Unreal can [decide which objects need updates for each player](https://dev.epicgames.com/documentation/unreal-engine/actor-relevancy-in-unreal-engine). Epic’s [MassGameplay overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-gameplay-in-unreal-engine) describes separate controls for how residents look, how often their behavior updates and which details travel over the network. These are candidates to test. No capacity has been demonstrated for this town.

## When an offline player’s character takes over

**The character acts independently within its player’s rules.** The player sets limits on spending, relationships, commitments and major decisions. The character learns how the player behaves, jokes, speaks and responds to different people. Anyone interacting with it must know when the player is away and AI is in control.

**Example.** A regular visits the bakery after the owner has logged out. The character remembers their usual order, calls them by a familiar nickname and sets aside their favorite loaf. The customer asks for a week’s bread on credit. If the owner permits sales but forbids credit, the character can offer a smaller order for payment today. It cannot grant credit even if the owner often does that in person.

**Proposed checks.** Apply the current rules before the character agrees to a deal and again before it changes anything in the world. If a player sets a daily spending limit of 100 coins and the character has spent 80, it can spend at most 20 more that day. A friendly request, several small purchases or a new conversation cannot raise the limit.

### What another player could see and hear

| Moment | Proposed indication |
| --- | --- |
| A visitor approaches | A persistent nameplate says “Mira · Player offline · AI active” in readable text. |
| A visitor joins by voice alone | A brief spoken notice identifies the AI before its first reply. Someone joining mid-conversation receives the same notice. |
| A message or offer arrives | Keep the AI label with the message or offer, including in history after the player returns. |
| The owner takes control | Update the status immediately. A short sound and visible notice announce the change. Participants in a confidential exchange see a choice to continue or leave. |

### What the character learns

**Continuous learning with player control.** The character learns from authorized gameplay, decisions, conversations and voice patterns. A player can inspect what it learned, correct a mistaken inference or delete it. Learning a habit never gives the character permission to do something its player has forbidden.

**Private conversations require everyone’s consent for learning.** With that permission, learn how the player uses humor, phrases ideas, responds emotionally and changes tone with different people. Exclude confidential facts. Treat the choice to share a recap and the choice to reproduce someone’s voice as separate permissions.

**Proposed test.** A player gently reassures a worried friend in private. If both agree to learning, the player could later review a note such as “I tend to listen before giving advice.” The note and the AI’s future replies should reveal nothing about the friend’s worry. Repeat with one participant declining. That exchange should add no personality preference.

**Proposed check.** After a few sessions the character learns that the player jokes with everyone. The player corrects this to “only with close friends.” A friend and a new customer visit while the player is away. Check that the character uses the corrected preference. Then remove the preference and check that an old summary does not bring it back.

**Proposed separation.** Keep learned preferences, the character’s offline experiences and the game’s record of completed actions distinct. Deleting a preference for a particular merchant should stop the character favoring that merchant. A sale that already happened should still appear in the ledger. AI-generated behavior should never count as evidence that the player personally made the same choice.

### Conversations while the player is away

**Participants control what the owner learns.** The recap summarizes permitted conversations and significant memories. A private exchange can appear as a summary, include detailed history if everyone agrees, or stay confidential. The owner still sees confirmed transactions and commitments.

**A proposed test.** Mira orders two loaves for noon and explains that she plans to leave her guild. The baker’s AI accepts the order. Compare the owner’s view under the three privacy choices.

| Privacy choice | What the returning owner can see |
| --- | --- |
| Summary | A short account of the guild conversation and the confirmed order. |
| Detailed history | The summary, the confirmed order and the full exchange everyone agreed to share. |
| Confidential | A confirmed order for two loaves for Mira by noon. The conversation and her plans stay private. |

**When the group changes.** Apply the most restrictive choice of everyone present to each part separately. A participant can later restrict access to an earlier part they joined. A late arrival cannot change the permissions for the time before they joined.

| Proposed group test | What the owner can access in the game |
| --- | --- |
| Mira and the baker’s offline character agree to detailed history. | The first part is available in detail. |
| Niko joins, asks for confidentiality and places an order. | The earlier part stays available. During Niko’s visit, the owner sees only the confirmed order. |
| Niko leaves. Mira chooses a summary for the rest of the conversation. | The last part appears as a summary. Niko’s conversation stays confidential. |
| Mira later restricts the first part to a summary. | The first part now appears only as a summary. The middle and last parts and the order stay as they were. |

**Proposed check after a change.** Reopen the recap on another device and ask the character about the visit. Check that old summaries, previews, captions and the character’s answers respect the new limits. Restricting future access cannot undo what someone already read or heard.

**Proposed controls.** Show the audience and recap setting before anyone speaks. Keep permission to share a recap separate from permission to learn a personality or reproduce a voice. Check that the reason for a confidential order cannot surface in the order notes, through a later question to the AI or in the owner’s notifications.

**Proposed accuracy check.** Compare an invitation, a tentative answer and a confirmed booking. Only the booking should show as a commitment. The recap should make clear which actions the AI took and should never turn a private exchange into a public event.

**Proposed news check.** First select reports the character can access, then summarize them. Keep the speaker or publication, place, time and any later correction with each report. Test whether a private conversation, a correction from another town or a job already filled can accidentally appear as current public knowledge. A summary should say when a job was advertised. The employer confirms whether it is still open.

**A player returns mid-conversation.** The owner takes control immediately and everyone present gets a clear signal. The confidential conversation pauses until everyone agrees to continue with the owner. The owner sees confirmed commitments and cannot access earlier confidential remarks.

**Proposed test.** Sign in while Mira is speaking and the AI has a reply ready. Check that the player can move immediately, the AI stops speaking and the order appears exactly once. No pending audio, text or captions from the confidential exchange should reach the owner or spill into public chat. After everyone agrees, resume with fresh messages.

### Learning a personal voice through play

**Players can choose fictional or personal voices.** With the player’s permission, the game learns from their own speech in the background over hours of voice play. Players can keep using a fictional character voice. The game must still identify the AI whenever it takes control.

**Two tests run in parallel.** The first PC town supports fictional voices and text for everyone. A smaller group of volunteers tests personal voice learning, verification, approval and automatic updates at the same time. The larger town test can go ahead even if personal voices are still being evaluated.

**Proposed comparison.** Use the same market conversation with a fictional voice and a volunteer’s personal voice. Track the first meaningful spoken response, how naturally players interrupt, and whether friends recognize the speaker. Pause an update, restore an earlier version and request deletion before expanding the group.

**Proposed collection rules.** Keep the feature off until the player opts in. Show when learning is active and let them pause it. Consider only speech the player intentionally transmits in the game. Exclude muted time, incoming voices, AI speech, room conversations and clips with another speaker. Skip private exchanges unless everyone has specifically agreed to voice learning. Permission to learn conversational style is separate.

**Proposed progress example.** After four hours in town, a player has spoken for 45 minutes. Ten of those minutes contain music or another speaker. The progress display credits 35 minutes of usable speech. Test whether a noisy room, shared microphone or poor connection can cause the wrong voice to be included.

**Approve once, then improve automatically.** The player verifies their voice, hears a private preview and approves the first version. Later improvements happen in the background without repeated approval prompts. Players can pause learning, switch back to an earlier version or delete the personal voice.

**Proposed update process.** Continue speaking with the current version while a new one is prepared. Compare them on the same greeting, an excited reunion and a quiet conversation. Check speaker identity, clarity, resemblance and response time. Keep the current version if the update fails a check. Switch only between conversations.

**Proposed checks.** Pause learning during an update and confirm it cannot activate. Revert an update and check that it stays reverted after the next login. Delete the personal voice while a reply is waiting and verify that the game stops collection and playback and prevents old versions from returning. Track deletion by the provider separately.

[Layer’s voice training guide](https://help.layer.ai/articles/2949469270-train-a-voice) describes keeping the current voice available while a replacement trains and letting creators switch back. That example concerns a production tool. An automatic update process for verified players in live multiplayer still needs to be tested.

### Voice feasibility

[Microsoft’s intended uses for Personal Voice](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/speech-service/text-to-speech/transparency-note#intended-uses-for-personal-voice) allow certain game experiences with constrained speech and exclude open-ended or user-generated dialogue for applications. That rules out Azure Personal Voice for these free conversations under the documented terms. Ordinary character voices remain a separate evaluation.

[ElevenLabs’ Professional Voice Cloning](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning) requires speakers to create and verify their own voices. They can share a verified voice privately. Its [use policy](https://elevenlabs.io/use-policy) addresses consent and impersonation. The game still needs to confirm support for autonomous multiplayer dialogue, revocation, provider deletion, cost and latency.

[ElevenLabs’ recording guide](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/professional-voice-cloning) recommends at least an hour of audio and ideally close to three for best results with its professional option. Its [API guide](https://elevenlabs.io/docs/eleven-api/guides/how-to/voices/professional-voice-cloning) describes uploading samples, verifying the speaker and starting training. This suggests collecting clean samples over several sessions and preparing a voice separately. It leaves continuous updates from gameplay and support for this game’s enrollment process unproven.

**Another candidate for a small pilot.** [OpenAI’s custom voice guide](https://developers.openai.com/api/docs/guides/custom-voices) describes recorded consent, a matching sample of up to 60 seconds and real-time playback for eligible customers. The limit of 20 recorded voices per organization restricts the size of the pilot. The guide leaves the game’s hours of learning, automatic improvement, independent identity checks and permission for free conversation while the owner is away unverified.

**Proposed revocation test.** Stop playback and learning immediately in the game. If using this candidate, track [deletion of the voice](https://developers.openai.com/api/reference/resources/audio/subresources/voices/methods/delete) and [deletion of the consent recording](https://developers.openai.com/api/reference/resources/audio/subresources/voice_consents/methods/delete) separately. Test that the game reports any pending deletion accurately, including during an outage.

**Proposed fallback.** Test a fictional character voice from [Deepgram’s Aura catalog](https://developers.deepgram.com/docs/tts-models) while a personal voice is unavailable. Keep text available if speech fails. Check that the town’s ordinary conversations can continue when the personal voice service is offline.

### Testing managed voices with a self-hosted alternative

**Evaluate managed voice services first.** The game should be able to use a model we host if no commercial option meets the requirements. Keep the consent record, current voice choice and game permissions under the game’s control. The provider handles speech generation for the authorized request.

**Proposed trial at the inn.** A volunteer asks an offline shopkeeper whether the ship’s delivery has arrived. Use the same approved reply and compare a fictional voice with a verified personal voice. Check how soon the listener hears meaningful words and whether they can interrupt. Keep the offline AI indicator visible. In a separate trial, let the shopkeeper answer freely only if the service permits that use.

| Proposed boundary | What goes in | What must come back |
| --- | --- | --- |
| Game server | A character’s proposed action, current permissions and the state of the inn | A confirmed result, such as a booking for twelve, or the reason it could not be made |
| Conversation service | The speaker’s words, the character’s allowed memories and any confirmed result | A response in the character’s style that can be interrupted |
| Speech service | Approved text, the authorized voice version and a request that can be canceled | Audio in short pieces, with timing and any error reported to the game |
| Player’s device | Audio for the right listeners and the current speaker’s identity | Synchronized speech and mouth movement, the AI indicator and the ability to interrupt |

**What every option must show.** Confirm the service terms or model license cover this use. Verify the speaker, obtain the player’s permission and make AI control clear. Check that an update uses only authorized speech and that a rejected version stays inactive. When a personal voice is unavailable, test the player’s chosen fictional voice or text. When permission is withdrawn, stop using the voice immediately and track deletion of saved copies.

**When to evaluate a model we host.** If the managed options cannot support unscripted offline speech, speaker checks, authorized updates, deletion, acceptable cost or timely replies, test a suitably licensed model on hardware we control. Apply the same speaker checks and protections. Changing providers would require a valid permission for that use. The town can continue with fictional voices and text during the evaluation.

**Proposed failure test.** The innkeeper’s AI confirms a booking, then loses access to the voice service. Check that the booking remains valid, a text reply reaches only the right listeners and a later audio retry cannot speak over the returning player. Repeat during a voice rollback and after deletion. Compare cost, resemblance and response times in the quiet inn and crowded market.

### How to test resemblance

A [study of simulations of 1,052 people](https://arxiv.org/abs/2411.10109v4) found that richer personal information improved answers to some survey questions without improving predictions of incentivized economic decisions. A convincing voice alone gives little evidence about how someone would handle a deal.

Ask consenting players and friends to assess familiar phrases, rhythm, tone, memories and decisions separately in situations the character has never seen. Test a new customer, a close friend, a disagreement and a long absence. Keep the AI indicator visible. Check that listeners recognize who is in control even when the voice is convincing.

## What carries over from the character study

The Codex conversation *Identify video production software* describes a Blender and FaceBuilder study called Marcus v05. It covers a stylized face, gaze, blinking, brows and mouth shapes timed to recorded dialogue. The work focused on the head and upper torso. Cheek deformation, mouth movement and hair outlines still needed attention.

The earlier work gives us a way to review faces from several angles and judge the timing of expressions. A photoreal character needs a new assessment of anatomy, skin, eyes, hair, cloth, movement and speech. [Unreal’s FBX importer](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine) can transfer a skeleton and facial shapes. Custom controls and materials need a separate check.

[Azure mouth shape timing](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis-viseme) varies by language and voice. Some features require speech markup that the incremental text path does not accept. Verify the intended combination or test animation derived from audio.

## Photorealism during play

The aim is the initial surprise of seeing a place that could be real, followed by the freedom to examine it. The same standard applies to a human face, a rain-soaked street and a supernatural dimension. The player should be able to move the camera and interrupt a conversation while the illusion holds.

### What the references show

[Cyberpunk 2077’s Overdrive mode](https://www.nvidia.com/en-us/geforce/news/cyberpunk-2077-ray-tracing-overdrive-mode-technology-preview-released/) uses path tracing to simulate light moving through a scene. Look at how a shop window lights a passerby and how the color of nearby objects influences shadows. [CD Projekt Red’s update 2.5](https://www.cyberpunk.net/en/news/52120/check-out-whats-coming-to-night-city-in-the-edgerunners-2-update-for-cyberpunk-2077/) documents DLSS 4.5. Some [DLSS 5 demonstrations](https://www.youtube.com/watch?v=zKvpJNSLkC8) use a mod. The exact setup behind the visual reference is unknown.

[NVIDIA’s description of DLSS 5](https://developer.nvidia.com/blog/whats-new-for-game-developers-dlss-5-with-3d-guided-neural-rendering-nvidia-ace-updates-and-new-rtx-kit-capabilities) describes a neural rendering step that enhances lighting and materials using the scene the engine already created. Evaluate it only if available for the chosen game build. Check that facial identity and fine details stay consistent during motion.

[The Witcher 4 Unreal Engine 5 tech demo](https://www.thewitcher.com/us/en/news/51521/the-witcher-4-unreal-engine-5-tech-demo) shows a useful fantasy comparison. [Epic describes the market at Valdrest](https://www.unrealengine.com/news/all-the-big-news-and-announcements-from-the-state-of-unreal-2025) as a demonstration of detailed crowds and effects. A controlled demo cannot predict performance with networked players, live dialogue or VR.

### The walk from the ship to the inn

**Proposed test for the ship’s arrival.** Follow the crew from a wet quay through the market into the lantern-lit inn. Ask the innkeeper about the booking at conversation distance, then turn toward the crowd. Repeat with daylight, rain and supernatural lighting as separate conditions. Let the tester choose where to look.

| Moment | What to examine |
| --- | --- |
| Arrive in the square | Stone, wool and metal each catch light differently. Check for repeating patterns, blurry signs, abrupt detail changes and stalls while moving. |
| Step indoors | Watch the transition from daylight to lamplight. Check where shadows meet feet and how colored light reaches nearby objects. |
| Talk face to face | Watch eye focus, pauses, lips, teeth, skin and stray hair. Interrupt the speaker and move to the side. Check whether the expression and voice change together. |
| Turn toward the crowd | Look for sliding feet, identical gestures, flickering hair and sudden changes in faces. Check whether the new light reaches wet ground, windows and people consistently. |

Ask players where they first doubted what they saw. Record the moment alongside frame times, memory use, loading delays and response to input. Compare performance with frame generation disabled, and report generated display frames separately.

**Proposed check for a shared booking.** A sailor requests twelve beds by voice. A second person asks how many beds are left by text. The innkeeper can discuss availability while the game server checks the request. The server confirms a single booking and updates the available beds. Interrupt the reply and reconnect to check that the inn still honors it exactly once.

### Candidate rendering methods

- **Surfaces.** Use [physically based materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) to capture variation in roughness, wear and reflection. Check [texture streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/streaming-virtual-texturing-in-unreal-engine) as the player approaches and turns quickly.

- **Faces.** Compare an original human character using [MetaHuman UE Optimized High](https://dev.epicgames.com/documentation/en-us/metahuman/assembly) with the cinematic version in matching light. Test cheaper versions at distance and review supernatural anatomy separately.

- **Lighting.** Compare playable [Lumen quality settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine) against stills made with [Unreal’s progressive Path Tracer](https://dev.epicgames.com/documentation/en-us/unreal-engine/path-tracer-in-unreal-engine). [NVIDIA’s experimental Unreal branch](https://developer.nvidia.com/game-engines/unreal-engine/rtx-branch) offers another route for real-time path tracing of detailed geometry. NVIDIA cautions that the branch has yet to complete validation.

### Mainstream, ultra and cinematic PC settings

**Develop all three tiers from the first playable area.** Use the same characters, weather, group size and route through the market. Check visual quality while walking, turning quickly and talking to someone at arm’s length.

**Proposed priorities.** Keep faces recognizable, eye contact and gestures readable, and surfaces believable on all three configurations. Preserve the same people, shared objects and opportunities to interact. Use additional graphics capacity for subtle surface reflections, richer shadows and detail farther down the street.

Pair players using different settings. Have one point to a stall, pick up a mug and pass it to the other. Check that they agree about the object and the gesture. Record stutters and memory use separately on each PC.

**Reference PCs for testing.** The graphics cards and output targets below define the three tiers. The processors, system memory and NVMe storage are proposed for the tests. Minimum requirements depend on the results.

| Desktop test | Processor | Graphics card | System memory | Output target |
| --- | --- | --- | --- | --- |
| Mainstream | [Ryzen 5 5600](https://www.amd.com/en/newsroom/press-releases/2022-3-15-amd-launches-the-ultimate-gaming-processor-brings.html) | [RTX 4060, 8 GB](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4060-4060ti/) | 16 GB | 1080p at 60 rendered frames per second |
| Ultra | [Ryzen 7 9800X3D](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-7-9800x3D.html) | [RTX 5070 Ti, 16 GB](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5070-family/) | 32 GB | 1440p at 60 rendered frames per second |
| Cinematic | Ryzen 7 9800X3D | [RTX 5090, 32 GB](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/) | 32 GB | 4K at 60 rendered frames per second as a stretch goal |

**Why these resolutions.** In [Steam’s November 2026 hardware survey](https://store.steampowered.com/hwsurvey/), 49.92% of respondents used 1920 × 1080 and 22.25% used 2560 × 1440. The survey reports individual components separately. It does not show how many players own either complete test machine.

**What remains unproven.** [Epic’s Lumen guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine) budgets for specific lighting effects. [Epic’s ray tracing guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/ray-tracing-performance-guide-in-unreal-engine) points out the cost of updating detailed moving characters. Start with five humans plus residents. Later test the complete market with 50 and then 100 players plus residents. Record CPU and GPU frame times, the slowest frames, memory use and internal resolution. Allow upscaling and measure with frame generation off first.

**Cinematic quality is a stretch goal.** Explore advanced lighting, path tracing and DLSS from the first trial. Compare real-time lighting to path-traced reference images at the same time of day. Test experimental real-time path tracing separately. If the 4K result misses 60 rendered frames per second, report the measured performance and what it would cost in visual detail to reach the goal.

**Proposed comparison.** Follow a sailor from the wet quay through a packed market and into the inn. At each stop, compare a nearby friend’s expression, the reflection of a moving lantern and the detail in wet clothing. Log stutters during the doorway transition and the time to the innkeeper’s first meaningful words. Verify that every tier shows the same people and the same available beds.

## VR after the desktop PC release

**The first VR release uses a gaming PC to render the scene.** The player can connect a compatible headset by cable or use [wireless PC streaming](https://store.steampowered.com/remoteplay). Test frame times for both eyes along with the delay between a head movement and the visible response. [Meta’s PC VR guidance](https://developers.meta.com/vr/documentation/unreal/unreal-debug-pcvr/) covers performance testing at different refresh rates.

**Standalone VR follows later.** The headset would run the game on its own. Epic describes [Nanite and Lumen in XR](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-and-lumen-for-xr-in-unreal-engine) as experimental on PC and unsupported on mobile XR. For a standalone version on that hardware, evaluate a separate way to light the scene and simplify distant geometry. Use the same social scene to judge what survives the change in hardware.

**Proposed check.** Use the same busy gathering place on PC and in a headset. Look at a nearby speaking face, turn toward a crowd and walk between the two. At 90 Hz there are about 11.1 milliseconds per refresh before system overhead. Check sustained frame times, hand reach, eye contact and readable text. [Epic’s XR guidance](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-best-practices-in-unreal-engine) and [animation budgeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine) give starting points for this trial.

**Proposed social check.** Have a desktop player and a headset user meet at the same market stall. Each should be able to greet the other, indicate an object and offer it to their friend with the microphone off. Check who can see and accept the offer.

### A shared task at the inn

**Desktop and VR players can do the same work together.** They can switch roles, use the same equipment and earn the same rewards for equivalent work. Both can delegate or automate familiar tasks with experience. The controls below are proposals.

| Action | Desktop proposal | PC VR proposal | Shared result |
| --- | --- | --- | --- |
| Pick up a bowl | Point and press a key to take it. | Reach out and grip it. | One character holds the bowl. |
| Serve the stew | Hold a control to pour and release to stop. | Tilt the ladle and bring it upright to stop. | The serving leaves the pot and fills the bowl once. |
| Hand it over | Offer the bowl to a nearby person. | Hold it out for the other person to take. | The recipient accepts and both people see the same transfer. |

**Proposed design.** Keep one record of the order, ingredients, work completed and who is doing the next step. The game server checks each transfer. If the cook delegates, logs out or resumes work, the next person continues from the last completed serving. Test a simultaneous grab and a disconnect during a handoff.

**Proposed test for responsiveness.** Show the hand and ladle moving immediately. The desktop control and the VR gesture both request a serving from the same pot. The server checks reach, the bowl and the remaining portions before it records the transfer. If two people try for the last serving, only one bowl fills. Both people should see what happened even if the voice service is unavailable.

[Unreal’s Enhanced Input](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine) separates actions from the controls that trigger them. The [VR Template](https://dev.epicgames.com/documentation/en-us/unreal-engine/vr-template-in-unreal-engine) demonstrates reaching and gripping. Test whether the same well-timed move produces comparable results on both devices.

### How practice affects a shift

**Proposed design.** A desktop player clicks to lift a fillet, a VR player lifts it with a spatula and an AI cook chooses when to lift it. Each sends the cook, the fillet and the action to the game server. The server tracks cooking time and heat, applies the cook’s experience to the accuracy and speed of the move, and records the result once.

**Proposed handoff test.** Sign in while the AI is cooking. The same fillet should still be hot, the character should keep their existing skill and the player should be able to lift it immediately. If the AI already lifted it, the player should find it on the plate. Check that the shift, ingredients and completed work count once.

### A lesson while the player is away

**Proposed design.** The AI suggests a lesson. Before accepting, the game server checks the current profession permissions, remaining budget, length of the commitment and both schedules. If the terms fit, it records one agreement, charges the fee once and reserves the time. The same rules award practice and mastery for players, offline characters and NPCs.

**Proposed test.** Return halfway through a lesson that costs eight coins. The player takes control at the current step, with the same teacher, ingredients and time remaining. The account should show one eight-coin payment and only the practice completed so far. Repeat with a bystander arriving before the owner and compare what each person sees.

**Every resident keeps an individual life.** NPCs and offline characters continue choosing, learning and building relationships when nobody is nearby. As a player approaches, detailed movement and speech pick up from the current activity. A player entering the kitchen halfway through a lesson should find the teacher and student working on the right step.

**Proposed design.** Keep one record of the people, supplies, commitments and next decisions in the lesson. Advance it when something happens, such as a delivery falling overdue. Someone entering the inn changes how the game presents the lesson. Their arrival alone should never restart it, create a second payment or change the cook’s odds of success.

**Proposed test with a late delivery.** Run the same morning twice with the same starting conditions and random choices. In one run, players watch without intervening. In the other, nobody visits until halfway through the lesson. Compare the cook’s options, stock, price, teacher’s time and memories. Then have a player bring a replacement catch and check that this intervention can change the outcome.

**What Unreal can help with.** [Epic’s Mass Gameplay guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-gameplay-in-unreal-engine) describes varying how often groups of residents update and waking them when something changes. Keeping a teacher’s promises, payments and progress consistent across a restart still needs a game server design. The number of residents this approach can support remains untested.

**Proposed recovery test.** Restart the server just before a lesson ends and have the owner sign in as it resumes. Check for one payment, one skill award for completed work, no extra ingredients and no AI actions after takeover. Measure how long it takes to regain control.

**A way to protect the handoff.** Save the lesson’s due time and completed steps. Check for overdue work after a restart and reject any queued AI decision made under an old control assignment. [Microsoft’s guide to event sourcing](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) explains version checks for conflicting updates, and [its Orleans documentation](https://learn.microsoft.com/en-us/dotnet/orleans/grains/timers-and-reminders) illustrates why a scheduled reminder can be missed during downtime.
