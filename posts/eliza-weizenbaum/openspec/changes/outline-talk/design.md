# Design

## Context

Source PDFs are held locally, outside the repo. Literature review page numbers are often PDF indexes, not printed pages.

## Goals / Non-Goals

**Goals:** a running order with sourced quotations and images.

**Non-Goals:** writing the script (the author does that), new demos.

## Decisions

### Running order (minutes are a proposal)

| # | Section | Min | On screen |
|---|---|---|---|
| 1 | Title and BASIC opening (existing) | 1 | Live BASIC |
| 2 | Overview | 1 | Aim of the talk |
| 3 | Dartmouth, 1955 | 2 | Typescript page |
| 4 | Imitation game, 1950 | 3 | Turing quotations |
| 5 | PASSING | 2 | Goffman, Garfinkel |
| 6 | Turing's life | 2 | Portrait, Hodges |
| 7 | Weizenbaum | 2 | Portrait |
| 8 | ELIZA, 1966 | 1 | 1965 photo, aim |
| 9 | ELIZA DEMO | 3 | Live MAD-SLIP on CTSS |
| 10 | Turing test; "world's first chatbot"? | 2 | "Striking form", then ELIZA as platform |
| 11 | The name: Weizenbaum, Pygmalion, My Fair Lady | 2 | Quotations, trailer |
| 12 | THE ELIZA EFFECT | 3 | Credibility, secretary, 1976 book, Turkle, Garfinkel, Wizard of Oz, con man |
| 13 | After ELIZA | 2 | Mavis Beacon, Colby and PARRY, Woebot |
| 14 | From builder to critic | 3 | Shift, judgement and calculation, artificial intelligentsia, Agre |
| 15 | The ELIZA effect now; how to build | 2 | So et al. diagram, Weizenbaum |
| 16 | Next Steps | 1 | Inventing ELIZA lessons; can and ought (1976, p. 227) |

The minutes now total 32, over the 30 available; the author is to cut and confirm (task 1.2).

The order is thematic: Turing (1950) comes after Dartmouth (1955). The notes should say so.

### Key theme: trust, passing, credibility

Proposed thread; interpretation, for the author to confirm:

- Dartmouth: to "simulate" intelligence. What would make the simulation credible?
- Imitation game: passing as a test. Turing's life: passing as a condition of being accepted.
- ELIZA: plausibility comes partly from the person. Weizenbaum 1967, p. 1 of the PDF (unchecked): "The human speaker will contribute much to clothe ELIZA's responses in vestments of plausibility."
- Psychiatric interview: an institutional role that makes knowing almost nothing credible.
- Next Steps: what this asks of trust in generative AI.

### Quotations

Checked against the PDF in this planning pass:

- Dartmouth typescript p. 1: "every aspect of learning or any other feature of intelligence can in principle be so precisely described that a machine can be made to simulate it." Next sentence: "An attempt will be made to find how to make machines use language, form abstractions and concepts, solve kinds of problems now reserved for humans, and improve themselves."
- Weizenbaum 1966, p. 36 (abstract): "ELIZA is a program operating within the MAC time-sharing system at MIT which makes certain kinds of natural language conversation between man and computer possible."
- Weizenbaum 1966, p. 42: "the psychiatric interview is one of the few examples of categorized dyadic natural language communication in which one of the participating pair is free to assume the pose of knowing almost nothing of the real world." Main evidence for section 9. OCR errors corrected; compare with the scan.
- Weizenbaum 1976 p. 3: ELIZA was to "play (I should really say parody) the role of a Rogerian psychotherapist engaged in an initial interview with a patient."
- Shrager 2024, abstract: Weizenbaum "did not intend to invent the chatbot, but rather to build a platform for research into human-machine conversation."

