# Lobbytracker

## Description
Lobbytracker is a tool for analyzing legal and policy documents with LLMs. The goal of this project is to find out how well LLMs can analyze Finnish language policy documents and find stances in them. This tool is made mainly for political and social scientists to streamline their research. Reliable stance data can then be aggregated into networks of organisations' policy positions.

Other similar tools have been developed for other languages (for e.g. German & English), but this is the first one in Finnish. The project is developed as a university course project for a researcher at the University of Helsinki.


## Features
- **Choosing a Model:** pick an LLM from a list of available models
- **Document selection:** analyse one or several documents
- **Concept-based coding:** the LLM receives a list of concepts (the stances a human
  coder looks for) and decides for each one whether the document mentions it
- **Stance detection:** for each concept found, the output states whether the document supports or opposes it
- **Output inspection:** view the LLM's output for each document and concept
- **Batch processing:** run all document-concept pairs in one go
- **Evaluation:** compute F1 scores for concept and stance detection against the
  human researchers' labels

## Installation

First navigate to the command line interface.

**1.** Clone the project
```
$ git clone git@github.com:Lobbytracker/Lobbytracker.git
```

**2.** Configure the local .env file
```
cp .env.example .env
```
Then edit `.env`:

| Variable | Description |
|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Database name and credentials |
| `AITTA_API_KEY` | API key for Aitta |
| `LITELLM_BASE_URL` | LiteLLM OpenAI-compatible API URL (default: `http://localhost:4000/v1`) |
| `LITELLM_DOCKER_BASE_URL` | LiteLLM URL used by the Docker container (default: `http://host.docker.internal:4000/v1`) |
| `LITELLM_API_KEY` | LiteLLM API key, if authentication is enabled |

The application uses CSC's [Aitta](https://aitta.csc.fi/public) interface by default. You only need `AITTA_API_KEY` when using Aitta. Choose command `10` in the menu to switch providers and select a model. For LiteLLM, configure its OpenAI-compatible API URL and key above. Use `LITELLM_BASE_URL=http://localhost:4000/v1` when running the app directly on the host. Docker uses `LITELLM_DOCKER_BASE_URL=http://host.docker.internal:4000/v1` to reach LiteLLM on the host or in a separate Compose project.

**3.** Install ```make``` utility
```
sudo apt install make
``` 

**4.** Start the application

* Start the Docker container
```
make start
```
* Start the application
```
make app
```

**5.** For further instructions on how to use the app and upload your data there, please read the documentation.

## Documentation

- [Architecture](documentation/architecture/architecture.md): project structure, technologies, and database.
- [User guide](documentation/user_guide.md): terminology, starting the application, menu commands, and interpreting results.
- [Deploy instructions](documentation/deploy-instructions): detailed project setup
- [Local Ollama and LiteLLM setup](documentation/local_llm_setup.md): run a local model through LiteLLM and Lobbytracker.

## Links
[Backlog](https://github.com/orgs/Lobbytracker/projects/1)  
[Definition of Done](documentation/dod.md)



