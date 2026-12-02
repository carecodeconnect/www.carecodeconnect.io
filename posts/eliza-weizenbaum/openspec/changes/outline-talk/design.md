# Design

## Context

Source PDFs are held locally, outside the repo. Literature review page numbers are often PDF indexes, not printed pages.

## Goals / Non-Goals

**Goals:** a running order with sourced quotations and images.

**Non-Goals:** writing the script (the author does that), new demos, sections on Weizenbaum's later critique.

## Decisions

### Running order (minutes are a proposal)

| # | Section | Min | On screen |
|---|---|---|---|
| 1 | Title and BASIC opening (existing) | 3 | Live BASIC |
| 2 | Overview | 2 | Aim of the talk |
| 3 | Dartmouth, 1955 | 3 | Typescript page |
| 4 | Automata Studies, 1956 | 2 | Title page |
| 5 | Imitation game, 1950 | 3 | Turing quotations |
| 6 | Turing's life | 2 | Portrait, Hodges quotation |
| 7 | Weizenbaum | 2 | Portrait |
| 8 | ELIZA's aims, 1966 | 4 | Quotations |
| 9 | "World's first chatbot"? | 2 | The phrase, then the qualification |
| 10 | Carl Rogers | 1 | Portrait |
| 11 | Demo (existing) | 4 | MAD-SLIP ELIZA |
| 12 | Next Steps | 2 | To be written |

The order is thematic: Turing (1950) comes after Dartmouth (1955). The notes should say so.

### Key theme: trust, passing, credibility

Proposed thread; interpretation, for the author to confirm:

- Dartmouth: to "simulate" intelligence. What would make the simulation credible?
- Automata Studies: Turing's definition turns on deceiving a questioner.
- Imitation game: passing as a test. Turing's life: passing as a condition of being accepted.
- ELIZA: plausibility comes partly from the person. Weizenbaum 1967, p. 1 of the PDF (unchecked): "The human speaker will contribute much to clothe ELIZA's responses in vestments of plausibility."
- Rogerian interview: an institutional role that makes knowing almost nothing credible.
- Next Steps: what this asks of trust in generative AI.

### Quotations

Checked against the PDF in this planning pass:

- Dartmouth typescript p. 1: "every aspect of learning or any other feature of intelligence can in principle be so precisely described that a machine can be made to simulate it." Next sentence: "An attempt will be made to find how to make machines use language, form abstractions and concepts, solve kinds of problems now reserved for humans, and improve themselves."
- *Automata Studies*, preface p. v, on Turing: a machine thinks if it can "imitate a human being by answering questions sufficiently well to deceive a human questioner for a reasonable period of time." A bridge from section 4 to 5.
- *Automata Studies*, preface p. vi: a machine that looks up responses in a "dictionary" could satisfy Turing's definition but "does not reflect our usual intuitive concept of thinking." Optional pointer towards ELIZA.
- Weizenbaum 1966, p. 36 (abstract): "ELIZA is a program operating within the MAC time-sharing system at MIT which makes certain kinds of natural language conversation between man and computer possible."
- Weizenbaum 1966, p. 42: "the psychiatric interview is one of the few examples of categorized dyadic natural language communication in which one of the participating pair is free to assume the pose of knowing almost nothing of the real world." Main evidence for section 9. OCR errors corrected; compare with the scan.
- Weizenbaum 1976 (epub, printed page to find): ELIZA was to "play (I should really say parody) the role of a Rogerian psychotherapist engaged in an initial interview with a patient."
- Shrager 2024, abstract: Weizenbaum "did not intend to invent the chatbot, but rather to build a platform for research into human-machine conversation."

Taken from the literature reviews, unchecked:

- McCarthy, retrospective slides: "The term was chosen to nail the flag to the mast, because I (at least) was disappointed at how few of the papers in Automata Studies dealt with making machines behave intelligently."
- Turing 1950: "The object of the game for the interrogator is to determine which of the other two is the man and which is the woman." and "What will happen when a machine takes the part of A in this game ?"
- Hodges 2014, PDF p. 203-204: "Like any homosexual man, he was living an imitation game, not in the sense of conscious play-acting, but by being accepted as a person that he was not."
- Weizenbaum 1966: "ELIZA is a program which makes natural language conversation with a computer possible."
- Ciston et al. 2026, p. 47: "At the age of 13, he fled with his parents from Nazi Germany and emigrated to Detroit."

Copeland and Proudfoot (p. 19) say the man-imitates-woman game is "frequently misunderstood" and that Hodges calls it irrelevant as an introduction to the test. So Hodges supports the life-as-imitation-game reading, not the man/woman game's importance.

### Images

- Dartmouth: PDF page 2 of the AI Magazine reprint, which photographs typescript p. 1 (embedded scan is 991x1280). Crop out the magazine page. A Stanford copy, if it has a better scan, may be sharper.
- *Automata Studies*: PDF p. 3 is the title page with authors and editors. PDF p. 1 is literally first but says only "Annals of Mathematics Studies Number 34", so p. 3 is used.
- Weizenbaum: `File:Weizenbaum_1982.jpg`, Commons, public domain, RIT, 692x1017.
- Rogers: `File:Carl_Ransom_Rogers.jpg`, Wikipedia's lead image, CC BY 2.5, 527x689.
- Turing: `File:Alan_Turing_(1951).jpg`, Commons, public domain, Elliott & Fry, 800x1067.

## Risks / Trade-offs

- The retrospective McCarthy quotation explains the term "artificial intelligence", not the aim of AI. Keep them separate.
- Twelve sections in 30 minutes is tight. Cut the BASIC opening first.
- White scans on a black deck will glare. Try dimming or inverting before altering the scans.
- Licence details are as listed by Commons; scan reuse of Dartmouth and Princeton pages has not been cleared.
