import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
from pathlib import Path

def selecionar_arquivo():
    extensao = combo_extensao.get()
    if extensao == "Excel (.xlsx)":
        tipos = [("Arquivos Excel", "*.xlsx")]
    else:
        tipos = [("Arquivos CSV", "*.csv")]
        
    arquivo = filedialog.askopenfilename(title="Selecione o arquivo de origem", filetypes=tipos)
    if arquivo:
        entry_origem.delete(0, tk.END)
        entry_origem.insert(0, arquivo)
        
        # Sugere automaticamente o mesmo nome e pasta para facilitar
        path_arq = Path(arquivo)
        entry_nome.delete(0, tk.END)
        entry_nome.insert(0, path_arq.stem)
        if not entry_destino.get():
            entry_destino.insert(0, str(path_arq.parent))

def selecionar_destino():
    pasta = filedialog.askdirectory(title="Selecione a pasta de destino")
    if pasta:
        entry_destino.delete(0, tk.END)
        entry_destino.insert(0, pasta)

def converter_dados():
    arq_origem = entry_origem.get()
    pasta_dest = entry_destino.get()
    novo_nome = entry_nome.get().strip()
    extensao = combo_extensao.get()
    
    if not arq_origem or not pasta_dest or not novo_nome:
        messagebox.showwarning("Campos vazios", "Por favor, preencha todos os campos antes de continuar.")
        return
        
    caminho_saida = Path(pasta_dest) / f"{novo_nome}.parquet"
    
    lbl_status.config(text="Status: Processando... Aguarde.", fg="blue")
    root.update()
    
    try:
        if extensao == "Excel (.xlsx)":
            df = pd.read_excel(arq_origem, engine='openpyxl')
        else:
            # Tratamento robusto para CSV brasileiro
            try:
                df = pd.read_csv(arq_origem, sep=';', encoding='latin1', low_memory=False)
            except Exception:
                df = pd.read_csv(arq_origem, sep=',', encoding='utf-8', low_memory=False)
                
        df.to_parquet(caminho_saida, index=False)
        lbl_status.config(text="Status: Concluído com sucesso!", fg="green")
        messagebox.showinfo("Sucesso", f"Arquivo Parquet gerado com sucesso!\nSalvo em: {caminho_saida}")
        
    except Exception as e:
        lbl_status.config(text="Status: Erro na conversão.", fg="red")
        messagebox.showerror("Erro", f"Ocorreu um erro durante a conversão:\n{str(e)}")

# Criação da janela principal
root = tk.Tk()
root.title("Conversor de Dados para Parquet")
root.geometry("620x350")
root.resizable(False, False)

# Componentes da Interface (Layout)
tk.Label(root, text="1. Escolha o Tipo de Extensão Original:").place(x=20, y=15)
combo_extensao = ttk.Combobox(root, values=["Excel (.xlsx)", "CSV (.csv)"], state="readonly", width=25)
combo_extensao.current(0)
combo_extensao.place(x=20, y=35)

tk.Label(root, text="2. Arquivo de Origem:").place(x=20, y=75)
entry_origem = tk.Entry(root, width=65)
entry_origem.place(x=20, y=95)
tk.Button(root, text="Buscar Arquivo", command=selecionar_arquivo).place(x=495, y=91)

tk.Label(root, text="3. Pasta de Destino (Onde salvar o Parquet):").place(x=20, y=135)
entry_destino = tk.Entry(root, width=65)
entry_destino.place(x=20, y=155)
tk.Button(root, text="Buscar Pasta", command=selecionar_destino).place(x=495, y=151)

tk.Label(root, text="4. Nome do Novo Arquivo (Sem extensão):").place(x=20, y=205)
entry_nome = tk.Entry(root, width=40)
entry_nome.place(x=20, y=225)

lbl_status = tk.Label(root, text="Status: Pronto", fg="gray", font=("Arial", 10, "bold"))
lbl_status.place(x=20, y=305)

btn_converter = tk.Button(root, text="CONVERTER PARA PARQUET", bg="#0078D4", fg="white", font=("Arial", 11, "bold"), width=25, command=converter_dados)
btn_converter.place(x=315, y=215)

root.mainloop()
