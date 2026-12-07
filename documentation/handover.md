# Lobbytracker project handover

This document is a starting point for transferring Lobbytracker to a new development team.

## Project overview

Lobbytracker is a Python research prototype for exploring how well language models can identify concepts and author agreement in Finnish policy documents. The interface is a terminal application.

See [architecture](architecture/architecture.md) for more information about the application structure, main technologies, and database.

### Current features

* **Choose an AI model** through CSC Aitta or a LiteLLM-compatible provider.
* **Select documents and concepts** from the data loaded into the app.
* **Run analysis** on one or more documents, including batch analysis across document–concept pairs.
* **Get a result for each pair:** whether the concept appears, a supporting passage from the document, and whether the author agrees with that argument.
* **Review saved runs and model outputs** in the terminal interface.
* **Evaluate results** against human-coded reference data using F1 scores for concept detection.

## **TODO:** Development and Implementation Details
- *Focus asioissa joiden ymmärtäminen auttaa jatkokehitystä*
- *Miksi tehtiin jokin asia tavalla x*

## Getting started and operating the project

Use the [system setup guide](deploy-instructions.md) for prerequisites, configuration, database setup, data import, commands, tests, and troubleshooting.

Use the [user guide](user_guide.md) for the application menu and research workflow.

Additional setup reference: [Local Ollama and LiteLLM setup](local_llm_setup.md)

## **TODO:** Current state and known issues
*Tähän voi kirjoittaa esim jotain tällaista*
- Mitä jäi kesken
    - Esim. Toiminnallisuus puuttuu kokonaan
    - Esim. Toiminnallisuus on toteutettu, mutta sitä ei ole testattu
    - Esim. Toiminnallisuus toimii normaalitapauksessa, mutta reunatapauksia ei käsitellä
- Mikä on valmista
    - Esim. X asia on kokonaan valmis ja ei vaadi muutoksia
- Miksi jotain ei tehty

## **TODO:** Future development

### New features
* Pause an evaluation run and resume it later.
* Generate confusion matrices and confidence intervals for concept-detection results.
* Let users add their own data. The current gold-standard dataset is not sufficient for this feature or for production use.

### **TODO:** Tips
