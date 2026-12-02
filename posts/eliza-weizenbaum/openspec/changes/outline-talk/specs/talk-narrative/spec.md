# Spec Delta

## Purpose

Defines what the audience of the 30-minute talk sees, in what order, and how its claims and images are sourced.

## ADDED Requirements

### Requirement: Order
The talk SHALL run: title, Overview, Dartmouth, imitation game, Passing, Turing's life, CAPTCHA, Weizenbaum, ELIZA, demo, ELIZA as a form of Turing's test, the chatbot question, ELIZA's name, the ELIZA effect, the ELIZA effect as accomplishment, Wizard of Oz, the con man, after ELIZA (Mavis Beacon, Colby and PARRY, Woebot), from builder to critic, judgement and calculation, the artificial intelligentsia, critical technical practice, the ELIZA effect now, how to build, Next Steps. The BASIC opening SHALL follow the title.

#### Scenario: Stepping through
- **WHEN** the speaker steps from the title to the end
- **THEN** the sections appear in this order, with only Resources after Next Steps

### Requirement: Length
The talk SHALL fit 30 minutes including demos.

#### Scenario: Timed rehearsal
- **WHEN** the speaker rehearses from title to Next Steps
- **THEN** the run takes no more than 30 minutes

### Requirement: Conversational interface
The talk SHALL argue that ELIZA aimed to change the interface with the machine to conversational interaction.

#### Scenario: Framing and return
- **WHEN** Overview and the ELIZA aims section are shown
- **THEN** both state this aim, the latter in Weizenbaum's words

### Requirement: Key theme
The talk SHALL develop trust, passing and the credibility of AI as its key theme.

#### Scenario: Theme carried through
- **WHEN** the talk moves through the imitation game, ELIZA and Next Steps
- **THEN** each relates its material to trust, passing or credibility

### Requirement: Original pages
Dartmouth SHALL be shown as an image of the original typescript page.

#### Scenario: Reading Dartmouth from the room
- **WHEN** the Dartmouth slide is shown fullscreen
- **THEN** the conjecture and the sentence on making machines use language are legible in the scan

### Requirement: Chatbot qualification
The talk SHALL present "world's first chatbot" as a common description, then qualify it.

#### Scenario: Qualification
- **WHEN** the description is shown
- **THEN** the talk says ELIZA running DOCTOR was a platform that ran scripts, of which DOCTOR, a psychiatric interview, is one

### Requirement: Verified sources
Every quotation SHALL be checked against its source and cited with a printed page where one exists; unchecked claims SHALL be marked.

#### Scenario: Unchecked quotation
- **WHEN** a quotation has not been checked
- **THEN** it is marked unchecked and is not presented as verified

### Requirement: Open portraits
Portraits SHALL be public domain or openly licensed and credited.

#### Scenario: Portrait credit
- **WHEN** a portrait is used
- **THEN** its author, licence and source appear on the slide or in Resources
