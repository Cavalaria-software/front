import customtkinter as ctk
from tkinter import filedialog

class CadastroAnimalFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Título
        title_label = ctk.CTkLabel(self, text="Gestão de Animais", font=ctk.CTkFont(size=18, weight="bold"))
        title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="w")

        # Frame do Formulário
        form_frame = ctk.CTkFrame(self)
        form_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        form_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form_frame, text="Cadastrar Novo Animal", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, pady=(10, 20))

        self.fields_map = {
            "Nome": "nome",
            "Data Nascimento (AAAA-MM-DD)": "data_nascimento",
            "Raça": "raca",
            "Pelagem": "pelagem",
            "Sexo (MACHO/FEMEA)": "sexo",
            "Categoria": "categoria",
            "Finalidade": "finalidade"
        }

        self.entries = {}
        for i, (label_text, field_name) in enumerate(self.fields_map.items()):
            label = ctk.CTkLabel(form_frame, text=label_text)
            label.grid(row=i + 1, column=0, padx=10, pady=5, sticky="w")
            entry = ctk.CTkEntry(form_frame)
            entry.grid(row=i + 1, column=1, padx=10, pady=5, sticky="ew")
            self.entries[field_name] = entry # Uses the API field name as key

        # Seletor de Imagem
        self.image_path_label = ctk.CTkLabel(form_frame, text="Nenhuma imagem selecionada.")
        self.image_path_label.grid(row=len(self.fields_map) + 1, column=1, padx=10, pady=5, sticky="w")
        ctk.CTkButton(form_frame, text="Selecionar Imagem", command=self.select_image).grid(row=len(self.fields_map) + 1, column=0, padx=10, pady=10)
        self.image_path = None

        # Botão Salvar
        ctk.CTkButton(form_frame, text="Salvar Animal", command=self.save_animal).grid(row=len(self.fields_map) + 2, column=0, columnspan=2, pady=20)
        self.status_label = ctk.CTkLabel(form_frame, text="")
        self.status_label.grid(row=len(self.fields_map) + 3, column=0, columnspan=2)

        # Frame da Lista de Animais
        list_frame = ctk.CTkFrame(self)
        list_frame.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        list_frame.grid_rowconfigure(1, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(list_frame, text="Animais Cadastrados", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, pady=(10, 5))

        self.scrollable_list = ctk.CTkScrollableFrame(list_frame, fg_color="transparent")
        self.scrollable_list.grid(row=1, column=0, sticky="nsew")

    def on_show(self):
        self.update_animal_list()

    def select_image(self):
        self.image_path = filedialog.askopenfilename(
            title="Selecione uma imagem",
            filetypes=(("Arquivos de Imagem", "*.jpg *.jpeg *.png"), ("Todos os arquivos", "*.*"))
        )
        if self.image_path:
            filename = self.image_path.split('/')[-1]
            self.image_path_label.configure(text=filename)
        else:
            self.image_path_label.configure(text="Nenhuma imagem selecionada.")

    def save_animal(self):
        animal_data = {
            api_key: self.entries[api_key].get() for label_text, api_key in self.fields_map.items()
        }
        
        # --- CORREÇÃO: Strip spaces from data_nascimento and print for debugging ---
        if "data_nascimento" in animal_data:
            animal_data["data_nascimento"] = animal_data["data_nascimento"].strip()
            print(f"DEBUG: Valor de data_nascimento sendo enviado: '{animal_data['data_nascimento']}'")
            print(f"DEBUG: Tipo de data_nascimento: {type(animal_data['data_nascimento'])}")


        animal_data["sexo"] = animal_data["sexo"].upper()
        animal_data["status"] = "ATIVO"

        if not all([animal_data["nome"], animal_data["data_nascimento"], animal_data["raca"]]):
            self.status_label.configure(text="Nome, Data de Nascimento e Raça são obrigatórios.", text_color="red")
            return

        token = self.controller.token
        response_data = None

        try:
            if self.image_path:
                with open(self.image_path, 'rb') as image_file:
                    files = {'imagem': (self.image_path.split('/')[-1], image_file, 'image/jpeg')}
                    response_data = self.controller.api.cadastrar_animal(animal_data, files, token)
            else:
                response_data = self.controller.api.cadastrar_animal(animal_data, {}, token)

        except FileNotFoundError:
            self.status_label.configure(text=f"Erro: A imagem não foi encontrada.", text_color="red")
            return
        except Exception as e:
            self.status_label.configure(text=f"Ocorreu um erro: {e}", text_color="red")
            return

        if response_data and 'error' not in response_data:
            self.status_label.configure(text="Animal salvo com sucesso!", text_color="green")
            for entry in self.entries.values():
                entry.delete(0, 'end')
            self.image_path_label.configure(text="Nenhuma imagem selecionada.")
            self.image_path = None
            self.update_animal_list()
        else:
            error_message = "Erro desconhecido ao salvar."
            if response_data and 'details' in response_data:
                details = response_data['details']
                if isinstance(details, dict):
                    errors = [f"{field.replace('_', ' ').title()}: {', '.join(msg)}" for field, msg in details.items()]
                    error_message = "\n".join(errors)
                else:
                    error_message = str(details)
            self.status_label.configure(text=f"Erro ao salvar:\n{error_message}", text_color="red", wraplength=350)

    def update_animal_list(self):
        for widget in self.scrollable_list.winfo_children():
            widget.destroy()

        token = self.controller.token
        animais = self.controller.api.listar_animais(token)

        if animais:
            for animal in animais:
                animal_text = f"{animal['nome']} - Raça: {animal['raca']} ({animal['sexo']})"
                label = ctk.CTkLabel(self.scrollable_list, text=animal_text)
                label.pack(fill="x", padx=10, pady=5, anchor="w")
        else:
            label = ctk.CTkLabel(self.scrollable_list, text="Nenhum animal encontrado ou erro ao buscar.")
            label.pack(fill="x", padx=10, pady=5)