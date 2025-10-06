import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from database import (
    cadastrar_produto,
    listar_produtos,
    registrar_venda,
    listar_vendas_diarias,
    atualizar_preco,
    reabastecer_estoque,
    excluir_produto,
    pesquisar_produto
)
from recibo import gerar_recibo
import webbrowser

# Variável global para armazenar a última venda registrada
ultima_venda = None

# ---------------------------
# Atualiza a tabela de produtos
# ---------------------------
def atualizar_lista(tree, filtro=""):
    for item in tree.get_children():
        tree.delete(item)

    produtos = listar_produtos()
    for p in produtos:
        if filtro.lower() in p[1].lower():
            tree.insert("", "end", values=(p[0], p[1], f"R$ {p[2]:.2f}", p[3]))

# ---------------------------
# Tela Inicial
# ---------------------------
def tela_inicial():
    iniciar_gui()

# ---------------------------
# Função principal da GUI
# ---------------------------
def iniciar_gui():
    global ultima_venda
    root = tk.Tk()
    root.title("PDV Simples ")
    root.configure(bg="white")
    root.geometry("850x700")

    style = ttk.Style(root)
    style.theme_use("default")
    style.configure("Treeview", background="white", foreground="black", fieldbackground="white", rowheight=25)
    style.map("Treeview", background=[("selected", "#c0c0ff")])

    tk.Label(root, text="PDV Simples Software", font=("Arial", 16, "bold"), bg="white", fg="black").pack(pady=10)

    # --- Pesquisa de Produto ---
    frame_pesquisa = tk.Frame(root, bg="white")
    frame_pesquisa.pack(fill="x", padx=10, pady=5)
    tk.Label(frame_pesquisa, text="Pesquisar Produto:", bg="white", fg="black").pack(side="left", padx=5)
    entry_pesquisa = tk.Entry(frame_pesquisa)
    entry_pesquisa.pack(side="left", padx=5)

    def filtrar():
        filtro = entry_pesquisa.get()
        atualizar_lista(tree, filtro)
    tk.Button(frame_pesquisa, text="Buscar", command=filtrar).pack(side="left", padx=5)

    # --- Cadastro de Produto ---
    frame_cadastro = tk.LabelFrame(root, text="Cadastrar Produto", bg="white", fg="black")
    frame_cadastro.pack(fill="x", padx=10, pady=5)

    tk.Label(frame_cadastro, text="Nome:", bg="white", fg="black").grid(row=0, column=0, padx=5, pady=5)
    entry_nome = tk.Entry(frame_cadastro)
    entry_nome.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_cadastro, text="Preço:", bg="white", fg="black").grid(row=0, column=2, padx=5, pady=5)
    entry_preco = tk.Entry(frame_cadastro)
    entry_preco.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_cadastro, text="Estoque:", bg="white", fg="black").grid(row=0, column=4, padx=5, pady=5)
    entry_estoque = tk.Entry(frame_cadastro)
    entry_estoque.grid(row=0, column=5, padx=5, pady=5)

    def salvar_produto():
        try:
            nome = entry_nome.get().strip()
            preco = float(entry_preco.get().replace(",", "."))
            estoque = int(entry_estoque.get())
            if not nome or preco <= 0 or estoque < 0:
                messagebox.showwarning("Atenção", "Preencha todos os campos corretamente!")
                return
            cadastrar_produto(nome, preco, estoque)
            messagebox.showinfo("Sucesso", f"Produto '{nome}' cadastrado!")
            entry_nome.delete(0, tk.END)
            entry_preco.delete(0, tk.END)
            entry_estoque.delete(0, tk.END)
            atualizar_lista(tree)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar produto: {e}")

    tk.Button(frame_cadastro, text="Cadastrar", command=salvar_produto).grid(row=0, column=6, padx=5)

    # --- Atualização / Exclusão de Produto ---
    frame_atualizar = tk.LabelFrame(root, text="Atualizar / Excluir Produto", bg="white", fg="black")
    frame_atualizar.pack(fill="x", padx=10, pady=5)

    tk.Label(frame_atualizar, text="ID Produto:", bg="white", fg="black").grid(row=0, column=0, padx=5, pady=5)
    entry_id_update = tk.Entry(frame_atualizar)
    entry_id_update.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_atualizar, text="Novo Nome:", bg="white", fg="black").grid(row=0, column=2, padx=5, pady=5)
    entry_nome_update = tk.Entry(frame_atualizar)
    entry_nome_update.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_atualizar, text="Novo Preço:", bg="white", fg="black").grid(row=0, column=4, padx=5, pady=5)
    entry_preco_update = tk.Entry(frame_atualizar)
    entry_preco_update.grid(row=0, column=5, padx=5, pady=5)

    def atualizar_produto_gui():
        try:
            produto_id = int(entry_id_update.get())
            novo_nome = entry_nome_update.get().strip()
            novo_preco = float(entry_preco_update.get().replace(",", "."))
            if not novo_nome or novo_preco <= 0:
                messagebox.showwarning("Atenção", "Preencha o nome e o preço corretamente!")
                return
            atualizar_preco(produto_id, novo_nome, novo_preco)
            messagebox.showinfo("Sucesso", "Produto atualizado!")
            entry_id_update.delete(0, tk.END)
            entry_nome_update.delete(0, tk.END)
            entry_preco_update.delete(0, tk.END)
            atualizar_lista(tree)
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao atualizar produto: {e}")

    def excluir_produto_gui():
        try:
            produto_id = int(entry_id_update.get())
            excluir_produto(produto_id)
            messagebox.showinfo("Sucesso", "Produto excluído!")
            entry_id_update.delete(0, tk.END)
            entry_nome_update.delete(0, tk.END)
            entry_preco_update.delete(0, tk.END)
            atualizar_lista(tree)
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao excluir produto: {e}")

    tk.Button(frame_atualizar, text="Atualizar", command=atualizar_produto_gui).grid(row=0, column=6, padx=5)
    tk.Button(frame_atualizar, text="Excluir", command=excluir_produto_gui).grid(row=0, column=7, padx=5)

    # --- Lista de Produtos ---
    frame_lista = tk.LabelFrame(root, text="Produtos Cadastrados", bg="white", fg="black")
    frame_lista.pack(fill="both", expand=True, padx=10, pady=5)

    cols = ("ID", "Nome", "Preço", "Estoque")
    tree = ttk.Treeview(frame_lista, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    # --- Registrar Venda ---
    frame_venda = tk.LabelFrame(root, text="Registrar Venda", bg="white", fg="black")
    frame_venda.pack(fill="x", padx=10, pady=5)

    tk.Label(frame_venda, text="Quantidade:", bg="white", fg="black").grid(row=0, column=0, padx=5, pady=5)
    entry_qtd = tk.Entry(frame_venda)
    entry_qtd.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_venda, text="Valor Recebido (R$):", bg="white", fg="black").grid(row=0, column=2, padx=5, pady=5)
    entry_pago = tk.Entry(frame_venda)
    entry_pago.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_venda, text="Desconto (%):", bg="white", fg="black").grid(row=0, column=4, padx=5, pady=5)
    entry_desconto = tk.Entry(frame_venda)
    entry_desconto.grid(row=0, column=5, padx=5, pady=5)
    entry_desconto.insert(0, "0")

    # ---------- Função Confirmar Venda ----------
    def confirmar_venda():
        global ultima_venda
        try:
            item = tree.selection()
            if not item:
                messagebox.showwarning("Atenção", "Selecione um produto!")
                return

            produto_id, nome, preco_str, estoque = tree.item(item, "values")
            preco = float(preco_str.replace("R$ ", ""))
            qtd = int(entry_qtd.get())
            pago = float(entry_pago.get().replace(",", "."))
            desconto = float(entry_desconto.get())

            if desconto < 0 or desconto > 10:
                messagebox.showwarning("Atenção", "O desconto deve ser entre 0% e 10%!")
                return

            # Registrar venda no banco
            venda, erro = registrar_venda(produto_id, qtd)
            if erro:
                messagebox.showerror("Erro", erro)
                return

            total = venda["total"] * (1 - desconto / 100)
            troco = pago - total
            if troco < 0:
                messagebox.showwarning("Atenção", f"Valor insuficiente! Faltam R$ {abs(troco):.2f}")
                return

            messagebox.showinfo(
                "Venda concluída",
                f"Produto: {venda['nome']}\nQtd: {venda['quantidade']}\n"
                f"Desconto: {desconto}%\nTotal: R$ {total:.2f}\nValor Recebido: R$ {pago:.2f}\nTroco: R$ {troco:.2f}"
            )

            # Montar dicionário completo para o recibo
            ultima_venda = {
                "nome": venda["nome"],
                "quantidade": venda["quantidade"],
                "total": total,
                "desconto": desconto,
                "valor_pago": pago,
                "forma_pagamento": "Dinheiro",  # Pode ser alterado para pegar do GUI
                "descricao": f"Compra de {venda['quantidade']} unidade(s) do produto {venda['nome']}"
            }

            # Limpar entradas
            entry_qtd.delete(0, tk.END)
            entry_pago.delete(0, tk.END)
            entry_desconto.delete(0, tk.END)
            entry_desconto.insert(0, "0")
            atualizar_lista(tree)

        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao registrar venda: {e}")

    tk.Button(frame_venda, text="Confirmar Venda", command=confirmar_venda).grid(row=0, column=6, padx=10)

    # ---------- Botão Gerar Recibo ----------
    def gerar_recibo_manual():
        if ultima_venda:
            arquivo_recibo = gerar_recibo(ultima_venda, salvar_como_pdf=True)
            webbrowser.open(arquivo_recibo)
        else:
            messagebox.showinfo("Recibo", "Nenhuma venda registrada ainda!")

    tk.Button(frame_venda, text="Gerar Recibo", command=gerar_recibo_manual).grid(row=0, column=7, padx=10)

    # --- Reabastecer Estoque ---
    frame_estoque = tk.LabelFrame(root, text="Reabastecer Estoque", bg="white", fg="black")
    frame_estoque.pack(fill="x", padx=10, pady=5)

    tk.Label(frame_estoque, text="Quantidade:", bg="white", fg="black").grid(row=0, column=0, padx=5, pady=5)
    entry_reabastecer = tk.Entry(frame_estoque)
    entry_reabastecer.grid(row=0, column=1, padx=5, pady=5)

    def reabastecer():
        try:
            item = tree.selection()
            if not item:
                messagebox.showwarning("Atenção", "Selecione um produto!")
                return

            produto_id, nome, preco_str, estoque_atual = tree.item(item, "values")
            qtd = int(entry_reabastecer.get())
            if qtd <= 0:
                messagebox.showwarning("Atenção", "Digite uma quantidade válida!")
                return

            reabastecer_estoque(produto_id, qtd)
            messagebox.showinfo("Sucesso", f"Estoque do produto '{nome}' atualizado!")
            entry_reabastecer.delete(0, tk.END)
            atualizar_lista(tree)
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao reabastecer estoque: {e}")

    tk.Button(frame_estoque, text="Reabastecer", command=reabastecer).grid(row=0, column=2, padx=10)

    # --- Relatório Diário de Vendas ---
    def gerar_relatorio():
        vendas = listar_vendas_diarias()
        if not vendas:
            messagebox.showinfo("Relatório", "Nenhuma venda realizada hoje!")
            return

        relatorio = tk.Toplevel(root)
        relatorio.title("Relatório de Vendas")
        relatorio.geometry("500x400")

        cols_rel = ("Produto", "Qtd", "Total")
        tree_rel = ttk.Treeview(relatorio, columns=cols_rel, show="headings")
        for col in cols_rel:
            tree_rel.heading(col, text=col)
            tree_rel.column(col, width=150)
        tree_rel.pack(fill="both", expand=True, padx=5, pady=5)

        total_geral = 0
        for v in vendas:
            tree_rel.insert("", "end", values=(v[1], v[2], f"R$ {v[3]:.2f}"))
            total_geral += v[3]

        tk.Label(relatorio, text=f"Total Geral: R$ {total_geral:.2f}", font=("Arial", 12, "bold")).pack(pady=5)

    tk.Button(root, text="Relatório Diário de Vendas", command=gerar_relatorio, width=35).pack(pady=10)

    # ---------- Botão Voltar ----------
    def voltar():
        root.destroy()
        tela_inicial()  # Chama a função da tela inicial

    tk.Button(root, text="Voltar", command=voltar, width=20).pack(pady=5)
    tk.Button(root, text="Sair", command=root.quit, width=20).pack(pady=5)

    atualizar_lista(tree)
    root.mainloop()
