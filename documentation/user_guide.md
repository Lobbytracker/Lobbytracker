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

An example of the LLM output:
![alt text](<Screenshot from 2026-12-03 11-24-42.png>)


### Moving around

- Type `b` at any prompt to go back to the main menu.
- Type `x` in a list to see the next ten items.
- Press **Ctrl+C** (on Windows **Ctrl+Break**) to cancel a model run that is in progress. Results saved so far are kept.
- Commands that take several ids expect them separated by commas, for example `1, 2, 3`.
- When running a batch processing, choose the wanted files or if you want to run all of them type `all`

### Typical workflow

1. **Check the model** (command 5) and the prompt (command 3).
2. **Try a small run first** (command 4, or command 1 with one document and two concepts). Check that the output looks sensible.
3. **Run a batch** (command 7) when you are satisfied.
4. **Read the F1 scores** (command 8) and **compare runs** (command 9).

### Working with prompts

The prompt is the instruction sent to the language model together with each concept and document. Prompts are stored in the database and shown in a list.

- **Add a prompt (command 2).** A prompt must contain letters and be at least 20 characters long. A prompt that already exists is rejected.
- **Select a prompt (command 3).** Type the prompt's id, for example `25`. It is used for the runs you start during this session.
- **Set the default prompt.** Type the id followed by `D`, for example `25D`. The prompt is selected now and is also stored as the default for future sessions. The default prompt is marked with a check mark in the list.
- If you never select a prompt, the default prompt is used. If there is no default either, the built-in prompt in `src/config.py` is used.
- Prompt ids are not always consecutive. Always read the id from the list.
- Every run stores the exact prompt text it used, so you can see it later in the run lists.

### Running on documents (commands 1, 4 and 7)

- **Command 1** asks for one document id and then for the concept ids. Each concept is sent to the model separately together with the document, and the result is printed as JSON: whether the concept is present, the supporting passage, and whether the author agrees with it (`agreement`).
- **Command 7** asks for document ids (or `all`) and processes every document against all concepts. This can mean hundreds of model calls, so it takes time and uses API quota. Start with a few documents.

If a model call fails, it is retried (two attempts in total). In batch mode, pairs that still failed are rerun automatically up to two more times, and the remaining failures are listed at the end of the run.

### Reading the F1 scores (commands 8 and 9)

F1 scores compare the model's answers with the human-coded golden standard, so the golden standard must be loaded (see [Uploading your data](documentation/uploading-your-data.md)). Command 8 prints:

- true positives, false positives, true negatives, false negatives
- F1 (micro and macro), precision and recall

Example output of command 8:
![alt text](<Screenshot from 2026-12-03 11-19-45.png>)

Command 9 puts the results of several runs side by side, which is the way to compare models or prompts.

Only successful model calls are counted. A run with no successful results has no F1 scores.

An example of command 9 comparing the results of two batch runs with the same input, but different models:

![alt text](<Screenshot from 2026-12-03 13-30-51.png>)