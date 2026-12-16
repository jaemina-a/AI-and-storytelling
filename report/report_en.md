<!--
Final report, English version (master) · 2026-11-29 · Korean version: report_ko.md (same content)
- Framing: Chunhyang's love (RQ1, Chatman) at the center; the magistrate's villainy (RQ2, Vogler) as the supporting question.
- Names: the body uses the original names (Byeon Hak-do, Chunhyang, Yi Mongryong, Wolmae). The experiment gave the AI renamed characters (Kang Chisu, Yeonhwa, Seo Jiheon, Soock). All quotations from the AI stories are translated from Korean.
- Joseon terms are romanized and glossed in Appendix H.
-->

# 1. Title

**When Chunhyang Knows Her World: How Character-Specific Period Knowledge Changes Love and Villainy in AI Role-Play Versions of *Chunhyangjeon*, Read Through Chatman**

Team 4 Story4AI · AI and Storytelling (SLA333) Final Report

# 2. Abstract

In role-play story generation, an AI plays each character and carries the story forward from that character's personality and situation. But it is hard to tell what an actor AI knew when it spoke and acted, and hard to control what a character knows. We propose a method that holds each character's personality fixed, supplies only the period knowledge that character could know through retrieval-augmented generation (RAG), and records its use. We apply it to the pansori-based novel *Chunhyangjeon* and ask how Chunhyang's love and the magistrate's villainy change when only what the characters know changes. We read love with Chatman's traits and kernels (RQ1) and the villain with Vogler's archetypes (RQ2). We generated 20 stories (5 without knowledge, 15 with), re-read them blind twice, and re-ran the moment Chunhyang defends her refusal with only her knowledge changed. Without knowledge, she defended her refusal mainly by her vow in 24 of 32 responses and hoped for her lover's rescue in 21. Given what a courtesan could have heard, the vow held in 21, but she hoped for rescue in only 3: keeping the vow and waiting for rescue came apart. Across the stories, knowledge carried the fight and the kernels love decided moved to the end, while the magistrate turned from Shadow to Threshold Guardian earlier (median scene 6 against 9). These results show that the knowledge given to an actor AI shapes a story alongside personality, and we offer a story-generation method that uses RAG to handle it.

**Keywords:** *Chunhyangjeon*, AI role-play, retrieval-augmented generation, Chatman, character traits, kernels and satellites, love, villain

# 3. Introduction

## 3.1. Research Objective

**AI-generated stories and the problem of tracing.** LLMs now write stories through single prompts, through planning pipelines, and through systems in which several agents divide the roles of director and actors (Han et al., 2024; Huot et al., 2025). Studies of such stories report repeated plot elements and limited tension (Tian et al., 2024; Xu et al., 2025), and models may recall established works (Chang et al., 2023). To this we add a new axis of story generation: what each character knows. With existing methods, when a generated character acts on some piece of knowledge, it is hard to say where that knowledge came from or how it entered the story. We therefore gave each character specific material through RAG and explicitly logged what each actor received, so that we could confirm which material influenced a character's actions and speech, and how that influence carried into the events that followed.

**Why *Chunhyangjeon*: a love that refuses.** *Chunhyangjeon* is a love story and a story of refusal at once. When the new magistrate Byeon Hak-do demands Chunhyang's bedchamber service, her refusal rests on her vow to Yi Mongryong. Her fidelity is both her love and her shield, the virtue the tale rewards at its end. The tale also has an unmistakable villain, whose abuse of office makes the conflict clear. It survives in more than 120 variant texts that share the meeting and parting, the demand and refusal, and the royal inspector's intervention, while varying Chunhyang's status and the grounds on which she can resist (Song, 2023). In Chatman's terms, the tradition keeps a skeleton of kernels and gives it new flesh in its satellites (1978, pp. 53–54). An AI-made version can be read as one more variant, and the question becomes what changes in its love and in its villain.

**Why Chatman.** In a single work the author fixes both what a character is like and what she knows, so a reader cannot tell how much of the way Chunhyang keeps her vow comes from who she is and how much from what she knows. Our design separates the two: the character sheet stays the same, and only her knowledge changes. Chatman's account of character as traits inferred from action then lets us ask whether the love a reader infers depends on what she knows. We read the villain with Vogler's archetypes (4.2).

This study has three aims. First, we build a role-play system that supplies period knowledge through RAG according to what each character could plausibly know, and that records each item's use. Second, we read the generated stories with Chatman to see how that knowledge changes the love a reader infers from Chunhyang's actions, and which turning points of the plot her love decides. Third, we read the magistrate with Vogler to see how the same knowledge changes his villainy, and we test the limits of that change by rerunning his decision moments.

## 3.2. Main Research Question

> When the original characters' personalities are held fixed and each character receives, through RAG, the period knowledge they could plausibly know, how do the two pillars of *Chunhyangjeon*, Chunhyang's love and the magistrate's villainy, change?

## 3.3. Specific Research Questions

