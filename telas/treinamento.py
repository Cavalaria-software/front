# projeto (cópia)/interface/telas/treinamento.py

import customtkinter as ctk

class TreinamentoFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.animais = []
        self.selected_animal_id = None

        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(header_frame, text="Registro de Treinamento", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Seletor de Animal
        self.animal_selector = ctk.CTkComboBox(header_frame, values=["Carregando..."], command=self.on_animal_selected)
        self.animal_selector.pack(side="right")
        ctk.CTkLabel(header_frame, text="Selecione o Animal:").pack(side="right", padx=10)

        # TabView para Histórico e Novo Registro
        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.tab_view.add("Histórico de Treinos")
        self.tab_view.add("Registrar Novo Treino")

        # Aba Histórico
        self.historico_list = ctk.CTkScrollableFrame(self.tab_view.tab("Histórico de Treinos"), fg_color="transparent")
        self.historico_list.pack(expand=True, fill="both")
        
        # Aba Novo Registro
        self.form_frame = ctk.CTkFrame(self.tab_view.tab("Registrar Novo Treino"), fg_color="transparent")
        self.form_frame.pack(expand=True, fill="both", padx=20, pady=10)
        self.form_frame.grid_columnconfigure(1, weight=1)
        
        form_fields = {
            "data_sessao": "Data (AAAA-MM-DD)",
            "tipo_exercicio": "Tipo de Treino/Exercício",
            "duracao_minutos": "Duração (minutos)",
            "desempenho": "Desempenho (1-5)",
            "observacoes_treinador": "Observações"
        }
        
        self.form_entries = {}
        for i, (key, text) in enumerate(form_fields.items()):
            label = ctk.CTkLabel(self.form_frame, text=text)
            label.grid(row=i, column=0, padx=10, pady=10, sticky="w")
            entry = ctk.CTkEntry(self.form_frame)
            entry.grid(row=i, column=1, padx=10, pady=10, sticky="ew")
            self.form_entries[key] = entry

        save_button = ctk.CTkButton(self.form_frame, text="Salvar Treino", command=self.save_treino)
        save_button.grid(row=len(form_fields), column=0, columnspan=2, pady=20)
        
        self.form_status_label = ctk.CTkLabel(self.form_frame, text="")
        self.form_status_label.grid(row=len(form_fields) + 1, column=0, columnspan=2)

    def on_show(self):
        self.load_animais()

    def load_animais(self):
        """Busca animais da API para popular o seletor."""
        self.animais = self.controller.api.listar_animais(self.controller.token)
        nomes_animais = [animal['nome'] for animal in self.animais] if self.animais else []
        
        if not nomes_animais:
            nomes_animais = ["Nenhum animal cadastrado"]
            self.animal_selector.set(nomes_animais[0])
            self.on_animal_selected(nomes_animais[0])
        else:
            self.animal_selector.configure(values=nomes_animais)
            self.animal_selector.set(nomes_animais[0])
            self.on_animal_selected(nomes_animais[0])

    def on_animal_selected(self, selected_name):
        """Atualiza o ID do animal selecionado e recarrega o histórico."""
        animal_selecionado = next((animal for animal in self.animais if animal['nome'] == selected_name), None)
        if animal_selecionado:
            self.selected_animal_id = animal_selecionado['id']
            self.update_historico_treinos()
        else:
            self.selected_animal_id = None
            self.clear_historico()
            ctk.CTkLabel(self.historico_list, text="Selecione um animal para ver o histórico.").pack()

    def clear_historico(self):
        for widget in self.historico_list.winfo_children():
            widget.destroy()

    def update_historico_treinos(self):
        """Busca e exibe o histórico de treinos do animal selecionado."""
        self.clear_historico()
        if not self.selected_animal_id:
            return
        
        treinos = self.controller.api.listar_sessoes_por_animal(self.selected_animal_id, self.controller.token)
        if treinos:
            for treino in sorted(treinos, key=lambda x: x['data_sessao'], reverse=True):
                card = ctk.CTkFrame(self.historico_list, corner_radius=5, border_width=1)
                card.pack(fill="x", pady=5, padx=5)
                
                header_text = f"Data: {treino['data_sessao']} | Tipo: {treino['tipo_exercicio']} | Duração: {treino.get('duracao_minutos', 'N/A')} min"
                ctk.CTkLabel(card, text=header_text, font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5,0))
                
                obs_text = f"Observações: {treino.get('observacoes_treinador', 'N/A')}"
                ctk.CTkLabel(card, text=obs_text, wraplength=600, justify="left").pack(anchor="w", padx=10, pady=(0,5))
        else:
            ctk.CTkLabel(self.historico_list, text="Nenhum treino registrado para este animal.").pack()

    def save_treino(self):
        """Coleta os dados do formulário e envia para a API."""
        if not self.selected_animal_id:
            self.form_status_label.configure(text="Erro: Nenhum animal selecionado.", text_color="red")
            return
            
        treino_data = {key: entry.get() for key, entry in self.form_entries.items()}
        treino_data['animal'] = self.selected_animal_id

        if not all(treino_data.values()):
            self.form_status_label.configure(text="Todos os campos são obrigatórios.", text_color="red")
            return

        response = self.controller.api.criar_sessao_treino(treino_data, self.controller.token)
        if response and response.status_code == 201:
            self.form_status_label.configure(text="Treino registrado com sucesso!", text_color="green")
            for entry in self.form_entries.values():
                entry.delete(0, 'end')
            self.update_historico_treinos()
            self.tab_view.set("Histórico de Treinos")
        else:
            error_msg = response.text if response else "Erro de conexão"
            self.form_status_label.configure(text=f"Erro ao registrar treino: {error_msg}", text_color="red")