- Weizenbaum 1966, pp. 42-43 (scan): "ELIZA shows, if nothing else, how easy it is to create and maintain the illusion of understanding, hence perhaps of judgment deserving of credibility. A certain danger lurks there." Also p. 42: "The human speaker will, as has been said, contribute much to clothe ELIZA'S responses in vestments of plausibility."
- Weizenbaum 1966, p. 42, on experiments: "Some subjects have been very hard to convince that ELIZA (with its present script) is not human. This is a striking form of Turing's test."
- Weizenbaum 1966, p. 36 (scan), on the name; *Pygmalion* Act I (PDF 94), "pass that girl off".
- Weizenbaum 1976, secretary: checked in the epub; p. 6 is from *Inventing ELIZA*'s endnote 30 (its pp. 127-128 question the anecdote; Roach calls her the "missing secretary").
- Kelley 1983, p. 193: checked only as quoted in Pelikan, Bu and Ju 2025; the 1983 paper is not held. Pelikan et al. say the technique appears earlier, in 1970s work.
- Weizenbaum 1976, printed pages read from OCR of the scan: 3 (parody), 6 (secretary), 7 (delusional thinking), 10 (single analogy), 13 (logicality), 196 (hubris), 200 (computable), 207 (nothing at all), 227 (wisdom).
- *Inventing ELIZA* p. 45 (trickster), p. 47 (Weizenbaum in Crevier, p. 133: "my status as a charlatan or con man. But the other side of the coin is that I freely stated it."), p. 48 (McCorduck interview, "con man"). P. 47 also calls ERMA's hidden programmer a "Wizard of Oz" technique.
- *Inventing ELIZA* pp. 47-50 (con context): ERMA, Datamation article, yes/no trick, "tricks... in a bundle" (Crevier), checked in the PDF. The text does not say Weizenbaum hid the ERMA programmer.
- Added and checked: 1966 p. 36 (magic, scan); 1976 pp. 179, 229, 255, 256, 259, 260, 270 (scan OCR); *Inventing ELIZA* pp. 53, 55, 58, 262; Agre 1997 (author's copy, PDF p. 20); Crawford p. 118; Turkle, Second Self, 2004 acknowledgments.
- McCarthy's "moralistic and incoherent" is in the version on his Stanford site, not in the 3-page PDF held.
- The 1975 McCorduck interview and Crevier p. 133 are cited through *Inventing ELIZA* (notes 19-21); originals not seen.
- Agre cites Weizenbaum; no source found says Weizenbaum shaped Agre's work.
- "Not Without Us": both quotations checked in the SIGCAS PDF, printed p. 4 (PDF p. 3; article pp. 2-7). So et al. 2026 checked in the PDF (pp. 1-3); a design provocation, no user study. CPHR pp. 268-273 checked in scan OCR.
- Weizenbaum 1967 pp. 478-479 read from the scan (scripts as subroutines, fetching scripts from disk, "designed to reveal, as opposed to conceal"). 1966 p. 43 retrieval goal from scan. "RAG-like" is the author's comparison. Mavis Beacon lineage is "indirect" (*Inventing ELIZA* p. 249), and its creator Les Crane did not mention ELIZA.
- "Artificial intelligentsia" is Louis Fein's phrase, credited by Weizenbaum.
- Goffman 1963, p. 42 (PDF 51); Garfinkel 1967, pp. 136-137 (PDF 76, scan read by eye).
- Turkle 1995, printed p. 101 (PDF 103; the literature review gives the PDF page).
- *Inventing ELIZA*, printed p. 23 (PDF 25): Project MAC reports "emphasize ELIZA's original conception as an educational and research tool rather than merely a conversational chatbot."
- Book slide: the three passages are quoted from the 1976 original (pp. 2, 7, 10, checked against the scan OCR), chosen because *Inventing ELIZA* quotes them (pp. 55, 51, 55).
- *Inventing ELIZA*, printed pp. 54-55 (PDF 56-57): criticisms. "single analogy" is also in the 1976 epub; its p. 10 is from their note 61. "delusional thinking" (p. 51, PDF 53) is also in the epub. Not used on the book slide: "What we have to fear" (p. 55), absent from the epub, and "no human is any longer responsible" (p. 54), from a paper, "On the Impact of the Computer on Society" (their note 58).

Added and checked in the PDFs held:

- Weizenbaum 1976: p. 14 (Arendt), pp. 179 and 229 (artificial intelligentsia), p. 255 (reason restored), p. 256 (ethical thought). *Inventing ELIZA* pp. 47, 52, 249, 286-292. Garfinkel 1967, pp. 118-122, 137, 180, 285-287 (OCR). Eisenmann et al. 2024, pp. 2716, 2718, 2724. Agre 1997 chapter p. 155 (scan); Agre, *Computation and Human Experience*, pp. xii, 20, 24. RFC 439. Crevier p. 133 through *Inventing ELIZA* only.

Taken from the literature reviews, unchecked:

- McCarthy, retrospective slides: "The term was chosen to nail the flag to the mast, because I (at least) was disappointed at how few of the papers in Automata Studies dealt with making machines behave intelligently."
- Turing 1950, both quotations: checked against a later reprint, not the *Mind* page images; pages 433-434 to confirm.
- Hodges 2014, printed pp. 163-164 (PDF 203-204), checked: "Like any homosexual man, he was living an imitation game, not in the sense of conscious play-acting, but by being accepted as a person that he was not."
- Weizenbaum 1966: "ELIZA is a program which makes natural language conversation with a computer possible."
- Ciston et al. 2026, p. 47: "At the age of 13, he fled with his parents from Nazi Germany and emigrated to Detroit."

Copeland and Proudfoot (p. 19) say the man-imitates-woman game is "frequently misunderstood" and that Hodges calls it irrelevant as an introduction to the test. So Hodges supports the life-as-imitation-game reading, not the man/woman game's importance.

### Images

- Dartmouth: PDF page 2 of the AI Magazine reprint, which photographs typescript p. 1 (embedded scan is 991x1280). Crop out the magazine page. A Stanford copy, if it has a better scan, may be sharper.
- Weizenbaum: `File:Weizenbaum_1982.jpg`, Commons, public domain, RIT, 692x1017.
- Turing: `File:Alan_Turing_(1951).jpg`, Commons, public domain, Elliott & Fry, 800x1067.

## Risks / Trade-offs

- The retrospective McCarthy quotation explains the term "artificial intelligence", not the aim of AI. Keep them separate.
- Live ELIZA needs about 550 MB of memory and keeps a core busy; test on the talk laptop. There is no recorded fallback in the deck; the recording is in git history.
- Sixteen sections in 30 minutes is tight. Cut the BASIC opening first.
- White scans on a black deck will glare. Try dimming or inverting before altering the scans.
- Licence details are as listed by Commons; scan reuse of Dartmouth and Princeton pages has not been cleared.
