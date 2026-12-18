import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from itertools import chain, islice
import csv
import re

import pandas as pd
from openpyxl import load_workbook
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq


def detectar_configuracao_csv(caminho):
    with open(caminho, "rb") as arquivo:
        amostra = arquivo.read(8192)

    try:
        texto = amostra.decode("utf-8-sig")
        encoding = "utf-8-sig"
    except UnicodeDecodeError:
        texto = amostra.decode("latin1")
        encoding = "latin1"

    try:
        separador = csv.Sniffer().sniff(texto, delimiters=";,").delimiter
    except csv.Error:
        separador = ";"

    return separador, encoding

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

    if re.search(r'[<>:"/\\|?*\x00-\x1f]', novo_nome) or Path(novo_nome).name != novo_nome:
        messagebox.showerror("Nome inválido", "Informe um nome de arquivo sem barras ou caracteres especiais.")
        return

    try:
        pasta_saida = Path(pasta_dest)
        pasta_saida.mkdir(parents=True, exist_ok=True)
        caminho_saida = pasta_saida / f"{novo_nome}.parquet"
    except OSError as e:
        messagebox.showerror("Erro", f"Não foi possível preparar a pasta de destino:\n{str(e)}")
        return

    if caminho_saida.exists():
        confirmar = messagebox.askyesno(
            "Arquivo existente",
            f"O arquivo já existe:\n{caminho_saida}\n\nDeseja sobrescrevê-lo?"
        )
        if not confirmar:
            lbl_status.config(text="Status: Operação cancelada.", fg="orange")
            return
    
    lbl_status.config(text="Status: Processando... Aguarde.", fg="blue")
    root.update()
    
    try:
        if extensao == "Excel (.xlsx)":
            workbook = load_workbook(arq_origem, read_only=True, data_only=True)
            try:
                worksheet = workbook.active
                linhas = worksheet.iter_rows(values_only=True)
                cabecalho = next(linhas)
                colunas = [
                    str(valor) if valor is not None else f"coluna_{indice + 1}"
                    for indice, valor in enumerate(cabecalho)
                ]

                writer = None
                try:
                    while True:
                        lote = list(islice(linhas, 50000))
                        if not lote:
                            break
                        df = pd.DataFrame(lote, columns=colunas)
                        tabela = pa.Table.from_pandas(df, preserve_index=False)
                        if writer is None:
                            writer = pq.ParquetWriter(caminho_saida, tabela.schema)
                        else:
                            tabela = tabela.cast(writer.schema)
                        writer.write_table(tabela)
                finally:
                    if writer is not None:
                        writer.close()
            finally:
                workbook.close()
        else:
            separador, encoding = detectar_configuracao_csv(arq_origem)
            reader = pd.read_csv(
                arq_origem,
                sep=separador,
                encoding=encoding,
                low_memory=False,
                chunksize=50000
            )
            primeiro_chunk = next(reader)

            writer = None
            try:
                for df in chain([primeiro_chunk], reader):
                    tabela = pa.Table.from_pandas(df, preserve_index=False)
                    if writer is None:
                        writer = pq.ParquetWriter(caminho_saida, tabela.schema)
                    else:
                        tabela = tabela.cast(writer.schema)
                    writer.write_table(tabela)
            finally:
                if writer is not None:
                    writer.close()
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
