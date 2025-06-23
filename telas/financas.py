# projeto3 (cópia)/interface/telas/financas.py

import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import datetime
import os

class FinancasFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Frame do Resumo Financeiro ---
        summary_frame = ctk.CTkFrame(self)
        summary_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        summary_frame.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(summary_frame, text="Total Receitas", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, pady=(5,0))
        self.receitas_label = ctk.CTkLabel(summary_frame, text="R$ 0,00", font=ctk.CTkFont(size=18), text_color="green")
        self.receitas_label.grid(row=1, column=0, pady=(0,5))

        ctk.CTkLabel(summary_frame, text="Total Despesas", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, pady=(5,0))
        self.despesas_label = ctk.CTkLabel(summary_frame, text="R$ 0,00", font=ctk.CTkFont(size=18), text_color="red")
        self.despesas_label.grid(row=1, column=1, pady=(0,5))

        ctk.CTkLabel(summary_frame, text="Saldo Atual", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, pady=(5,0))
        self.saldo_label = ctk.CTkLabel(summary_frame, text="R$ 0,00", font=ctk.CTkFont(size=20, weight="bold"))
        self.saldo_label.grid(row=1, column=2, pady=(0,5))

        # --- TabView para Lançamentos e Formulário ---
        self.tab_view = ctk.CTkTabview(self, anchor="w")
        self.tab_view.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.tab_lancamentos = self.tab_view.add("Lançamentos")
        self.tab_novo = self.tab_view.add("Adicionar Novo")

        # --- Aba de Lançamentos ---
        self.lancamentos_scroll_frame = ctk.CTkScrollableFrame(self.tab_lancamentos, fg_color="transparent")
        self.lancamentos_scroll_frame.pack(expand=True, fill="both")

        # --- Aba de Adicionar Novo Lançamento (Formulário) ---
        self.form_frame = ctk.CTkFrame(self.tab_novo, fg_color="transparent")
        self.form_frame.pack(expand=True, fill="both", padx=20, pady=10)
        self.form_frame.grid_columnconfigure(1, weight=1)
        self.categorias_map = {}
        self.selected_file_path = None
        self._setup_form()

    def _setup_form(self):
        """Cria os widgets do formulário de novo lançamento."""
        row = 0
        # Tipo de Lançamento
        ctk.CTkLabel(self.form_frame, text="Tipo:").grid(row=row, column=0, padx=5, pady=10, sticky="w")
        self.tipo_var = ctk.StringVar()
        self.tipo_segment_button = ctk.CTkSegmentedButton(self.form_frame, values=["Receita", "Despesa"], 
                                                           command=self.on_tipo_selected, variable=self.tipo_var)
        self.tipo_segment_button.grid(row=row, column=1, padx=5, pady=10, sticky="ew")
        row += 1

        # Categoria
        ctk.CTkLabel(self.form_frame, text="Categoria:").grid(row=row, column=0, padx=5, pady=10, sticky="w")
        self.categoria_combobox = ctk.CTkComboBox(self.form_frame, values=["Selecione um tipo primeiro"], state="disabled")
        self.categoria_combobox.grid(row=row, column=1, padx=5, pady=10, sticky="ew")
        row += 1

        # Descrição
        ctk.CTkLabel(self.form_frame, text="Descrição:").grid(row=row, column=0, padx=5, pady=10, sticky="w")
        self.descricao_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Ex: Compra de feno")
        self.descricao_entry.grid(row=row, column=1, padx=5, pady=10, sticky="ew")
        row += 1

        # Valor
        ctk.CTkLabel(self.form_frame, text="Valor (R$):").grid(row=row, column=0, padx=5, pady=10, sticky="w")
        self.valor_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Ex: 150.75")
        self.valor_entry.grid(row=row, column=1, padx=5, pady=10, sticky="ew")
        row += 1

        # Data
        ctk.CTkLabel(self.form_frame, text="Data:").grid(row=row, column=0, padx=5, pady=10, sticky="w")
        self.data_entry = ctk.CTkEntry(self.form_frame, placeholder_text="AAAA-MM-DD")
        self.data_entry.grid(row=row, column=1, padx=5, pady=10, sticky="ew")
        row += 1

        # Anexo
        ctk.CTkLabel(self.form_frame, text="Anexo:").grid(row=row, column=0, padx=5, pady=10, sticky="w")
        self.anexo_button = ctk.CTkButton(self.form_frame, text="Selecionar arquivo...", command=self.select_file)
        self.anexo_button.grid(row=row, column=1, padx=5, pady=10, sticky="w")
        self.anexo_label = ctk.CTkLabel(self.form_frame, text="Nenhum arquivo.")
        self.anexo_label.grid(row=row, column=1, padx=(180, 5), pady=10, sticky="w")
        row += 1

        # Botão Salvar
        self.save_button = ctk.CTkButton(self.form_frame, text="Salvar Lançamento", command=self.save_lancamento)
        self.save_button.grid(row=row, column=1, padx=5, pady=20, sticky="e")
        row += 1

    def on_show(self):
        """Chamado quando a tela de finanças é exibida."""
        self.load_summary()
        self.load_lancamentos()
        self.tab_view.set("Lançamentos") # Define a aba de Lançamentos como padrão

    def load_summary(self):
        """Busca e exibe o resumo financeiro."""
        resumo = self.controller.api.get_resumo_financeiro(self.controller.token)
        if resumo:
            receitas = resumo.get('total_receitas', 0)
            despesas = resumo.get('total_despesas', 0)
            saldo = resumo.get('saldo', 0)

            self.receitas_label.configure(text=f"R$ {receitas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            self.despesas_label.configure(text=f"R$ {despesas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            self.saldo_label.configure(text=f"R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            
            # Mudar cor do saldo
            if saldo >= 0:
                self.saldo_label.configure(text_color="green")
            else:
                self.saldo_label.configure(text_color="red")
    
    def load_lancamentos(self):
        """Busca e exibe a lista de lançamentos."""
        for widget in self.lancamentos_scroll_frame.winfo_children():
            widget.destroy()

        lancamentos = self.controller.api.listar_lancamentos(self.controller.token)
        if not lancamentos:
            ctk.CTkLabel(self.lancamentos_scroll_frame, text="Nenhum lançamento encontrado.").pack(pady=20)
            return
        
        # Ordena por data, mais recente primeiro
        lancamentos_sorted = sorted(lancamentos, key=lambda x: x.get('data', '1900-01-01'), reverse=True)

        for lanc in lancamentos_sorted:
            self.create_lancamento_card(lanc)

    def create_lancamento_card(self, lancamento):
        """Cria um card para um lançamento na lista."""
        card = ctk.CTkFrame(self.lancamentos_scroll_frame)
        card.pack(fill="x", padx=10, pady=5)
        card.grid_columnconfigure(1, weight=1)

        tipo = lancamento.get('tipo', 'DESPESA')
        valor = float(lancamento.get('valor', 0))
        cor_valor = "green" if tipo == 'RECEITA' else "red"
        sinal = "+" if tipo == 'RECEITA' else "-"
        valor_formatado = f"{sinal} R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        data_str = lancamento.get('data')
        data_formatada = datetime.strptime(data_str, '%Y-%m-%d').strftime('%d/%m/%Y') if data_str else "N/A"

        ctk.CTkLabel(card, text=lancamento.get('descricao', 'Sem descrição'), font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, padx=10, pady=(5,0), sticky="w")
        ctk.CTkLabel(card, text=valor_formatado, text_color=cor_valor, font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=2, padx=10, pady=(5,0), sticky="e")
        
        info_text = f"Data: {data_formatada}  |  Categoria: {lancamento.get('categoria', 'N/A')}"
        ctk.CTkLabel(card, text=info_text, font=ctk.CTkFont(size=12)).grid(row=1, column=0, columnspan=3, padx=10, pady=(0,5), sticky="w")

    def on_tipo_selected(self, tipo_selecionado):
        """Chamado quando o usuário seleciona 'Receita' ou 'Despesa'."""
        tipo_api = "RECEITA" if tipo_selecionado == "Receita" else "DESPESA"
        
        categorias = self.controller.api.get_categorias(self.controller.token, tipo=tipo_api)
        if categorias:
            self.categorias_map = {cat['nome']: cat['id'] for cat in categorias}
            nomes_categorias = list(self.categorias_map.keys())
            self.categoria_combobox.configure(values=nomes_categorias, state="normal")
            self.categoria_combobox.set(nomes_categorias[0])
        else:
            self.categorias_map = {}
            self.categoria_combobox.configure(values=["Nenhuma categoria encontrada"], state="disabled")
            self.categoria_combobox.set("Nenhuma categoria encontrada")

    def select_file(self):
        """Abre o seletor de arquivos para o anexo."""
        file_path = filedialog.askopenfilename()
        if file_path:
            self.selected_file_path = file_path
            self.anexo_label.configure(text=os.path.basename(file_path))
        else:
            self.selected_file_path = None
            self.anexo_label.configure(text="Nenhum arquivo.")

    # Substitua esta função inteira em seu arquivo telas/financas.py

    def save_lancamento(self):
        """Valida e salva o novo lançamento."""
        # --- Validação ---
        tipo = self.tipo_var.get()
        if not tipo:
            messagebox.showerror("Erro de Validação", "Selecione o tipo (Receita ou Despesa).")
            return
            
        descricao = self.descricao_entry.get()
        if not descricao:
            messagebox.showerror("Erro de Validação", "O campo 'Descrição' é obrigatório.")
            return

        valor_str = self.valor_entry.get().replace(",", ".")
        try:
            valor = float(valor_str)
        except (ValueError, TypeError):
            messagebox.showerror("Erro de Validação", "O valor deve ser um número válido.")
            return

        data = self.data_entry.get()
        try:
            datetime.strptime(data, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Erro de Validação", "A data deve estar no formato AAAA-MM-DD.")
            return

        categoria_nome = self.categoria_combobox.get()
        if not categoria_nome or categoria_nome not in self.categorias_map:
            messagebox.showerror("Erro de Validação", "Selecione uma categoria válida.")
            return
        
        # --- Preparação dos Dados ---
        categoria_id = self.categorias_map[categoria_nome]
        
        # --- CORREÇÃO APLICADA AQUI ---
        # Ajustando os nomes das chaves para bater com o backend
        payload = {
            "tipo": "RECEITA" if tipo == "Receita" else "DESPESA",
            "categoria": categoria_id,         # Alterado de "categoria_id" para "categoria"
            "descricao": descricao,
            "valor": f"{valor:.2f}",
            "data_lancamento": data,           # Alterado de "data" para "data_lancamento"
        }
        
        files_to_upload = None
        if self.selected_file_path:
            files_to_upload = {'anexo_upload': open(self.selected_file_path, 'rb')}

        # --- Envio para API ---
        response = self.controller.api.create_lancamento(payload, self.controller.token, files=files_to_upload)

        if files_to_upload:
            files_to_upload['anexo_upload'].close()

        if response and not response.get('error'):
            messagebox.showinfo("Sucesso", "Lançamento salvo com sucesso!")
            self._clear_form()
            self.on_show() # Recarrega resumo e lista
        else:
            error_details = response.get('details', 'Erro desconhecido.')
            # Formata o dicionário de erros para exibição
            if isinstance(error_details, dict):
                formatted_errors = "\n".join([f"- {k.replace('_', ' ').title()}: {', '.join(v)}" for k, v in error_details.items()])
                messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar o lançamento:\n{formatted_errors}")
            else:
                messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar o lançamento:\n{error_details}")
              
    def _clear_form(self):
        """Limpa todos os campos do formulário de novo lançamento."""
        self.tipo_var.set("")
        self.tipo_segment_button.set("") # Limpa a seleção do botão segmentado
        self.categoria_combobox.set("")
        self.categoria_combobox.configure(values=[], state="disabled")
        self.descricao_entry.delete(0, "end")
        self.valor_entry.delete(0, "end")
        self.data_entry.delete(0, "end")
        self.selected_file_path = None
        self.anexo_label.configure(text="Nenhum arquivo.")
            