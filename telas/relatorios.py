# projeto (cópia)/interface/telas/relatorios.py

import customtkinter as ctk
import datetime
from tkinter import filedialog
import os

class RelatoriosFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.animais = []
        self.selected_animal_id = None

        # Título
        ctk.CTkLabel(self, text="Geração de Relatórios", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        # Frame de opções
        options_frame = ctk.CTkFrame(self)
        options_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        options_frame.grid_columnconfigure(1, weight=1)

        # Seletor de Animal
        ctk.CTkLabel(options_frame, text="Animal:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.animal_selector = ctk.CTkComboBox(options_frame, values=["Carregando..."], command=self.on_animal_selected)
        self.animal_selector.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        # Seletor de Mês/Ano
        now = datetime.datetime.now()
        ctk.CTkLabel(options_frame, text="Mês:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.mes_selector = ctk.CTkComboBox(options_frame, values=[str(i) for i in range(1, 13)])
        self.mes_selector.set(str(now.month))
        self.mes_selector.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(options_frame, text="Ano:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.ano_selector = ctk.CTkComboBox(options_frame, values=[str(i) for i in range(now.year - 5, now.year + 2)])
        self.ano_selector.set(str(now.year))
        self.ano_selector.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # Botão Gerar
        ctk.CTkButton(options_frame, text="Gerar Relatório PDF", command=self.gerar_relatorio).grid(row=3, column=0, columnspan=2, pady=20)
        
        self.status_label = ctk.CTkLabel(options_frame, text="")
        self.status_label.grid(row=4, column=0, columnspan=2)

    def on_show(self):
        self.load_animais()

    def load_animais(self):
        """Busca a lista de animais para popular o seletor."""
        # CORREÇÃO: Usa o método correto da API
        self.animais = self.controller.api.listar_animais(self.controller.token)
        nomes_animais = [animal['nome'] for animal in self.animais] if self.animais else []
        
        if not nomes_animais:
            nomes_animais = ["Nenhum animal encontrado"]
        
        self.animal_selector.configure(values=nomes_animais)
        self.animal_selector.set(nomes_animais[0])
        self.on_animal_selected(nomes_animais[0])

    def on_animal_selected(self, selected_name):
        """Atualiza o ID do animal selecionado."""
        animal_selecionado = next((animal for animal in self.animais if animal['nome'] == selected_name), None)
        if animal_selecionado:
            self.selected_animal_id = animal_selecionado['id']
        else:
            self.selected_animal_id = None

    def gerar_relatorio(self):
        """Chama a API para gerar o PDF e solicita ao usuário onde salvar."""
        if not self.selected_animal_id:
            self.status_label.configure(text="Por favor, selecione um animal.", text_color="orange")
            return
            
        ano = self.ano_selector.get()
        mes = self.mes_selector.get()
        
        self.status_label.configure(text="Gerando relatório...", text_color="gray")
        self.update_idletasks()
        
        pdf_content = self.controller.api.gerar_relatorio_pdf(
            animal_id=self.selected_animal_id,
            ano=ano,
            mes=mes,
            token=self.controller.token
        )
        
        if pdf_content:
            animal_nome = self.animal_selector.get().replace(" ", "_")
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Relatorio_{animal_nome}_{mes}_{ano}.pdf",
                title="Salvar Relatório"
            )
            if file_path:
                try:
                    with open(file_path, "wb") as f:
                        f.write(pdf_content)
                    self.status_label.configure(text=f"Relatório salvo em:\n{file_path}", text_color="green", wraplength=400)
                except Exception as e:
                    self.status_label.configure(text=f"Erro ao salvar arquivo: {e}", text_color="red")
        else:
            self.status_label.configure(text="Falha ao gerar o relatório. Verifique se há dados para o período.", text_color="red")