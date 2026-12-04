from tui.base import TuiComponent
from tui.theme import add_id_column, create_table, highlighted_text, styled_text


class TuiCatalogViews(TuiComponent):  # pylint: disable=abstract-method
    """Render menu and catalog selection tables."""

    def print_instructions(self, selected_model: str):
        """Display the application command menu."""
        instructions = {
            0: "Quit",
            1: "Etsi valitut konseptit tiedostosta",
            2: "Lisää uusi prompti",
            3: "Vaihda promptia",
            4: "Vaihda tekoälymallia",
            5: "Tulosta golden standard tiedostoille",
            6: "Suorita batch-prosessointi",
            7: "Laske F1-arvo halutulle ajolle",
            8: "Vertaile ajojen F1-arvoja",
            9: "Vaihda tekoälypalveluntarjoajaa",
        }

        self.io.output(
            highlighted_text(
                "\nNykyinen tekoälymalli: ",
                selected_model,
                "\n",
            )
        )

        table = create_table("Lobbytracker", simple_box=False)
        add_id_column(table, "Komento")
        table.add_column("Toiminto")

        for key, val in instructions.items():
            table.add_row(str(key), val)

        self.io.output(table)

    def handle_error(self, error):
        """Prints an error message for the given error."""
        self.io.output(str(error))

    def print_available_providers(self, providers: list, selected_provider: str):
        """Prints available AI providers in a table."""
        table = create_table("\nSaatavilla olevat tekoälypalvelut:")
        add_id_column(table, "Numero")
        table.add_column("Palveluntarjoaja")

        for index, provider in enumerate(providers, start=1):
            label = (
                provider + " (käytössä)" if provider == selected_provider else provider
            )
            table.add_row(str(index), label)

        self.io.output(table)

    def print_available_models(self, models: list, selected_model: str):
        """Prints the available models in a table."""
        table = create_table("\nSaatavilla olevat mallit:")
        add_id_column(table, "Mallin ID")
        table.add_column("Mallin nimi")

        for index, model in enumerate(models, start=1):
            if model == selected_model:
                table.add_row(
                    str(index), styled_text(model + " (käytössä)", "table.selected")
                )
            else:
                table.add_row(str(index), model)

        self.io.output(table)

    def format_document_name(self, filename: str):
        """Returns the given filename without the .txt -suffix."""
        name = filename.removesuffix(".txt")
        if "-" in name:
            name = name.split("-", 1)[1]
        return name

    def print_documents(self, documents, start: int = 0):
        """Prints the 10 first documents."""
        table = create_table(f"\nDokumentit {start + 1}-{start + len(documents)}:")
        add_id_column(table, "Dokumentin ID")
        table.add_column("Nimi")

        for document in documents:
            name = self.format_document_name(document["filename"])
            table.add_row(str(document["id"]), name)

        self.io.output(table)

    def print_concepts(self, concepts):
        """Prints all concepts."""
        table = create_table("\nKonseptit:")
        add_id_column(table, "Konseptin ID")
        table.add_column("Konsepti")

        for concept in concepts:
            table.add_row(str(concept["id"]), concept["concept"])

        self.io.output(table)

    def print_golden_standard(self, standards: list):
        """Prints golden standards for given files."""
        table = create_table("\nTiedostojen Golden Standard:")
        add_id_column(table, "Konseptin ID")
        table.add_column("Konsepti")

        for document in standards:
            table.add_section()
            table.add_row(
                "",
                styled_text(
                    f"Document ID: {document[0]['document_id']!s}",
                    "table.document_id",
                ),
            )
            table.add_section()

            for standard in document:
                table.add_row(str(standard["concept_id"]), standard["concept"])

        self.io.output(table)

    def print_prompts(self, prompts, start: int = 0):
        """Prints a page of prompts."""
        table = create_table(f"\nPromptit {start + 1}-{start + len(prompts)}:")
        add_id_column(table, "ID")
        table.add_column("Prompti")
        table.add_column("Oletus", justify="center")

        for prompt in prompts:
            text = prompt["prompt"]
            if len(text) > 80:
                text = text[:77] + "..."
            table.add_row(str(prompt["id"]), text, "✓" if prompt["is_default"] else "")

        self.io.output(table)