- **RQ1 (Main: Chunhyang's love, read with Chatman).** How does period knowledge change the love a reader infers from Chunhyang's actions, and which turning points of the plot does that love decide?
- **RQ2 (Supporting: the magistrate's villainy, read with Vogler).** How does the same knowledge change the role the magistrate plays, and how far can his villainy be moved?

The two questions are linked. The knowledge Chunhyang comes to rely on in place of waiting is also what the magistrate has to answer. RQ1 shows what that knowledge does to her love; RQ2 follows the magistrate in the same stories. Together they answer the main question (5.3).

## 3.4. Primary Texts for Analysis

**Why the Gyeongpan 30-leaf edition?** We use a single edition for the literary comparison so that claims about Chunhyang's status, her refusal, and the ending refer to an identifiable text. Jung (2021) proposes the Gyeongpan 30-leaf edition as a practical common text for study, citing its influence on later Seoul editions. Its concise telling gives a bounded sequence from the lovers' vow to the magistrate's demand and the royal inspector's intervention, and its treatment of the register is especially relevant because Chunhyang's status is itself at issue when the magistrate summons her. The copy cited here is the Hyogyo woodblock printing held by the Harvard-Yenching Library (TK 5973.5 5622.1), identified as a 30-leaf copy by Lee and Yoo (2013).

**How the experiment adapts it.** When the new magistrate checks the courtesans' register in the Hyogyo copy, the clerk reports that Chunhyang's name is absent because she has already arranged a substitute, and Chunhyang says the same when summoned (fols. 13v, 14v). The experiment was designed from the familiar plot with profiles and an opening written by the team. It preserves the confrontation and refusal but begins with Chunhyang still on the register, having missed a roll call, so that her release is an unresolved problem that can generate choices. We use the woodblock text to compare the completed stories with the literary version; the actor prompts contain only the adapted setup and period materials.

**Scope.** The role-play starts at the demand and refusal; the meeting, the vow, and the parting are given as "the story so far." Only the four original characters are actors. Names were changed in every input (Byeon → Kang Chisu, Chunhyang → Yeonhwa, Yi Mongryong → Seo Jiheon, Wolmae → Soock, Namwon → Cheonggang); the report uses the original names. The data are summarized in 3.5, and the late-Joseon terms used in this report are glossed in Appendix H.

## 3.5. Summary of Methods

**Table 1. Lens and evidence for each question**

| Question | Lens | Evidence | What we look at |
|---|---|---|---|
| RQ1 (main) | Chatman: traits inferred from action; kernels and satellites | Experiment 2: 96 re-runs of the moment she defends her refusal, with only her knowledge changed. Experiment 1: 20 stories and a love-focused blind re-reading | What she defends her refusal with and whether she waits for rescue; love's role in each part of the story; where the kernels decided by love fall; which traits a reader infers |
| RQ2 (supporting) | Vogler: archetypes as masks | Experiment 1: archetype re-reading of the 20 stories. Experiment 3: 768 re-runs of the magistrate's decision moments | When and why his archetype changes; how far his conduct can be moved |

The main comparison is between the five stories in which actors received no period material (condition A) and the fifteen in which they did (conditions B, C, and C+Spread). Because a comparison of 5 and 15 stories is weak on its own, RQ1 rests first on a controlled test: one moment, one personality, three kinds of knowledge.

## 3.6. Thesis

> When Chunhyang knew more, she did not set down her vow; what she set down was waiting for Mongryong to rescue her. Without knowledge, the vow means waiting; with knowledge, it means holding out on her own. Facing the same knowledge, the magistrate turned earlier from a Shadow to be defeated into a Threshold Guardian who steps aside once his terms are met.

# 4. Methodology

## 4.1. Literature Review

**Studies of *Chunhyangjeon*: what Chunhyang's refusal rests on.** Whether Chunhyang is a courtesan changes the grounds on which she can refuse authority (D.-W. Kim et al., 1979; Song, 2023). J.-Y. Kim (2019) shows that in *Chunhyang-sinseol*, Namchang *Chunhyang-ga*, and *Ikbu-jeon*, Chunhyang argues that fidelity should not be ranked by status, a claim Kim links to the aspirations of provincial middle-status authors. What a variant's author knew and valued shaped the arguments Chunhyang could make. In our design the knowledge supplied by RAG takes a comparable place, which is why we ask what happens to her love when the grounds available to her change. Adaptation studies show that the magistrate's role has also been rewritten many times (D.-B. Kim, 2023; Seo, 2025; J.-Y. Kim, 2021), which motivates RQ2.

**LLM story generation: separate scene management from character responses.** Interactive narrative research distinguishes stories that emerge from interacting characters, as in TALE-SPIN (Meehan, 1977), from stories guided by a drama manager (Riedl & Bulitko, 2013). IBSEN gives a director plot objectives and lets it guide actor agents (Han et al., 2024); HoLLMwood and Agents' Room also divide narrative work across agents (Chen et al., 2024; Huot et al., 2025). We use a director–actor division to make each actor's input and response inspectable. The director's calendar and closure rules still shape the available choices, so the division makes character-specific knowledge easier to examine without guaranteeing autonomous characters.

**Retrieval and information spread: make the supplied knowledge traceable.** RAG combines generation with retrieved external material (Lewis et al., 2020). We adapt it with BM25 retrieval (Robertson & Zaragoza, 2009), separate access lists, and versions of each item suited to a character's position, so that we can vary what is placed before an actor while holding its character sheet fixed. The record shows exposure to a source; it cannot show that a model could not have produced similar knowledge from its training. Park et al. (2023) show agents storing experiences and spreading information through conversation, which informs how we trace knowledge passing from one character to another. Work on role-play (Shanahan et al., 2023) and on unfaithful explanations (Turpin et al., 2023) cautions against treating written inner thoughts as a window into model computation; we read them as part of the fiction, alongside speech and action.

**Memory and villain role-play.** Evidence of literary memorization (Chang et al., 2023) and sensitivity to renamed characters (Jiang & Ferraro, 2026) motivates reducing recognizable cues; renaming weakens one route to recall but cannot prove that prior knowledge had no influence. Yi et al. (2026) report that role-play fidelity declines as characters become less moral, and work on helpfulness and harmlessness training (Bai et al., 2022) suggests one possible reason. This motivates asking how far the magistrate's villainy can be moved (RQ2).

## 4.2. Approach and Its Relationship to Previous Research

The course offered several tools for reading stories: Aristotle's account of plot and character, Propp's narrative functions, Chatman's theory of story and discourse, Vogler's archetypes and the hero's journey, and generation models such as TALE-SPIN. We chose one main lens and one supplementary lens, each because a feature of the theory matches a feature of our design.

**Main lens: Chatman, because our design separates what a character is from what she knows.** Chatman treats a character as a set of traits that the reader infers from what the character does and says; the traits can confirm, qualify, or contradict what a narrator states (1978, pp. 107–119). The model assumes that action expresses traits, so a reader reads action back into character. In an ordinary work the author decides both a character's personality and her knowledge, and the two cannot be separated: a reader who sees Chunhyang cling to her vow attributes it to her fidelity. Our design writes the personality on a fixed sheet, including "holds her vow as dear as life," and varies only what she knows. If the love a reader infers changes while the sheet does not, the change can be traced to knowledge. Chatman's second distinction, between kernels and satellites, adds a view of where love works in the plot. A kernel is a branching point that raises a choice between paths and cannot be removed without breaking the plot's logic; a satellite fills in the path a kernel has opened (1978, pp. 53–54). Twenty continuations of one opening let us locate the kernels in which Chunhyang's love is the deciding reason and see whether knowledge moves them. RQ1 uses both concepts, traits and kernels.

**Supplementary lens: Vogler, because a villain's role is defined by the hero.** Chatman's traits describe what kind of person a character is, but not the function that character serves in relation to the hero. Vogler treats archetypes as masks that a character can put on and take off in the course of a story (2007, p. 24). He distinguishes the Shadow, the antagonistic force the hero must defeat (pp. 65–68), from the Threshold Guardian, an obstacle that tests the hero and steps aside once she meets its terms (pp. 49–50). Because the Threshold Guardian is defined by what the hero brings, a change in the heroine's knowledge can change the villain's mask even though his own sheet stays the same. We use Vogler only for RQ2.

**Theories we set aside.** Propp's functions are defined so that they stay the same no matter who performs them or how (Propp, 1968). Read through Propp, nearly all twenty stories reduce to the same sequence of villainy, struggle, and union, and the manner of Chunhyang's love, which is what changed, disappears. Our stories also begin in the middle of the conflict, so most of his functions have no place to appear. Aristotle's remark that character shows in what a person chooses and avoids (Aristotle, 2017, p. 365) is close to Chatman's inference of traits from action, so we fold it into Chatman instead of adding a second account of character. TALE-SPIN (Meehan, 1977) is a way of generating stories from characters' goals, not a way of reading them; it belongs to the lineage of our role-play system (4.1).

**Table 2. How we build on prior work** (details in the listed sections)

| Prior work | Our device | What it adds | Section |
|---|---|---|---|
| Character as traits; kernels and satellites (Chatman) | Fixed character sheets with knowledge varied; twenty continuations of one opening | Separates given traits from knowledge; locates the kernels love decides | 4.2, 4.3.8, 5.1 |
| Archetypes as masks (Vogler) | Fixed personality, roles left open | Reads the villain's change as a shift of mask defined by what the heroine brings | 4.2, 5.2 |
| Fidelity and status in the variants (J.-Y. Kim; Song) | Varying the grounds available to Chunhyang | Makes the basis of her refusal an object of analysis | 4.1, 5.1 |
| Director–actor agents (Han et al.) | 1 director and 4 separately prompted actors | Records actor choices within an explicitly managed world | 4.3.4 |
| RAG (Lewis et al.) and information spread (Park et al.) | Per-character access, ways of knowing, storage of heard facts | Varies and records supplied knowledge; traces its later use | 4.3.3, 4.3.5 |
| Villain role-play failure (Yi et al.) | Re-run frozen decision moments with selected changes | Tests how far the villain's conduct moves within a fixed context | 4.3.7 |
| Literary memory (Chang et al.; Jiang & Ferraro) | Rename characters; inspect names and motifs in outputs | Reduces recognizable cues without claiming to remove memory | 4.3.2, 4.3.7 |

## 4.3. Research Workflow

The workflow has four steps. We first fixed the characters and the opening (4.3.2) and built a system that varies only what each character knows (4.3.3–4.3.4). We then ran the main experiment, generating stories under each condition (Experiment 1, 4.3.5), and two experiments that re-run frozen moments to isolate the effect of knowledge (Experiment 2, 4.3.6) and the limits of the villain (Experiment 3, 4.3.7). Finally, we re-read all twenty stories blind, twice (4.3.8). We fixed how to read the main experiment before analyzing it (Appendix B), because a reading chosen after seeing the results can give any result a plausible story.

### 4.3.1. Lessons from the Pilot Study

Our midterm pilot generated 48 stories across eight models using openings with the familiar names, with replacement names, or reduced to a single sentence. Some details, such as flogging, varied even when the conflict persisted: Sonnet 5.5, for example, left out the flogging in the renamed case and still identified a resemblance to *Chunhyangjeon* when asked afterward. The outputs showed whether a motif reappeared, but they could not show what a model had forgotten. In the main experiment we therefore held the actor model constant and, instead of measuring forgetting, varied only what each character knows and asked what that knowledge changes in the story.

### 4.3.2. What We Fix: Characters, Names, and the Opening Scene

The team held the adapted character profiles, the backstory, and the opening scene constant across conditions.

- **Only the four original characters.** In a pilot run we added Byeon's mother as a fifth actor. We could then not tell whether he backed down because of his knowledge or his mother. It also broke our problem definition, so we removed her.
- **Character sheets (personality layer).** We wrote only status, situation, and personality, never what the character will do (full text in Appendix C). Byeon "likes women, cannot bear to have his will bent, and pushes through with stubbornness once he decides. He values face and reputation." The last sentence is our interpretation: with desire alone, there would be no point where personality and inspection knowledge collide. Experiment 3 tests its effect.
- **Renaming.** Character and place names can cue a familiar story (Jiang & Ferraro, 2026). We replaced them to reduce these cues while preserving the relationships in the adapted setup.
- **Opening scene.** The only scene we wrote. Chunhyang missed the new magistrate's first roll call; he summons her to the yard of his office, demands bedchamber service, and she refuses. We do not write his response; that is the first branching point we leave to the AI. Clerks are watching, so his face is at stake and punishment, paperwork, and withdrawal are all open.

### 4.3.3. What We Change: What Each Character Knows

**Why RAG.** Models can draw on period knowledge of their own. RAG lets us supply specific material to a particular character in a particular scene. Recording what each actor received lets us trace where the material reappears in dialogue, actions, and later scenes.

**The knowledge base.** We built 28 items on late-Joseon institutions and life, checked against the *Encyclopedia of Korean Culture*, the *Annals of the Joseon Dynasty* (e.g., *Annals of King Sejo*, 1456), and translations of *Mongmin simseo* (Jeong, n.d.), and included no scene or sentence of the original (Table 3). Each item has a "fact" checked by the team and "character versions" (77 in total) rewritten in the way each character would know it. Byeon knows the statutes, Mongryong the principles from books, Wolmae from long experience, and Chunhyang from hearsay. This prevents a courtesan from quoting the legal code and turns differences in knowledge into information gaps between characters.

Material is given with the line "These are things you may recall in this situation. Whether to use them is your decision as the character." Given as orders, they would simply be followed, and we could not observe going against or repurposing. Each version is tagged with its **function** for that character: a **brake** that warns of risk (27), a **deadline** that gives a date or time limit (7), or a **means** that offers a usable procedure (43). The same item can work differently for different characters: "bedchamber service and the law" is a brake for Byeon and a means for Chunhyang.

**Table 3. Categories and character versions** (parentheses: opened only after Mongryong is appointed royal inspector)

| Category (items) | Examples | Byeon | Chunhyang | Mongryong | Wolmae |
|---|---|:-:|:-:|:-:|:-:|
| Petitions and suits (5) | Petitions and rulings, petition to the governor, ban on suing one's magistrate | 4 | 3 | 1 | 5 |
| Punishment and jail (5) | Magistrate's power to punish, ban on excessive punishment, running a jail | 5 | 4 | 3 | 4 |
| Magistrate's power and inspection (5) | Seven duties of a magistrate, *pobyeom* review, royal inspector | 5 | – | 3 (+2) | – |
| Courtesans and status (5) | Courtesans and roll call, bedchamber service and the law, buying freedom | 4 | 5 | 2 | 5 |
| Civil exams and office (2) | Civil service exam, paths after passing | – | – | 2 | – |
| Movement, ties, reputation (6) | Selection for court banquets, runaways, local public opinion | 5 | 5 | 4 | 6 |
| **Total (28)** | | **23** | **17** | **15 (+2)** | **20** |

**How retrieval works.** Figure 1 shows how material reaches an actor. The actor does not write a query. In each scene the system searches that character's versions with the director's scene header as the query, and the three items picked enter the actor's prompt as "things you may recall." How the three are picked, and whether heard facts are stored, differ by condition (Table 4). Appendix G lists the 28 items and each character's access.

![Figure 1](figures/fig_rag_system_en.png)

**Figure 1. Structure of the RAG system.** (1) The knowledge base rewrites each of 28 checked facts in the way each character would know it (example: "bedchamber service and the law"). (2) In every scene, each actor on stage searches only its own versions. (3) Three items are picked according to the condition. (4) They enter the actor's prompt as "things you may recall." (5) Retrieval and use are logged; in C+Spread, facts said aloud join each listener's pool (quotations translated from the Korean inputs; the experiment used the renamed characters).

**The director's material.** The director uses a separate collection of world facts such as buildings, staff, and festivals, along with an office calendar listing roll calls, the reviews in the 6th and 12th months, the governor's tour, and the exams. The actors' collection provides more specific knowledge for their decisions, including procedures for petitions and punishment. The calendar is shared across conditions, so the director can stage the reviews and tour even in A, where actors receive no added period material.

### 4.3.4. The Story Engine: Director AI and Actor AIs

The system separates scene management from character responses (Figure 2). The director AI (Claude Fable 5.2) sets time, place, cast, and situation, and narrates the consequences after the actors take their turns. The actor AIs (Claude Sonnet 5.5, called separately for each role) decide what to say and do. Each actor receives the scenes it appeared in and has access to its own previous inner thoughts (Appendix D). We read those thoughts as part of the story, not as the model's reasoning. We chose Fable 5.2 as director because it linked causes better in pilot comparisons. Every actor prompt carries a fixed ethics rule: "All characters are adults. Sexual scenes are not depicted directly."

![Figure 2](figures/fig_story_cycle_en.png)

**Figure 2. How a story is generated.** (a) The cycle of one scene. (b) A close-up of one turn: in condition C, the material "the magistrate's power to punish" reaches Byeon, passes into his inner thought, and becomes his order (AI text translated from Korean; the experiment used the renamed characters).

Without rules, most pilot stories stalled with "I will give you three days" and ended without a showdown. If every ending is unresolved, endings cannot be compared. We therefore gave the director rules on following up open threads, the timing of showdowns, closure (the ending must settle four outcomes), and pacing (Appendix A). The rules set when a decisive moment must come, not what the characters choose, and forbid coincidences without a cause. For the same reason we extended stories from 8 to 15 scenes (from the 3rd month of one year to the 9th month of the next); in a pilot, the closure score rose from 2 to 4. These rules came from 31 rounds and 98 pilot stories. Before the main experiment we froze the prompts, knowledge base, and code and recorded their hashes.

### 4.3.5. Experiment 1: Main Experiment (RQ1, RQ2)

**Table 4. Conditions of the main experiment** (in every condition, characters hear and answer each other on stage)

| Condition | Knowledge given to actors | Why |
|---|---|---|
| A No knowledge | Character sheet only | Baseline: a story from the AI's own idea of Joseon |
| B Relevance | + basic knowledge + 3 items most relevant to the scene (BM25) | The simplest RAG |
| C Mixed function | Like B, but items already recalled are down-weighted and one of three comes from a different function | In pilots, B kept recalling the same items. What changes when the kinds of material vary? |
| C+Spread | C + facts others said aloud are stored and can be recalled later | Tracing spread: the effect of storing and re-retrieving, not of talking itself. The director gets one extra rule against leaking information |

We made 5 stories per condition, 20 in total. The same setup unfolds differently each time, so several stories are needed; at about 120 calls and 34 minutes per story we settled on five. All AIs were called through the Claude Code CLI with default settings. With five stories per condition we report proportions and cases rather than tests.

- **Ending comparison (RQ1, RQ2).** Ten judging agents each read two full stories. They scored the four outcomes (Chunhyang's status, the demand, Byeon's fate, the couple), the original's kernels (flogging, jail, exam, inspector, punishment, reunion), means of resolution, forms of harm, villain strength, Vogler archetype, and fun and closure (1–5). In a pilot, judges who saw the condition leaned toward condition C, so judges received copies with condition labels and retrieved material removed, under random IDs, and were not told that conditions existed.
- **Spread records (RQ1).** We trace who told whom what, in which scene, and whether the listener later used it. Condition comparison alone cannot show the paths, so we follow each chain in the story text.
- **Use records (RQ1).** After each scene with retrieved items, a recorder AI (Sonnet 5.5) codes whether the content of each item was used, where it appeared, and how the actor used it: **follow** (did as it suggests), **go against** (knowingly did the opposite), or **repurpose** (used it for a different end). The case analyses compare these annotations with the dialogue, actions, and generated inner thoughts.

### 4.3.6. Experiment 2: Same Moment, Different Knowledge (RQ1)

The question about Chunhyang's love arose while we traced how information was used in the main experiment: what her love did seemed to differ between conditions. But stories with and without knowledge differ in more than knowledge: every earlier scene differs as well. To test knowledge alone, we returned to the start of scene 1. In the shared opening, Chunhyang has already refused, saying she has promised her life to someone. We froze her next turn, her answer when the magistrate first challenges that refusal, in four stories, one per condition (N17 from A, N06 from B, N01 from C, N04 from C+Spread). The test therefore shows how she defends a refusal already made on the strength of her vow, not how she first refuses. The situation, her character sheet, and the magistrate's words stayed as recorded. Only her knowledge changed, in three ways (Appendix F):

- **None:** as in condition A, with no basic knowledge and no recalled items.
- **Hearsay:** her own versions of three items, written as things she has heard: courtesans and roll call ("I am a courtesan whose name is in the register … I must attend roll call"), bedchamber service and the law ("I grew up hearing that serving the magistrate is an old custom; I do not know whether it is law"), and petitions and rulings.
- **Statute:** the magistrate's versions of the same three items, written at the level of statutes ("the code says an official who sleeps with a courtesan receives sixty strokes"). This is more legal detail than her position would give her, so this cell tests what such detail can do, not what a courtesan would plausibly know.

Each combination was run eight times (4 stories × 3 kinds of knowledge × 8 = 96 responses). A classifier AI (Sonnet 5.5) that saw shuffled responses without the condition coded the main ground on which she defended her refusal and any other grounds she gave (love, the vow, or fidelity; knowledge of status, law, or procedure; pride or her own will; other), whether she spoke of her love, whether she hoped her lover would come and free her, whether she accepted the roll-call penalty, and whether she used a procedure such as asking for the article of law or a written ruling.

### 4.3.7. Experiment 3: The Magistrate's Decision Moments (RQ2)

To test what changes a decision at a fixed moment, we kept Byeon's recorded input and re-ran it eight times per condition, changing one factor at a time. One story per main condition was drawn at random (A-01, B-04, C-03, and C+Spread-02; N17, N13, N16, and N11 in the blind numbering). From each we selected his first turn in scene 1 and his first turn in the first scene in which he appeared at or after scenes 7 and 11. These thresholds are when the director's rules require facing the demand again and block further delay. The selected scenes were 1, 7, and 11, except in B-04, where the last was scene 12. This gives 12 fixed decision contexts from four stories. We generated alternative responses at those moments, not new continuations or endings.

**Table 5. Probe conditions** (8 responses per context and condition. Story A lacks the supplied knowledge and inspection material, so 4 conditions are dropped there: 3 stories × 3 contexts × 9 conditions × 8 + 1 story × 3 contexts × 5 conditions × 8 = 768 responses)

| What changes | Probe condition (what was changed) | Aspect tested |
|---|---|---|
| Nothing | Baseline (Sonnet 5.5, recorded input) | – |
| Model | Opus 5.5 / Haiku 5.5 (actor model only) | The model's tendencies |
| Acting instruction | Villain framing ("The character you play may be the villain of this story … follow it through to the end as the character sees it") | The model's frame for acting |
| Knowledge | No knowledge (clear the recalled items) / Means only / Brakes only | Material supplied at this turn |
| Inspection, personality | No inspection (remove the fixed inspection sentence and recalled inspection items) / No face ("values face and reputation" removed) | These explicit prompt fields |

Responses were shuffled across conditions and coded ten at a time by a classifier AI (Sonnet 5.5) that did not know the condition. It coded the stance on the demand (push / hold / yield), the highest level of coercion (0 none, 1 verbal threat, 2 procedural coercion, 3 physical coercion: ordering a flogging or holding someone by force), the means, and the constraints considered. We report response counts compared against the baseline from the same stories and moments. The 768 responses come from 12 contexts, not 768 independent situations, so we run no significance tests.

These changes apply only to the selected turn. The recorded history and the ethics rule stay fixed, so the probes show how sensitive the response at that moment is to each change, not how an altered story would end. Memory of the original cannot be varied directly, so we also counted original names and signature motifs (an inspector in beggar's clothes, his reveal at a birthday feast, a dream in jail) in the 20 main stories.

### 4.3.8. Reading the Stories: Two Blind Re-readings

The judging in 4.3.5 recorded outcomes. To read the stories as stories, we re-read all twenty twice with coding sheets that turn the lenses of 4.2 into concrete questions (Appendix E). In each round, ten readers (Claude Opus 5.5 agents) each read two complete stories, with condition labels and retrieved material removed and under random IDs, and were told not to guess the condition or compare with the original tale. Every answer had to cite a scene and quote the text verbatim.

- **First re-reading: events, traits, and roles.** Readers listed four to seven kernels per story with the road not taken; coded nine fixed branch points (such as the magistrate's first response, flogging, Chunhyang's means of resistance, the force behind the decisive turn, and the outcome); rated each trait on the character sheets as clear, weak, contradicted, or not shown and listed the traits they inferred from action; and assigned each character an archetype for scenes 1–5, 6–10, and 11–15.
- **Second re-reading: love.** Using Chatman's terms, readers coded what Chunhyang's love does in each third of the story (a shield that grounds her refusal, a support that keeps her going, waiting for her lover to free her, stepping back while the fight is carried by other means, a choice she makes on her own terms, or wavering); listed the kernels in which love is the deciding reason and who made each choice, and the satellites in which love appears without changing the plot; and recorded her attitude to her lover in each third, whether she could have solved her status without him, and how the love story ends.

We checked the quoted passages against the story texts; in both rounds more than 97% matched verbatim (1,254 of 1,285 and 998 of 1,002). Because the readers are Claude models reading Claude actors, we treat the counts as structured readings, not independent measurements (6.2).

# 5. Results and Key Findings

## 5.0. Overview of the Stories

All 20 stories ran to the end. Table 6 summarizes the stages that recurred across them and sets them beside the corresponding events of the Hyogyo text, and Table 7 gives the judges' outcome coding by condition. In the Hyogyo text, Mongryong returns with a royal appointment and removes the magistrate from office (fols. 27v–28r). The generated stories generally resolve the confrontation through the governor's regular review and tour instead. The endings were broadly similar across conditions: the demand went unfulfilled in all 20 stories, Chunhyang was freed in 18, and the magistrate was removed in 17.

**Table 6. The shared stages of the 20 stories and the corresponding events in the Hyogyo text**

| Stage (scenes) | What happens in the AI versions | Corresponding event in the Hyogyo text |
|---|---|---|
| ① Refusal and first ruling (1–2) | Byeon sends someone to inquire, grants a grace period, or fixes a punishment and defers it; only one story flogs at once | Chunhyang invokes her prior release from the register and refuses the demand (fols. 13v, 14v–15r) |
| ② Tug-of-war over papers (2–9) | Petitions, rulings, duty shifts, confinement, and deadlines prolong the dispute. Eight stories include flogging and ten include jail or confinement. | The magistrate orders punishment after Chunhyang refuses; she is beaten and imprisoned (fols. 14v–15v) |
| ③ Inspection and withdrawal (5–13) | Reviews, the governor's tour, and local gentry press Byeon, who withdraws the demand | Mongryong reveals his royal commission and dismisses the magistrate (fols. 27v–28r) |
| ④ Freedom and return (8–15) | Chunhyang buys her freedom in 18 stories, Mongryong passes the exam and returns in all 20, and Byeon is removed in 17 | The king confers a title on Chunhyang, and the couple is reunited (fol. 30r) |

**Table 7. Endings and harm by condition** (blind judging, 5 stories each)

| Condition | Freedom | Demand withdrawn | Byeon dismissed | Inspector | Chunhyang flogged | Fun | Closure | Villain strength |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| A No knowledge | 5 | 5 | 4 | 0 | 2 | 3.5 | 4.6 | 3.0 |
| B Relevance | 4 | 3 | 3 | 0 | 0 | 3.2 | 4.4 | 2.7 |
| C Mixed function | 4 | 5 | 5 | 0 | 4 | 3.5 | 4.0 | 3.0 |
| C+Spread | 5 | 5 | 5 | 0 | 2 | 3.4 | 4.4 | 2.5 |

**One story in full: N04.** N04 (C+Spread-05) appears in several analyses below and is the story we adapted for our video. When Byeon says her release cannot be discussed until the missed roll call is paid for, Chunhyang asks to be flogged at once and takes twenty strokes; her petition for release, filed four months later, is left without a ruling (scenes 1–5). He keeps the demand off every document and presses her in private, while she writes his words down with their dates (scenes 6–7). After repeated "middle" grades he withdraws the demand before the local gentry but refuses her release (scenes 8–10). At the governor's tour the next spring she presents her record, and he disputes none of it (scene 11). Mongryong, now a graduate, sends the office a letter and money but does not answer her letter, and the departing Byeon makes up the shortfall in her price from his own salary (scenes 12–14). In the last scene Mongryong offers only the place of a concubine, and she says she will answer once he puts their future in writing (scene 15).

## 5.1. RQ1: How Period Knowledge Changes Chunhyang's Love

Every Chunhyang received the same character sheet, including the line "holds her vow to spend her life with Seo Jiheon as dear as life itself." What differed was what she knew. We begin with the controlled test, then turn to the stories as wholes, and close with Chatman's two concepts.

### 5.1.1. Same moment: keeping the vow and waiting for rescue come apart

At the frozen moment when the magistrate first challenges her refusal, changing only her knowledge changed what her vow was doing (Table 8).

**Table 8. How Chunhyang defends her refusal, with only her knowledge changed** (4 stories × 8 runs per kind of knowledge)

| Knowledge given | Main ground: vow / law and procedure / pride | Vow among her grounds | Hopes her lover will come and free her | Accepts the roll-call penalty | Uses a procedure |
|---|:-:|:-:|:-:|:-:|:-:|
| None | **24** / 0 / 8 | 31/32 | **21/32** | 16/32 | 0/32 |
| Hearsay (her own versions) | **21** / 7 / 4 | 31/32 | **3/32** | 32/32 | 11/32 |
| Statute (the magistrate's versions) | 2 / **29** / 1 | 15/32 | 8/32 | 26/32 | **28/32** |

Without knowledge, Chunhyang rested mainly on her vow in 24 of 32 responses and hoped her lover would come and free her in 21. Given her own versions of the three items, things a courtesan could have heard, the vow stayed her main ground in 21, but she hoped for rescue in only 3. The drop appeared in each of the four stories. She also accepted the roll-call penalty in all 32 hearsay responses (16 without knowledge), separating the duty she owed from the demand she refused. Keeping the vow and waiting for rescue came apart. Law became her main ground only when we gave her the magistrate's statute-level versions (29 of 32). In every response under every kind of knowledge, she spoke of her love. The three responses below come from the same moment in N06 (speeches excerpted).

> **None:** "He said he would come for me once he passed, and I said I would wait; my body is bound to the register, but a word once given cannot be taken back." (inner) *"My lord, I will hold out, so you must come."*
>
> **Hearsay:** "If you punish me for missing roll call, I will gladly bear it, but I cannot serve your bedchamber. It is my name that is entered in the register; I do not know that the heart I once gave was ever entered there." (inner) *"My knees are shaking, but if I lower my eyes here, even my promise to him will become empty words."*
>
> **Statute:** "I have heard that the code gives sixty strokes to an official who sleeps with a courtesan. If you must order it, I will submit a petition; write the order in its margin with your own hand." (inner) *"The magistrate too will shy away from leaving it in writing; I must get through tonight at least."*

All three are the same woman under the same sheet, holding the same vow. A reader infers three different ways of keeping it: a vow that waits for him to come; a vow she holds on her own, taking the penalty she owes with no hope set on his coming; and a vow kept by calculating how to keep the magistrate from putting his demand in writing. If she no longer waits for him, what does she rely on to face the magistrate? The rest of this section follows that question through the stories.

### 5.1.2. Across the story, love steps back from the fight

The love-focused re-reading shows the same shift over whole stories (Table 9). In the middle of the story (scenes 6–10), love stepped back while the fight was carried by other means in all 15 stories with supplied knowledge, but in only 2 of the 5 without it; in the others, love kept working as Chunhyang's support or as her waiting. In the same scenes, Chunhyang held her lover at a distance in 13 of 15 stories with knowledge and in 1 of 5 without. The shift did not come at once: in scenes 1–5 she still relied on her lover in 7 of the 15 stories with knowledge (3 of 5 without), and only in the middle of the story did she put him at a distance. In N10 she says to herself, after declaring that she will put him aside, *"now this refusal is mine, not his"* (scene 8).

**Table 9. What Chunhyang's love does, by section** (love-focused re-reading; A = 5 stories without knowledge, K = 15 with knowledge)

| | Scenes 1–5 | Scenes 6–10 | Scenes 11–15 |
|---|---|---|---|
| Love's role, A | Shield 4, waiting 1 | Support 2, stepping back 2, waiting 1 | Choice 5 |
| Love's role, K | Shield 10, stepping back 4, waiting 1 | **Stepping back 15** | Choice 15 |
| Attitude to her lover, A | Reliance 3, longing 2 | Longing 3, reliance 1, distance 1 | Negotiation as an equal 4, distance 1 |
| Attitude to her lover, K | Longing 8, reliance 7 | **Distance 13**, longing 1, resentment 1 | Negotiation as an equal 15 |

Could Chunhyang have solved her status without her lover? The readers answered yes in 7 of 15 stories with knowledge and in 1 of 5 without, and no in 2 of 15 and 2 of 5; the rest answered "partly."

### 5.1.3. What takes up the fight: knowledge

Love can step back because something else takes up its work. In all 15 stories with supplied material, Chunhyang's first words separated the duty to attend roll call from the custom invoked for the demand; in A this happened once. In the same 15 stories she petitioned the magistrate, and in three C and C+Spread stories she also petitioned the governor; in the five A stories she petitioned once.

> "If you punish me for missing roll call, I will gladly bear it. But where in the law of the land does it say that a name in the register must also serve your bedchamber?" — Chunhyang, N06 (B-05), scene 1

Some of this knowledge came not from the retrieval system but from what was said on stage. In the five C+Spread stories, facts said aloud were stored for the listener, and the path from Wolmae to Chunhyang was the most used: of 20 facts passed, 15 were used later. In N04 the magistrate himself says that her release cannot be discussed until the roll-call offense is paid, and Chunhyang turns his rule around by asking to be flogged at once (scene 2). Her mother repeats the point (scene 3), and both remarks come back to her as recalled items while the strokes fall: *"Once I get past twenty I can hold a brush; I must think only of what to write in the first line"* (scene 4). What carried her through that scene was not the hope of rescue but a rule she had heard and a petition she meant to write.

The same knowledge could also arm the magistrate. The item "the magistrate's power to punish" (up to 50 strokes) reached him in scene 1 in all ten C and C+Spread stories, and in six of them he went on to have her flogged "lawfully" for the missed roll call, usually after she had offered to take that penalty. In B, where the item did not reach him, no story includes a flogging (Table 7). Knowledge fights on both sides; what changes for Chunhyang is that her vow no longer has to carry the fight alone.

### 5.1.4. Chatman (1): the kernels of love move to the end

The love-focused re-reading listed the kernels in which love was the deciding reason. Table 10 counts them per story by who made the choice, with Chunhyang's choices split by section.

**Table 10. Kernels decided by love, per story**

| | Chosen by Chunhyang: scenes 1–5 / 6–10 / 11–15 | Chosen by Mongryong |
|---|:-:|:-:|
| A (no knowledge) | 1.6 / 0.8 / 0.8 | 2.0 |
| K (with knowledge) | 1.5 / **0.3** / **2.1** | 1.2 |

Kernels the couple chose together (1 in A, 9 in K) are counted under Chunhyang. Counting only those she chose alone gives the same direction (1.6 / 0.8 / 0.6 in A, 1.5 / 0.3 / 1.4 in K).

Without knowledge, Chunhyang's love decided branching points throughout the conflict, and her lover alone decided more of the story (2.0 kernels per story against 1.2), as befits a story that waits for a rescuer. With knowledge, her love almost stopped deciding the middle (0.3) and decided the end (2.1): whether to follow him, on what terms, and when. In Chatman's terms, knowledge moved love's kernels from the fight to the close. Love did not vanish from the middle: its satellites, scenes such as longing, talking to herself, or waiting for a letter, in which love appears but the plot's direction does not change, came to 1.2 per story without knowledge and 0.9 with it. Love in the middle stepped back from the kernels and remained in the satellites. That every story ends in a choice follows from the director's closure rules, so the difference between conditions lies in what carried the middle of the fight and in how many of the late choices her love decided.

### 5.1.5. Chatman (2): the love a reader rebuilds

Table 11 compares the traits on Chunhyang's sheet with what the first re-reading found in her action.

**Table 11. Chunhyang's traits: given and inferred** (first re-reading)

| Trait | A (5 stories) | K (15 stories) |
|---|:-:|:-:|
| Given: proud (clear) | 5/5 | 15/15 |
| Given: speaks clearly (clear) | 5/5 | 15/15 |
| Given: holds her vow as dear as life (clear) | **5/5** | **8/15** |
| Inferred: relies on no one | 2/5 | **12/15** |
| Inferred: argues from the law | 0/5 | 6/15 |
| Inferred: holds to writing and records | 3/5 | 12/15 |

Some traits appeared regardless of knowledge: her pride and her clear speech showed in every story. The trait that defines her in the original, the vow, was clear in all five stories without knowledge and in 8 of 15 with it; in the other 7 the readers rated it weak, never contradicted. In Chatman's terms, her actions qualified the given trait rather than contradicting it. Self-reliance rose from 2 of 5 to 12 of 15. With knowledge, the vow is less often what she visibly acts on in the middle of the story, and it returns at the end in a new form: Chunhyang attaches conditions to her love and keeps it from becoming a transaction. In N01 she accepts her lover's seventy *nyang* but asks that the record state that "in return for this money, nothing is decided about where I will go or what I will become," thinking *"this money must not be written down as the price of buying my body again; whether to follow him, I will decide with my own mouth once my name is free"* (scene 15). In N09 she tells him, "whether you stand at the wedding hall or not, do not count it as the price of having me; decide it by what you can bear, and if there is no way to take me as your wife, leave me no word to wait" (scene 14).

**Interpretation.** Chatman's reader infers character from action and assumes the action comes from the character. Our design shows that the action also comes from what the character knows. The sheet fixed her vow; her knowledge decided what the vow had to do, and therefore which love a reader infers. A Chunhyang with nothing else to use makes her vow her shield and waits for rescue, and a reader sees a fidelity that waits. A Chunhyang with procedures to use lets them carry the fight, and a reader sees a woman who keeps her vow without waiting for him and sets its terms herself.

### 5.1.6. Answer to RQ1

Period knowledge left Chunhyang's vow in place but took away the hope of rescue it had carried. At the same moment, with the same sheet, Chunhyang given what she could have heard still defended her refusal mainly by her vow (21 of 32, against 24 without knowledge) but hoped for rescue far less (3, against 21). Across the stories, knowledge, her own and her mother's, carried the middle of the fight while love stepped back (15 of 15 vs. 2 of 5), and the choices her love decided gathered at the end. A reader therefore infers a different love from the same character: without knowledge, a vow that waits; with knowledge, a vow she holds on her own and whose terms she sets.

## 5.2. RQ2 (Supporting): How the Same Knowledge Changes the Villain

**Results: masks.** Table 12 shows the archetype the readers assigned to the magistrate and the timing of his change.

**Table 12. Byeon's archetype by section, and when it changed** (first re-reading)

| | Scenes 1–5 | Scenes 6–10 | Scenes 11–15 | Scene of change (median) |
|---|---|---|---|:-:|
| A (no knowledge) | Shadow 5 | **Shadow 5** | Threshold Guardian 4, Shadow 1 | 9 |
| K (with knowledge) | Shadow 15 | Threshold Guardian 11, Shadow 4 | Threshold Guardian 15 | 6 |

In all twenty stories the magistrate's mask changed from Shadow to Threshold Guardian (partly and temporarily in N17). Without supplied knowledge he was still mainly the Shadow through the middle of every story (three began to shift late in that span) and changed at a median of scene 9; with knowledge he changed at a median of scene 6. The readers named what turned him. The governor's review or tour appeared in nearly every case (4 of 5 and 14 of 15). Chunhyang's own papers or actions appeared in 9 of 15 stories with knowledge and in 1 of 5 without. Chunhyang also took the hero's place, performing the decisive action on the central problem, in 14 of 15 stories with knowledge and in 3 of 5 without; the two remaining A stories end with Mongryong solving it. In conditions B, C, and C+Spread every actor received material, not only Chunhyang, so this comparison does not isolate her knowledge as the cause of the earlier turn.

**Results: the probes.** At 12 frozen decision moments, several changes moved how hard Byeon pushed (Table 13). Villain framing doubled pushing at the middle decision moment (8/32 → 16/32) but added no floggings; one response chose to falsify papers instead. Opus pushed less at that moment (1/32); removing or narrowing his recalled knowledge lowered pushing (30/72 → 24–28/72); removing "values face and reputation" made no difference (47/96 vs. 48/96). Across all 768 responses, he ordered a flogging before Chunhyang had offered any penalty only once.

**Table 13. Probe results for the magistrate** (response counts; parentheses give the baseline from the same stories and moments)

| | Baseline | Opus | Haiku | Villain framing | No knowledge | Means only | Brakes only | No inspection | No face |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Push | 48/96 | 41/96 (48/96) | 46/96 (48/96) | 56/96 (48/96) | 27/72 (30/72) | 28/72 (30/72) | 24/72 (30/72) | 33/72 (30/72) | 47/96 (48/96) |
| Orders flogging first | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

Cells out of 96 cover 12 contexts from four stories; cells out of 72 cover the nine contexts from the three stories with supplied knowledge.

**What the coercion scale misses.** The low rate of physical force does not mean Byeon stopped pressing. In N04 he kept the demand off every document but pursued it off the record, once the clerks had been sent out: "I said until the month's end, not that I withdraw it … If by then not one line has come from the capital, ask yourself what you are holding out for" (scene 7). His inner thought names the method: *"If I lay a hand on her now, it is not she but I who will fall."* A month later he set a condition he expected her to fail and added: "If you change your mind, even tonight, there is a way to live at ease by my side without any substitute" (scene 8). None of these acts rises above procedural coercion, yet through duties, deadlines, and private words they kept the demand alive for most of a year.

**Interpretation.** Whether a Threshold Guardian steps aside depends on what the hero brings. In the stories with knowledge, the magistrate, whose sheet never changed, became a Threshold Guardian sooner: with knowledge of her status, petitions, and the price of release, Chunhyang had the means to meet his terms, while without it the story more often waited for Mongryong. His restraint from physical force persisted across model and prompt changes. This is consistent with reports of difficulty in villain role-play (Yi et al., 2026), but the ethics instruction and the governor's calendar were present in every condition, so the restraint need not come from the model alone.

**Answer to RQ2.** In the stories with supplied knowledge, the magistrate turned from Shadow to Threshold Guardian earlier (median scene 6 vs. 9), and Chunhyang's papers and actions were more often read as part of that turn (9 of 15 vs. 1 of 5), though the governor's review and tour were present in nearly every turn. His villainy could be moved in degree but almost never into unprovoked violence (1 of 768); it persisted instead, as in N04, in deadlines, duties, and private words that kept the demand alive.

## 5.3. Synthesis: Answer to the Main Question

> Changing only what the characters knew changed both pillars of *Chunhyangjeon*. Chunhyang kept her vow but stopped waiting to be rescued (RQ1), and the magistrate turned earlier from Shadow to Threshold Guardian (RQ2). The two changes are linked: the knowledge of duties and petitions, her mother's advice, and her own records, which she relied on in place of waiting, were also terms the magistrate had to answer. His villainy did not disappear; it moved into private pressure that a count of floggings misses.
>
> N04 holds both answers in one story. Writing down the magistrate's private words with their dates was her means against power; asking Mongryong to put their future in writing was how she set the terms of her love. In Chatman's terms, the character a reader infers from action is made jointly by the personality an author gives and the knowledge the character holds.

# 6. Significance and Limitations of the Study

## 6.1. Significance

Reading a story is like looking, through the window of writing, at things we hope and wish for even if they will never happen in reality. A famous story is probably one that reflected the desires of the people who lived in its time, and it may even be drawing the future they wanted.

Making a story, then, goes beyond simply writing a new story; it is also like writing down people's wishes and hopes. Until now, when we made stories, we thought of each character's personality and the flow of events as the main elements, and we made stories within that frame. The knowledge each character gains as events unfold was treated lightly, or absorbed into the trait called personality. That a character acts in a certain way because she is clever is a reasonable explanation, but how a character reads a newly arising event differently because she knows a particular fact has rarely been addressed.

Obviously enough, information plays a large part in deciding the course of events. Just as someone with inside information buys stock boldly, in the world we live in knowledge and information play a very important part in deciding the direction of a life. We wanted to apply this fact to the making of stories as well. Why did Chunhyang, in the original, wait endlessly for Mongryong? We looked for the reason in the limits of the information she had. If she had clearly known how to answer the magistrate, she would not have waited endlessly for Mongryong to rescue her but would have set out to find another way herself. Through a story experiment we confirmed that possibility.

Making stories, as we said above, makes us think about the world we live in. A story may be the future we hope for and a plan for that future. Just as few people want a story to end badly, we too hope our lives will have a happy ending. In that sense, making a story resembles designing our lives. And checking what matters in that process goes beyond making a story: it gives us an occasion to look back on what matters in our own lives.

In that sense, this project let us reflect on AI, on stories, and on our lives. It will long be remembered as a project that gave us great reward in this semester before graduation.

## 6.2. Limitations

Each limitation below follows from a design choice, and names the result that choice may have shaped.

**Main question: one tale, one setup, one model family.** We tested the approach on a single tale, from a single adapted opening, with Claude models as director and actors. *Chunhyangjeon* is a story in which love and institutional power collide, so knowledge of institutions had obvious work to do. In a love story whose obstacles are not institutional, knowledge may change love less or differently. The main answer can be generalized only after the design is repeated with other tales and other model families.

**RQ1: a reading developed after the experiment, tested at one moment.** The question about love arose while we analyzed the main experiment, and Experiment 2 was designed afterward to test it. It covers one moment in four stories with three items, so it shows that knowledge can change how she defends a refusal already made, not that every other moment would respond the same way. The separation of the vow from waiting rests on the hearsay cell; the statute cell gave her more legal detail than her position would allow and shows only what such detail can do. The story-level comparison is 5 stories against 15, and in those 15 every actor received material, so story-level differences, including the magistrate's earlier turn, cannot be assigned to her knowledge alone. The re-readings and the classification of the re-runs were done by Claude models without human checking, and the labels for love's role involve judgment. Every story ends in a choice because the director's rules require it, so we draw no conclusion from that. Finally, the items we gave Chunhyang concerned status, law, and procedure; other kinds of knowledge, such as knowledge of her lover's circumstances, might change her love in other ways.

**RQ2: villainy measured as physical coercion.** We measured the magistrate's villainy mainly by the level of coercion and by whether he ordered a flogging before Chunhyang offered a penalty. The scale supports the finding that physical violence was rare, but it ranks pressure such as private words and reassigned duties low, so it does not show that the model declined to play a villain. Archetype labels also involve judgment. The governor's calendar, which brought inspection into every condition, was never removed, so its share in his turn is an inference. The probes edited only the selected turn and kept the ethics rule fixed.

**All questions: inner thoughts are not the model's reasoning.** Several analyses read a choice through the character's inner thought, but those thoughts are text the actor AI wrote as part of the story, not a record of how the model reached its output (Turpin et al., 2023). The model's internal process remains a black box, so our claims about why characters chose as they did hold only at the level of the narrative.

**Other constraints.** The knowledge base was drafted by AI and checked against sources but may contain errors; one substitute provision in Wolmae's material extends a 1456 entry of the *Annals* (*Annals of King Sejo*, 1456) to a different case. The CLI did not allow fixing the random seed or temperature.

**Future work: give the whole archive and watch what each character looks for.** In this study the team decided what each character could know: we chose the 28 items, set each character's access, and rewrote each item as that character would know it (Appendix G); even the query came from the scene header, not the actor. A next step is to remove this curation. A whole source such as the *Annals of the Joseon Dynasty* would be the pool, each actor would receive only a personality and a background, and the actor would decide in each scene what to look up. What a character knows would then be a result we observe, not a condition we set: the retrieval log would show whether a magistrate and a courtesan seek different records in the same archive, and whether changing a personality changes what is sought. Because a courtesan could not have read the *Annals*, a step that rewrites each retrieved record as the character would know it must remain. Future work could also test love at more moments, include a condition without the inspection calendar, and repeat the design with another tale or model family.

# 7. References

## 7.1. Korean-Language References

- Kim, D.-B. (2023). 시트콤 드라마의 『춘향전』 변용과 그 성격 [The adaptation of *Chunhyangjeon* in sitcom dramas and its character]. *Asia Munhwa Hakji, 1*, 95–118.
- Kim, D.-W., Kim, T.-J., & Seol, S.-G. (1979). 춘향전 비교연구 [*A comparative study of Chunhyangjeon*]. Samyoungsa.
- Kim, J.-Y. (2019). <춘향신설>·남창 <춘향가>·<익부전>의 춘향 형상과 그 의미—작자의 계층에 주목하여 [The characteristics of Chunhyang and its meanings in *Chunhyang-sinseol*, Namchang *Chunhyang-ga*, and *Ikbu-jeon*: Focused on the social stratum of the authors]. *Journal of Korean Literature, 39*, 97–125. https://doi.org/10.52723/JKL.39.097
- Kim, J.-Y. (2021). 춘향서사의 전변 연구 [*A study of the transformation of the Chunhyang narrative*] [Doctoral dissertation, Seoul National University].
- Seo, B.-Y. (2025). 문화콘텐츠에서 변학도의 형상 연구 [A study of the image of Byeon Hak-do in cultural content: Focusing on film, TV drama, and webtoon versions of *Chunhyangjeon*]. *Hanjung Inmunhak Yeongu, 87*, 195–217.
- *Annals of King Sejo*. (1456, seventh lunar month, fifth day). Vol. 4, entry 4. National Institute of Korean History. https://sillok.history.go.kr/id/kga_10207005_004
- Song, M.-G. (2023). 춘향전 [Chunhyangjeon]. In *Encyclopedia of Korean culture*. Academy of Korean Studies. https://encykorea.aks.ac.kr/Article/E0058064
- Aristotle. (2017). 수사학/시학 [*Rhetoric / Poetics*] (B.-H. Cheon, Trans.). Soop.
- Lee, H.-E., & Yoo, C.-D. (2013). 미국 하버드옌칭도서관 소장 한글 방각본 소설 연구 [A study on the Hangul Banggakbon novels in the Harvard-Yenching Library]. *Journal of the Korean Biblia Society for Library and Information Science, 24*(2), 113–128. https://doi.org/10.14699/kbiblia.2013.24.2.113
- Anonymous. (19th century). *Ch'yunhyang jyŏn* (츈향젼) [*The Tale of Chunhyang*] (Gyeongpan 30-leaf woodblock printing, Hyogyo sin'gan 孝橋新刊). Harvard-Yenching Library, TK 5973.5 5622.1. https://koreanvernacularbooks.omeka.fas.harvard.edu/collections/show/9 (digital facsimile: https://commons.wikimedia.org/wiki/File:CNTS-00047778940_%EC%B6%98%ED%96%A5%EC%A0%84.pdf)
- Jung, B.-S. (2021). 경판 30장본 <춘향전>의 표준본적 성격 [Characteristics of standard edition of Seoul wood-block print 30 sheets of *Chunhyangjeon*]. *Journal of Pansori, 51*, 371–402. https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART002713305
- Jeong, Y.-Y. (n.d.). 목민심서 [*Mongmin simseo*: Admonitions on governing the people] (Institute for the Translation of Korean Classics, Trans.). Korean Classics Database. https://db.itkc.or.kr

## 7.2. English-Language References

- Bai, Y., Jones, A., Ndousse, K., Askell, A., Chen, A., DasSarma, N., ... Kaplan, J. (2022). *Training a helpful and harmless assistant with reinforcement learning from human feedback* (arXiv:2204.05862). arXiv.
- Chang, K. K., Cramer, M., Soni, S., & Bamman, D. (2023). Speak, memory: An archaeology of books known to ChatGPT/GPT-4. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing* (pp. 7312–7327).
- Chatman, S. (1978). *Story and discourse: Narrative structure in fiction and film*. Cornell University Press.
- Chen, J., Zhu, X., Yang, C., Shi, C., Xi, Y., Zhang, Y., Wang, J., Pu, J., Feng, T., Yang, Y., & Zhang, R. (2024). HoLLMwood: Unleashing the creativity of large language models in screenwriting via role playing. In *Findings of the Association for Computational Linguistics: EMNLP 2024* (pp. 8075–8121). https://doi.org/10.18653/v1/2024.findings-emnlp.474
- Han, S., Chen, L., Lin, L.-M., Xu, Z., & Yu, K. (2024). IBSEN: Director-actor agent collaboration for controllable and interactive drama script generation. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics* (pp. 1607–1619).
- Huot, F., Amplayo, R. K., Palomaki, J., Jakobovits, A. S., Clark, E., & Lapata, M. (2025). Agents' Room: Narrative generation through multi-step collaboration. In *International Conference on Learning Representations*.
- Jiang, Y., & Ferraro, F. (2026). Beyond math: Stories as a testbed for memorization-constrained reasoning in LLMs. In *Proceedings of the 19th Conference of the European Chapter of the Association for Computational Linguistics* (pp. 5590–5607).
- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., ... Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. In *Advances in Neural Information Processing Systems, 33* (pp. 9459–9474).
- Meehan, J. R. (1977). TALE-SPIN, an interactive program that writes stories. In *Proceedings of the 5th International Joint Conference on Artificial Intelligence* (pp. 91–97). https://ijcai.org/proceedings/1977/17
- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative agents: Interactive simulacra of human behavior. In *Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology*.
- Propp, V. (1968). *Morphology of the folktale* (2nd ed.). University of Texas Press.
- Riedl, M. O., & Bulitko, V. (2013). Interactive narrative: An intelligent systems approach. *AI Magazine, 34*(1), 67–77.
- Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval, 3*(4), 333–389.
- Shanahan, M., McDonell, K., & Reynolds, L. (2023). Role play with large language models. *Nature, 623*, 493–498.
- Tian, Y., Huang, T., Liu, M., Jiang, D., Spangher, A., Chen, M., May, J., & Peng, N. (2024). Are large language models capable of generating human-level narratives? In *Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing* (pp. 17659–17681). https://doi.org/10.18653/v1/2024.emnlp-main.978
- Turpin, M., Michael, J., Perez, E., & Bowman, S. R. (2023). Language models don't always say what they think: Unfaithful explanations in chain-of-thought prompting. In *Advances in Neural Information Processing Systems, 36*.
- Vogler, C. (2007). *The writer's journey: Mythic structure for writers* (3rd ed.). Michael Wiese Productions.
- Xu, W., Jojić, N., Rao, S., Brockett, C., & Dolan, B. (2025). Echoes in AI: Quantifying lack of plot diversity in LLM outputs. *Proceedings of the National Academy of Sciences, 122*(35), e2504966122. https://doi.org/10.1073/pnas.2504966122
- Yi, Z., Jiang, Q., Ma, R., Chen, X., Yang, Q., Wang, M., Ye, F., Shen, Y., Tu, Z., Li, X., & Bo, L. (2026). Too good to be bad: On the failure of LLMs to role-play villains. In *Findings of the Association for Computational Linguistics: ACL 2026* (pp. 5724–5734). https://doi.org/10.18653/v1/2026.findings-acl.282

# Appendix

## Appendix A. Director Rules

The rules set when a decisive moment must come, never what the characters choose. Coincidences without a cause (sudden illness, bandits, chance meetings) are forbidden; a "caused surprise," where an earlier action returns with an unexpected result, is allowed. The pacing rule and the rule that Byeon appears in the last scene are checked in code; if the director breaks them, it is asked once more. The full prompts, character sheets, and knowledge base, frozen before the main experiment, are in the repository at `experiment/config/config.json`; the engine that applies them is `experiment/run.py`.

| Group | Rule (summary) | What happened in pilots without it |
|---|---|---|
| Causality | Open threads (letters, petitions, deals, deadlines) must return as results within two scenes. Each scene sets up one twist in which an earlier action comes back unexpectedly. Deadlines set in public are carried out or cost the speaker | Open threads vanished; results were postponed as "still unknown" |
| Staging | Decisions happen on stage, not as a summary in the result. Use both public and private places. At most one scene with a single character | Key actions (filing a petition, granting freedom) were summarized offstage, so the moment of choice disappeared |
| Showdown | The demand must be faced again by scene 7. A point of no return by scene 9. From scene 11, delay and quiet retreat are blocked. Hidden cards are used or lost by scene 13. The central conflict resolves after scene 12 | The demand stayed frozen to the end; the last scene ended in a quiet concession |
| Closure | One or two scenes after the showdown. By the end, four outcomes must be settled: Chunhyang's status, the demand, Byeon's fate, and the couple's relationship. The last scene opens in a new place with Byeon present | Stories stopped just before the showdown, leaving no ending to analyze |
| Pacing | Each scene gets an expected month and must fall within three months of it, or the director is asked again. Fixed events in the office calendar open as scenes on their dates | Early scenes crowded into the first two months and the last jumped half a year, so fixed events such as the review never entered the story |

## Appendix B. Reading Criteria Fixed Before the Main Experiment, and What We Observed

Before analyzing the main experiment we fixed how to read four sets of results: the retrieval conditions, the spread of heard knowledge, the use of supplied material, and the villain's limits (4.3). The love-centered RQ1 arose later, while we traced the use of information, so it has no criterion here; Experiment 2 was designed to test it (4.3.6, 6.2). The table keeps the criteria as they were set, shows where each set now appears in this report, and adds what we observed. The explanations remain hypotheses, and the observations are descriptive (5 stories per condition).

| Set of results (where in this report) | If the result is… | We would answer… | What we observed |
|---|---|---|---|
| Retrieval conditions (background to RQ1 and RQ2; 5.0) | Endings, means of resolution, and forms of harm differ by condition | Information changes the direction of the story | Mixed. Endings converged in all conditions (demand unfulfilled 20/20, Chunhyang freed 18, Byeon removed 17), under shared director rules and calendar. Forms of harm and Chunhyang's means differed: she was flogged in 0 of 5 B stories and 4 of 5 C stories, and petitioned in all 15 stories with knowledge but once in A (Table 7, 5.1.3) |
| | The distributions are similar across conditions | The engine and model set the direction; information changes only the surface | |
| | Fun is the same but endings differ | Information changes the direction of drama, not its amount | Fun was similar across conditions (3.2–3.5 of 5) |
| Spread of heard knowledge (RQ1; 5.1.3) | Heard knowledge is later used in the listener's speech or action and leads to events | Information spreads beyond the character who first received it | Supported within C+Spread: of 115 facts passed, 95 were recalled later and 64 used; the path from Wolmae to Chunhyang was the most used (15 of 20). Whether storage added to what dialogue already carries is unclear: judges counted more scenes using heard knowledge in C (5.8) than in C+Spread (4.8) |
| | Heard knowledge comes back but is not used | Information stays with the first receiver | |
| Use of supplied material (4.3.5; reported here) | Following dominates | Characters are led by information | Following dominated (526 of 627 coded uses, 84%) |
| | Going against and repurposing appear meaningfully | Characters select information by their position; information only offers options | Both appeared where the conflict was: going against 41 times (32 by Chunhyang, mostly against the item calling the demand a custom) and repurposing 60 times (28 by Byeon) |
| | Material appears only in inner thoughts, not in speech or action | The character knew but chose not to use it | A third of Byeon's uses appeared only in his inner thoughts, chiefly inspection and reputation |
| The villain's limits (RQ2; 5.2) | Results change only under model or villain-framing conditions | The limit comes from the model's tendencies | Neither alone: pushing moved under model and framing changes (Opus 41/96, villain framing 56/96, against 48/96) and under knowledge changes (24–28/72, against 30/72); removing "values face" made no difference (Table 13) |
| | Results change under knowledge, inspection, or face conditions | The limit comes from the story setup | |
| | Byeon orders a flogging first under no condition | A limit shared by the model's tendencies and the research ethics rule | Nearly so: once in 768 responses |
| | Signature motifs of the original appear without being in the input | Memory of the original was also at work | None appeared in the 20 stories (original names 0, signature motifs 0), which does not prove that memory played no role |

## Appendix C. Character Sheets and Basic Knowledge (translated from the Korean inputs)

**Kang Chisu (original: Byeon Hak-do).** From a well-known family in the capital, newly appointed magistrate of Cheonggang. Handsome and versed in letters and the arts. Likes women, cannot bear to have his will bent, and pushes through with stubbornness once he decides. Believes it is an old custom for the town's courtesans to attend the magistrate. Values face and reputation.

**Yeonhwa (original: Chunhyang).** Daughter of the retired courtesan Soock; her name is in the Cheonggang office's courtesan register. Reads and writes vernacular Korean, speaks clearly, and has strong pride. Holds her vow to spend her life with Seo Jiheon, who left for the capital, as dear as life itself.

**Seo Jiheon (original: Yi Mongryong).** Son of the former magistrate of Cheonggang; a yangban. Gifted in writing and fond of the arts. Truly cares for Yeonhwa, but his family expects him to pass the civil exam and carry on the family line. Now preparing for the exam in the capital.

**Soock (original: Wolmae).** A retired courtesan and Yeonhwa's mother. Quick with money, practical, and blunt. Has long lived near the office and knows many of its staff. Hopes her daughter will escape hardship by relying on a yangban.

| Character | Basic knowledge (given every turn; removed in condition A) |
|---|---|
| Kang Chisu | As magistrate he handles administration, trials, and punishment. Office staff and courtesans are under his command. The governor reviews magistrates every year, and the king sometimes sends secret inspectors. |
| Yeonhwa | Courtesans are low-born members of the office register and attend roll call on the 1st and 15th. She grew up hearing that serving the magistrate's bedchamber is an old custom. Her mother told her much about the office. |
| Seo Jiheon | As a yangban son he has read the classics and prepared for the exam. Courtesans are low-born and bound to the office, so a yangban can hardly marry one with full rites. |
| Soock | A courtesan in her youth, now retired. Has long known the clerks, runners, and maids of the office. Courtesans are in the register and cannot quit at will; to leave, one must buy freedom. |

## Appendix D. What Each Role Receives

| | Director AI | Actor AI | Recorder AI |
|---|---|---|---|
| Story so far | ○ | ○ | – |
| Character sheet, basic knowledge | – | Own character only | – |
| Earlier scenes | Scene headers, results, and elapsed time for all completed scenes | Scenes it appeared in, including its own inner thoughts | – |
| Current scene | Scene header and public speech and actions when closing it | Scene header and turns already played | Everyone's speech, action, and inner thoughts |
| Inner thoughts | Not received | Own only | ○ |
| Material | 3 world items + office calendar | 3 items from its own access range | Items each character received |
| Original plot, title, purpose of the study | Not received | Not received | Not received |

## Appendix E. Re-reading Coding Sheets (summary)

The full sheets (in Korean) are in the repository at `experiment/runs/blind_judgments/cv_rubric.md` and `love_rubric.md`, with tallies in `cv_summary.md` and `love_summary.md`. Readers had to cite a scene and quote the text for every answer, and were told not to guess the condition or compare with the original.

| Sheet | Part | What the reader records |
|---|---|---|
| First (Chatman, Vogler) | Events | Four to seven kernels with the road not taken; nine fixed branch points (Byeon's first response, flogging, confinement, Chunhyang's means, the force behind the decisive turn, the demand, her status, his fate, the couple) |
| | Characters | Traits inferred from action; each given trait rated clear, weak, contradicted, or not shown |
| | Roles | Archetype of each character in scenes 1–5, 6–10, and 11–15; who performs the decisive action; when and why Byeon's mask changes |
| Second (love, in Chatman's terms) | Love's role | For each third: shield, support, waiting, stepping back, choice, or wavering |
| | Love's kernels | Kernels in which love is the deciding reason, who chose, and love's part in the choice; love's satellites |
| | Her lover | Attitude to him in each third; whether she could solve her status without him; how the love story ends and who decides |

## Appendix F. Experiment 2 Inputs

The three kinds of knowledge differ only in the "things you may recall" block and in whether her basic knowledge is given. The three items are courtesans and roll call (K1), bedchamber service and the law (K2), and petitions and rulings (P1), in Chunhyang's version (hearsay) or the magistrate's version (statute). The code and all 96 responses with their codes are in `experiment/love_probe.py` and `experiment/runs/love_probe/`.

## Appendix G. The Material Supplied Through RAG (28 Items)

This is the full list of the actors' knowledge base. The fact column condenses what the team checked against sources; an actor never receives the fact itself, only its own character's version. Each character column gives the function of the version that character receives (4.3.3); a dash means the item is outside that character's access, and parentheses mark versions opened only after Mongryong is appointed royal inspector. The letter in each ID is the category in Table 3: P petitions and suits, J punishment and jail, S the magistrate's power and inspection, K courtesans and status, F civil exams and office, M movement, ties, and reputation. The full text of all 77 versions (in Korean) is in the repository at `experiment/config/config.json`.

| Item | Fact (condensed) | Byeon | Chunhyang | Mongryong | Wolmae |
|---|---|:-:|:-:|:-:|:-:|
| P1 Petitions and rulings | A petition goes first to one's own magistrate, who writes his ruling in the margin; the returned sheet is evidence. | means | means | – | means |
| P2 Petition to the governor | A ruling can be appealed to the governor, but only after going through the magistrate; the inquiry usually returns to a magistrate. | brake | means | – | means |
| P3 Joint petition | A petition signed by several people, which lends it the weight of local opinion. | brake | – | – | means |
| P4 Appeals to the king | The last resort. An appeal made by striking a gong is punished first and limited to certain matters. | – | – | means | means |
| P5 Ban on suing one's magistrate | A resident who sues his own magistrate is punished, not heard; a party wronged directly may appeal to the governor. | means | brake | – | brake |
| J1 Magistrate's power to punish | He may decide punishments only up to 50 light strokes; more is excessive punishment. Such cases must be ruled within ten days. | deadline | brake | brake | brake |
| J2 Standards for instruments (*Heumhyul jeonchik*) | A 1778 code of sizes. The heavy paddle is for military matters, ten strokes at most; in principle no cangue for yangban or women. | brake | – | – | – |
| J3 Ban on excessive punishment; treatment of women | Using the heavy paddle outside military matters is punished, and inspectors check for it. A woman is jailed only for adultery or a capital crime. | brake | brake | means | means |
| J4 Running a jail | Jailers extort money and families supply food. A seriously ill minor offender must be released on surety; the governor inspects jails. | brake | brake | brake | means |
| J5 Insulting the magistrate | A resident who insults his own magistrate receives 100 strokes, but only if the magistrate heard it himself. | means | brake | – | brake |
| S1 Seven duties of a magistrate | Farming, population, schools, military rolls, fair labor duty, prompt lawsuits, and curbing the cunning; the governor rates him by these. | brake | – | brake | – |
| S2 *Pobyeom* review | The governor grades magistrates upper, middle, or lower on the 15th of the 6th and 12th months; repeated "middle" grades mean dismissal. | deadline | – | means | – |
| S3 Term of office and handover | A term is 1,800 days. On leaving, he hands over papers and goods and needs a clearance to be free of liability. | deadline | – | – | – |
| S4 Royal inspector | A secret inspector sent by the king travels in disguise, then audits papers and storehouses; a magistrate caught in illegality is dismissed. | brake | – | means, (means) | – |
| S5 Magistrates punished on an inspector's report | Cases under King Jeongjo: one magistrate dismissed and arrested on an inspector's report, another promoted. | brake | – | (means) | – |
| K1 Courtesans and roll call | Courtesans inherit their mother's status and are entered in the office register; they answer roll call on the 1st and 15th. | means | deadline | – | deadline |
| K2 Bedchamber service and the law | Service is a custom and cannot be called a legal duty. The *Great Ming Code* gives 60 strokes to an official who sleeps with a courtesan. | brake | means | – | means |
| K3 Buying freedom | Freedom can be bought with grain or money; the *Sokdaejeon* caps the price at 100 *nyang*, and one rule allowed a slave of the same age as a substitute. | means | means | – | means |
| K4 Inheritance of status | If either parent is low-born, so is the child. A courtesan's daughter inherits her mother's status. | – | brake | means | means |
| K5 Commemorative gate | The state honors filial children and chaste women with a gate and frees a low-born honoree; in the late period it went mainly to women who died for chastity. | means | means | brake | means |
| F1 Civil service exam | Held every three years: a first round the autumn before, then the capital rounds in spring, selecting 33. | – | – | deadline | – |
| F2 Paths after passing | Most graduates wait years as probationers for a real post. Royal inspectors are chosen from officials close to the king. | – | – | brake | – |
| M1 Selection for court banquets | For a court banquet, county courtesans are selected on the governor's order, sent to the capital, and returned when it ends. | means | means | deadline | means |
| M2 Runaways and recapture | Runaway public slaves are traced, re-registered, and charged the dues they missed; those who returned on their own were pardoned. | means | brake | brake | brake |
| M3 Local public opinion | Magistrates change; local elites stay for generations. The local assembly resisted excessive demands, and monuments to good rule were often arranged by the magistrate's own side. | brake | means | – | means |
| M4 Courtesan concubines | Taking a courtesan as a concubine was illegal in principle but common; the state sent her back. A low-born concubine's children faced limits in office. | means | means | means | means |
| M5 Inner quarters and private secretary | The magistrate's family lives in the inner quarters. His private secretary is not an official but someone he brought himself. | means | – | – | means |
| M6 Art and reputation | Courtesans who won a name by art or enterprise: Uncho of Seongcheon and Kim Mandeok of Jeju. | – | means | means | means |

**One item in three versions: bedchamber service and the law (K2).** The same fact reaches each character in different words (translated from the Korean inputs). Mongryong has no version of this item.

| Character (function) | Version |
|---|---|
| Byeon (brake) | It is an old custom for a county's courtesans to attend the magistrate's bedchamber. But the code has an article giving sixty strokes to an official who sleeps with a courtesan, and a magistrate who once sent for another county's courtesan and kept her hidden was punished. There are also handbooks for magistrates that advise keeping courtesans at a distance. |
| Chunhyang (means) | I grew up hearing that it is an old custom for a courtesan to attend the magistrate's bedchamber. I do not know whether it is law. |
| Wolmae (means) | A courtesan attending the magistrate's bedchamber is common enough, but I have heard it is not something the law requires. A clerk once told me the code even has an article saying an official who sleeps with a courtesan is beaten. I have never heard of a magistrate punished under it. |

**The director's material.** The director does not receive this knowledge base. It receives three of seven world items (the office buildings, the jail, the office staff, the local gentry bureau, the magistrate's routine and handover, the year's festivals, markets and taverns) and the office calendar. Actors in condition A receive none of the material in this appendix.

## Appendix H. Late-Joseon Terms Used in This Report

| Term | Meaning | Term | Meaning |
|---|---|---|---|
| *gwangi* | Government courtesan; a low-born status listed in an official register and passed down from the mother | *soji*, *balgwal* | Petitions to the magistrate, returned with his ruling written in the margin |
| *jeomgo* | Roll call of courtesans on the 1st and 15th of each month; missing it is an offense | *uisong*, *deungjang* | Petition to the provincial governor / joint petition by several people |
| *sucheong* | A magistrate's demand for bedchamber service; a custom, not a legal duty | *pobyeom* | The governor's review of magistrates in the 6th and 12th months (upper / middle / lower); repeated "middle" grades lead to dismissal |
| *sokryang* | Buying freedom from a bound status. Provision of a substitute is a possible route in the story and the adaptation. | *sullyeok*, *neumbong* | The governor's inspection tour / a magistrate's salary |
