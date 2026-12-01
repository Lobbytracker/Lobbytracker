# User guide

> **Note:** For installation and setup instructions, see the [README](../README.md).

## Glossary

| Term | Meaning |
| --- | --- |
| Document | An imported text file and its metadata. |
| Concept | A predefined argument to search for in a document. |
| Golden standard | Human-coded reference annotations for comparison with model results. |
| Aitta | The external service through which the application calls language models. |
| LiteLLM | An optional OpenAI-compatible endpoint for accessing configured language models. |

## Before you start

You need a running PostgreSQL database, imported data, and either an Aitta API key or a configured LiteLLM endpoint. Start with the [installation instructions](../README.md#installing-the-application). The application currently has a terminal interface.

From the project root, run:

```sh
uv run src/index.py
```

You can also use `make app` if Make is installed.

## Menu commands

Enter a command number at the main menu. Analysis commands use the model displayed above the menu. Use command `10` to change provider and model, or command `5` to change the model.

| Command | Action |
| --- | --- |
| `0` - Quit | Exit the terminal application. |
| `1` - Etsi valitut konseptit tiedostosta | Analyse one selected document using selected concepts. |
| `2` - Lisää uusi prompti | Add a prompt. |
| `3` - Vaihda promptia | Select a prompt. |
| `4` - Aitta prompti | Analyse the first loaded document using up to the first two concepts. |
| `5` - Vaihda tekoälymallia | Change the model for the selected provider. |
| `6` - Tulosta golden standard tiedostoille | View reference concepts for selected documents. |
| `7` - Suorita batch-prosessointi | Run batch analysis. |
| `8` - Laske F1-arvo halutulle ajolle | Calculate F1 for a selected run. |
| `9` - Vertaile ajojen F1-arvoja | Compare evaluation runs. |
| `10` - Vaihda tekoälypalveluntarjoajaa | Change provider and select a model for this session. |

## Interpreting results

Results are displayed as JSON:

| Field | Meaning |
| --- | --- |
| `document_id` | The document's internal database ID  |
| `concept_id` | The concept's internal database ID. |
| `concept` | The concept text. |
| `present` | `true` if the model identifies the concept in the text; otherwise `false`. |
| `passage` | The supporting excerpt returned by the model, or `null` when the concept is absent. |
| `agreement` | `true` if the author endorses the argument, `false` if the author rejects it, or `null` when no stance is given. |

An argument can appear in a passage that rejects it, so `present: true` and `agreement: false` can occur together.
