# interface/telas/saude.py

import customtkinter as ctk
from datetime import datetime
from tkinter import filedialog, messagebox
import os

class SaudeFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Header ---
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(header_frame, text="Histórico de Saúde", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # --- Seletor de Animal ---
        self.animais = []
        self.selected_animal_id = None
        self.animal_selector_label = ctk.CTkLabel(header_frame, text="Selecione o Animal:")
        self.animal_selector_label.pack(side="left", padx=(20, 5))
        self.animal_selector = ctk.CTkComboBox(header_frame, values=["Carregando..."], command=self.on_animal_selected, width=250)
        self.animal_selector.pack(side="left", padx=(0, 10))

        # --- Botão Novo Registro ---
        self.add_record_button = ctk.CTkButton(header_frame, text="+ Novo Registro", command=self.toggle_cadastro_frame)
        self.add_record_button.pack(side="right", padx=(10,0))
        self.add_record_button.configure(state="disabled")

        # --- Frame do Formulário de Cadastro (Inicialmente oculto) ---
        self.cadastro_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        # --- MODIFICAÇÃO APLICADA AQUI ---
        # Label para mostrar o animal selecionado dentro do formulário
        self.animal_registro_label = ctk.CTkLabel(self.cadastro_frame, text="", font=ctk.CTkFont(size=14, weight="bold"))
        self.animal_registro_label.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")
        
        ctk.CTkLabel(self.cadastro_frame, text="Novo Registro de Saúde", font=ctk.CTkFont(size=16, weight="bold")).grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky="w")
        ctk.CTkLabel(self.cadastro_frame, text="Tipo de Atendimento:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.tipo_atendimento_options = ["Vacina", "Consulta", "Exame", "Procedimento", "Prescrição"]
        self.tipo_atendimento_var = ctk.StringVar(value=self.tipo_atendimento_options[0])
        self.tipo_atendimento_combobox = ctk.CTkComboBox(self.cadastro_frame, 
                                                         values=self.tipo_atendimento_options,
                                                         variable=self.tipo_atendimento_var,
                                                         command=self.on_tipo_atendimento_selected,
                                                         width=250)
        self.tipo_atendimento_combobox.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        
        self.dynamic_fields_frame = ctk.CTkScrollableFrame(self.cadastro_frame, fg_color="transparent")
        self.dynamic_fields_frame.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        self.cadastro_frame.grid_rowconfigure(3, weight=1)
        self.cadastro_frame.grid_columnconfigure(1, weight=1)
        
        button_frame = ctk.CTkFrame(self.cadastro_frame, fg_color="transparent")
        button_frame.grid(row=4, column=0, columnspan=2, pady=15, sticky="ew")
        button_frame.grid_columnconfigure((0,1), weight=1)
        ctk.CTkButton(button_frame, text="Salvar Registro", command=self.salvar_registro).grid(row=0, column=0, padx=5, sticky="e")
        ctk.CTkButton(button_frame, text="Cancelar", command=self.hide_cadastro_frame).grid(row=0, column=1, padx=5, sticky="w")

        # --- TabView para os Registros Existentes ---
        self.tab_view = ctk.CTkTabview(self, anchor="w")
        self.tab_view.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        self.tabs = {}
        self.tab_map = {
            "vacinas":     {"display": "Vacinas", "singular": "Vacina"},
            "consultas":   {"display": "Consultas", "singular": "Consulta"},
            "exames":      {"display": "Exames", "singular": "Exame"},
            "procedimentos":{"display": "Procedimentos", "singular": "Procedimento"},
            "prescricoes": {"display": "Prescrições", "singular": "Prescrição"}
        }

        for key, data in self.tab_map.items():
            tab = self.tab_view.add(data["display"])
            scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
            scroll_frame.pack(expand=True, fill="both")
            self.tabs[key] = scroll_frame

        self.cadastro_frame_visible = False
        self.selected_file_path = None

    def on_show(self):
        """Chamado sempre que a tela é exibida."""
        self.check_user_permissions()
        self.load_animais()
        self.hide_cadastro_frame()

    def check_user_permissions(self):
        """Verifica se o usuário tem permissão para adicionar registros."""
        user_profile = self.controller.user_data.get('perfil', '').upper()
        if user_profile == 'VETERINARIO':
            self.add_record_button.configure(state="normal")
        else:
            self.add_record_button.configure(state="disabled")

    def toggle_cadastro_frame(self):
        """Alterna a visibilidade entre o histórico e o formulário de cadastro."""
        if self.cadastro_frame_visible:
            self.hide_cadastro_frame()
        else:
            if not self.selected_animal_id:
                messagebox.showwarning("Seleção Necessária", "Por favor, selecione um animal antes de adicionar um novo registro.")
                return
            self.show_cadastro_frame()

    def show_cadastro_frame(self):
        """Mostra o formulário de cadastro e esconde o histórico."""
        # --- MODIFICAÇÃO APLICADA AQUI ---
        # Atualiza o texto da label com o nome do animal selecionado
        selected_name = self.animal_selector.get()
        self.animal_registro_label.configure(text=f"Adicionando registro para o animal: {selected_name}")

        self.tab_view.grid_forget()
        self.cadastro_frame.grid(row=1, column=0, rowspan=2, padx=20, pady=10, sticky="nsew")
        self.cadastro_frame_visible = True
        self.add_record_button.configure(text="Cancelar Cadastro")
        self.on_tipo_atendimento_selected(self.tipo_atendimento_var.get())

    def hide_cadastro_frame(self):
        """Mostra o histórico e esconde o formulário de cadastro."""
        # Limpa o texto da label ao esconder o formulário
        self.animal_registro_label.configure(text="")
        
        self.cadastro_frame.grid_forget()
        self.tab_view.grid(row=1, column=0, rowspan=2, padx=20, pady=10, sticky="nsew")
        self.cadastro_frame_visible = False
        self.add_record_button.configure(text="+ Novo Registro")
        self.clear_cadastro_fields()

    def clear_cadastro_fields(self):
        """Limpa todos os campos do formulário de cadastro."""
        for widget in self.dynamic_fields_frame.winfo_children():
            widget.destroy()
        self.tipo_atendimento_var.set(self.tipo_atendimento_options[0])
        self.selected_file_path = None

    def load_animais(self):
        """Busca e popula o seletor de animais."""
        self.animais = self.controller.api.listar_animais(self.controller.token)
        nomes_animais = [animal['nome'] for animal in self.animais] if self.animais else ["Nenhum animal encontrado"]
        
        self.animal_selector.configure(values=nomes_animais)
        if self.animais:
            self.animal_selector.set(nomes_animais[0])
            self.on_animal_selected(nomes_animais[0])
        else:
             self.animal_selector.set(nomes_animais[0])
             self.selected_animal_id = None
             self.clear_all_lists()

    def on_animal_selected(self, selected_name):
        """Chamado quando um animal é selecionado."""
        animal = next((a for a in self.animais if a['nome'] == selected_name), None)
        if animal:
            self.selected_animal_id = animal['id']
            self.update_registros_saude()
            if self.cadastro_frame_visible:
                self.hide_cadastro_frame()
        else:
            self.selected_animal_id = None
            self.clear_all_lists()

    def update_registros_saude(self):
        """Busca o histórico consolidado e popula todas as abas."""
        self.clear_all_lists()
        if not self.selected_animal_id:
            return

        historico = self.controller.api.get_historico_saude(self.selected_animal_id, self.controller.token)

        if not historico or historico.get('error'):
            error_msg = historico.get('details', 'Não foi possível carregar o histórico.')
            messagebox.showerror("Erro ao Carregar", f"Falha ao buscar histórico do animal: {error_msg}")
            return
            
        for key, data in self.tab_map.items():
            self._populate_list(self.tabs[key], historico.get(key, []), data["singular"])

    def _populate_list(self, list_frame, items, item_type):
        """Função genérica para popular uma lista de registros."""
        if not items:
            ctk.CTkLabel(list_frame, text=f"Nenhum registro de {item_type.lower()} encontrado.").pack(pady=10)
            return
        
        items_sorted = sorted(items, key=lambda x: x.get('data_ocorrencia', '1900-01-01'), reverse=True)
        
        for item in items_sorted:
            card_frame = ctk.CTkFrame(list_frame, corner_radius=10, fg_color=("gray85", "gray20"))
            card_frame.pack(fill="x", padx=5, pady=5)
            
            vet_nome = item.get('veterinario_responsavel_nome', 'N/A')
            data_formatada = datetime.strptime(item['data_ocorrencia'], '%Y-%m-%d').strftime('%d/%m/%Y')
            
            header_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
            header_frame.pack(fill="x", padx=10, pady=(5,2))
            ctk.CTkLabel(header_frame, text=f"Data: {data_formatada}", font=ctk.CTkFont(weight="bold")).pack(side="left")
            ctk.CTkLabel(header_frame, text=f"Vet. Resp: {vet_nome}", font=ctk.CTkFont(size=12)).pack(side="right")
            
            if item_type == "Vacina":
                info = f"Vacina: {item.get('nome_vacina', 'N/A')} - Dose: {item.get('dose', 'N/A')}"
                if item.get('data_proxima_dose'):
                    prox_dose = datetime.strptime(item['data_proxima_dose'], '%Y-%m-%d').strftime('%d/%m/%Y')
                    info += f"\nPróxima Dose: {prox_dose}"
                ctk.CTkLabel(card_frame, text=info, justify="left").pack(anchor="w", padx=10, pady=5)
            elif item_type == "Consulta":
                info = f"Motivo: {item.get('motivo', 'N/A')}\nDiagnóstico: {item.get('diagnostico', 'N/A')}"
                ctk.CTkLabel(card_frame, text=info, wraplength=450, justify="left").pack(anchor="w", padx=10, pady=5)
            elif item_type == "Exame":
                arquivo = os.path.basename(item.get('arquivo_anexo')) if item.get('arquivo_anexo') else "Nenhum"
                info = f"Exame: {item.get('nome_exame', 'N/A')} (Tipo: {item.get('tipo_exame', 'N/A')})\nResultados: {item.get('resultados', 'N/A')}\nArquivo: {arquivo}"
                ctk.CTkLabel(card_frame, text=info, wraplength=450, justify="left").pack(anchor="w", padx=10, pady=5)
            elif item_type == "Procedimento":
                info = f"Procedimento: {item.get('nome_procedimento', 'N/A')}\nDescrição: {item.get('descricao', 'N/A')}"
                ctk.CTkLabel(card_frame, text=info, wraplength=450, justify="left").pack(anchor="w", padx=10, pady=5)
            elif item_type == "Prescrição":
                info = f"Medicamento: {item.get('medicamento', 'N/A')} - Dosagem: {item.get('dosagem', 'N/A')}\nFrequência: {item.get('frequencia', 'N/A')} - Duração: {item.get('duracao_dias', 'N/A')} dias"
                ctk.CTkLabel(card_frame, text=info, wraplength=450, justify="left").pack(anchor="w", padx=10, pady=5)

            if item.get('observacoes'):
                ctk.CTkLabel(card_frame, text=f"Obs: {item['observacoes']}", font=ctk.CTkFont(slant="italic"), wraplength=450, justify="left").pack(anchor="w", padx=10, pady=(0, 5))

    def clear_all_lists(self):
        """Limpa o conteúdo de todas as abas."""
        for frame in self.tabs.values():
            for widget in frame.winfo_children():
                widget.destroy()

    def on_tipo_atendimento_selected(self, selected_type):
        """Atualiza dinamicamente os campos do formulário."""
        for widget in self.dynamic_fields_frame.winfo_children():
            widget.destroy()
        
        self.dynamic_fields_frame.grid_columnconfigure(1, weight=1)
        row_offset = 0

        ctk.CTkLabel(self.dynamic_fields_frame, text="Data (AAAA-MM-DD):").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
        self.data_entry = ctk.CTkEntry(self.dynamic_fields_frame, placeholder_text="Ex: 2025-06-18")
        self.data_entry.grid(row=row_offset, column=1, padx=5, pady=5, sticky="ew"); row_offset += 1
        
        if selected_type == "Vacina":
            ctk.CTkLabel(self.dynamic_fields_frame, text="Nome da Vacina:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.nome_vacina_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.nome_vacina_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Dose:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.dose_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.dose_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Próxima Dose (Opcional):").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.data_proxima_dose_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.data_proxima_dose_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
        elif selected_type == "Consulta":
            ctk.CTkLabel(self.dynamic_fields_frame, text="Motivo:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.motivo_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.motivo_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Diagnóstico:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.diagnostico_textbox = ctk.CTkTextbox(self.dynamic_fields_frame, height=80); self.diagnostico_textbox.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Tratamento Indicado:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.tratamento_textbox = ctk.CTkTextbox(self.dynamic_fields_frame, height=80); self.tratamento_textbox.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
        elif selected_type == "Exame":
            ctk.CTkLabel(self.dynamic_fields_frame, text="Nome do Exame:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.nome_exame_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.nome_exame_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Tipo do Exame:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.tipo_exame_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.tipo_exame_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Resultados:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.resultados_textbox = ctk.CTkTextbox(self.dynamic_fields_frame, height=80); self.resultados_textbox.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Anexo (Opcional):").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.filepath_label = ctk.CTkLabel(self.dynamic_fields_frame, text="Nenhum arquivo.")
            self.filepath_label.grid(row=row_offset, column=1, padx=5, pady=5, sticky="w")
            ctk.CTkButton(self.dynamic_fields_frame, text="Selecionar Arquivo", command=self.select_file).grid(row=row_offset, column=1, padx=5, pady=5, sticky="e"); row_offset += 1
        elif selected_type == "Procedimento":
            ctk.CTkLabel(self.dynamic_fields_frame, text="Nome do Procedimento:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.nome_procedimento_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.nome_procedimento_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Descrição:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.descricao_procedimento_textbox = ctk.CTkTextbox(self.dynamic_fields_frame, height=100); self.descricao_procedimento_textbox.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
        elif selected_type == "Prescrição":
            ctk.CTkLabel(self.dynamic_fields_frame, text="Medicamento:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.medicamento_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.medicamento_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Dosagem:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.dosagem_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.dosagem_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Frequência:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.frequencia_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.frequencia_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
            ctk.CTkLabel(self.dynamic_fields_frame, text="Duração (dias):").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
            self.duracao_entry = ctk.CTkEntry(self.dynamic_fields_frame); self.duracao_entry.grid(row=row_offset, column=1, sticky="ew"); row_offset += 1
        
        ctk.CTkLabel(self.dynamic_fields_frame, text="Observações Gerais:").grid(row=row_offset, column=0, padx=5, pady=5, sticky="w")
        self.observacoes_gerais_textbox = ctk.CTkTextbox(self.dynamic_fields_frame, height=50)
        self.observacoes_gerais_textbox.grid(row=row_offset, column=1, padx=5, pady=5, sticky="ew"); row_offset += 1

    def select_file(self):
        """Abre a caixa de diálogo para selecionar um arquivo."""
        file_path = filedialog.askopenfilename()
        if file_path:
            self.selected_file_path = file_path
            self.filepath_label.configure(text=os.path.basename(file_path))
        else:
            self.selected_file_path = None
            self.filepath_label.configure(text="Nenhum arquivo.")

    def salvar_registro(self):
        """Coleta os dados do formulário, monta o payload e envia para o backend."""
        if not self.selected_animal_id:
            messagebox.showerror("Erro", "Nenhum animal selecionado.")
            return

        tipo_atendimento = self.tipo_atendimento_var.get()
        data_ocorrencia = self.data_entry.get()
        if not data_ocorrencia:
            messagebox.showerror("Erro de Validação", "O campo 'Data' é obrigatório.")
            return
        try:
            datetime.strptime(data_ocorrencia, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Erro de Formato", "A data deve estar no formato AAAA-MM-DD.")
            return

        # --- CORREÇÃO APLICADA AQUI ---
        # O backend espera a chave 'animal_id', e não 'animal'.
        payload = {
            "animal_id": self.selected_animal_id,
            "data_ocorrencia": data_ocorrencia,
            "observacoes": self.observacoes_gerais_textbox.get("1.0", "end-1c").strip()
        }
        
        endpoint = ""
        files_to_upload = None
        
        try:
            tipo_api_map = {
                "Vacina": "vacinas",
                "Consulta": "consultas",
                "Exame": "exames",
                "Procedimento": "procedimentos",
                "Prescrição": "prescricoes"
            }
            tipo_selecionado = self.tipo_atendimento_var.get()
            endpoint = f"/saude/{tipo_api_map[tipo_selecionado]}/"

            if tipo_selecionado == "Vacina":
                data_prox = self.data_proxima_dose_entry.get()
                payload.update({
                    "nome_vacina": self.nome_vacina_entry.get(), "dose": self.dose_entry.get(),
                    "data_proxima_dose": data_prox if data_prox else None
                })
                if not payload["nome_vacina"]: raise ValueError("Nome da Vacina é obrigatório.")

            elif tipo_selecionado == "Consulta":
                payload.update({
                    "motivo": self.motivo_entry.get(), "diagnostico": self.diagnostico_textbox.get("1.0", "end-1c").strip(),
                    "tratamento_indicado": self.tratamento_textbox.get("1.0", "end-1c").strip()
                })
                if not payload["motivo"]: raise ValueError("Motivo da consulta é obrigatório.")

            elif tipo_selecionado == "Exame":
                payload.update({
                    "nome_exame": str(self.nome_exame_entry.get()),
                    "tipo_exame": str(self.tipo_exame_entry.get()),
                    "resultados": str(self.resultados_textbox.get("1.0", "end-1c").strip()),
                })
                if not payload["nome_exame"] or not payload["tipo_exame"]: raise ValueError("Nome e Tipo do Exame são obrigatórios.")
                
                if self.selected_file_path:
                    files_to_upload = {'arquivo_anexo': (os.path.basename(self.selected_file_path), open(self.selected_file_path, 'rb'))}
                    # --- CORREÇÃO APLICADA AQUI TAMBÉM ---
                    # Garante que a chave correta ('animal_id') seja convertida para string
                    payload['animal_id'] = str(payload['animal_id'])

            elif tipo_selecionado == "Procedimento":
                payload.update({
                    "nome_procedimento": self.nome_procedimento_entry.get(),
                    "descricao": self.descricao_procedimento_textbox.get("1.0", "end-1c").strip()
                })
                if not payload["nome_procedimento"]: raise ValueError("Nome do Procedimento é obrigatório.")

            elif tipo_selecionado == "Prescrição":
                duracao = self.duracao_entry.get()
                payload.update({
                    "medicamento": self.medicamento_entry.get(), "dosagem": self.dosagem_entry.get(),
                    "frequencia": self.frequencia_entry.get(), "duracao_dias": int(duracao) if duracao and duracao.isdigit() else None
                })
                if not payload["medicamento"]: raise ValueError("Medicamento é obrigatório.")

        except ValueError as e:
            messagebox.showerror("Erro de Validação", str(e))
            return
            
        response = self.controller.api.create_saude_record(endpoint, payload, self.controller.token, files=files_to_upload)
        
        if files_to_upload:
            files_to_upload['arquivo_anexo'][1].close()

        if response and not response.get('error'):
            messagebox.showinfo("Sucesso", f"{tipo_atendimento} registrada com sucesso!")
            self.hide_cadastro_frame()
            self.update_registros_saude()
        else:
            error_details = response.get('details', 'Erro desconhecido.')
            if isinstance(error_details, dict):
                # Extrai a mensagem de erro específica para 'animal_id' se existir
                if 'animal_id' in error_details:
                     error_msg = f"Animal Id: {', '.join(error_details['animal_id'])}"
                else:
                    error_msg = "\n".join([f"- {k.replace('_', ' ').title()}: {', '.join(v)}" for k, v in error_details.items()])
                
                messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar:\n{error_msg}")
            else:
                messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar: {error_details}")