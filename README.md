# Conversor de Dados para Formato Parquet (Interface Gráfica) 🚀

Este projeto foi desenvolvido para resolver um problema real de performance no carregamento de grandes volumes de dados corporativos (focando em relatórios de SAC e histórico de rede). A ferramenta automatiza a conversão de arquivos volumosos nos formatos **CSV** e **Excel (.xlsx)** para o formato colunar **Apache Parquet (.parquet)**, gerando alta compressão e ganho de velocidade no Power BI.

---

## 📌 O Problema
No ambiente corporativo, é comum lidar com relatórios extraídos de sistemas que superam **1 milhão de linhas** em formatos tradicionais como CSV e XLSX. Em infraestruturas locais com poder computacional limitado, o carregamento desses arquivos costuma:
* Travar o Power BI ou o Excel.
* Tornar as atualizações de relatórios executivos extremamente lentas.
* Gerar erros de codificação de caracteres (acentuação) e separadores incorretos.

## 💡 A Solução: Por que Parquet?
O formato **Apache Parquet** armazena os dados de forma colunar e binária. Ele aplica algoritmos de compactação eficientes que reduzem o tamanho dos arquivos em até **80%** se comparado ao CSV. Como o Power BI possui conector nativo para Parquet, a leitura passa a ser seletiva e ultrarrápida, garantindo alta performance nos painéis executivos.

---

## 🛠️ Funcionalidades da Ferramenta
* **Interface Gráfica Amigável:** Desenvolvida em Python (`Tkinter`), permitindo que qualquer usuário opere o sistema sem precisar mexer em linhas de comando.
* **Detecção Dinâmica de Extensões:** Suporte para arquivos Excel (`.xlsx`) e CSV.
* **Tratamento Resiliente de Exceções (Fallback):** O script está configurado para ler automaticamente o padrão de exportação brasileiro (separador `;` e codificação `latin1`). Caso falhe, ele aplica um fallback automático para o padrão internacional (separador `,` e `utf-8`).
* **Personalização Total:** Permite escolher o arquivo de origem, a pasta de destino e definir o nome customizado do novo arquivo `.parquet`.
* **Executável Independente (.exe):** Empacotado usando `PyInstaller`, o que permite rodar a ferramenta em qualquer máquina Windows sem a necessidade de instalar o Python ou dependências.

---

## 🧰 Tecnologias Utilizadas
* **Python 3** (Linguagem principal)
* **Pandas** (Manipulação e estruturação de dados em DataFrames)
* **PyArrow** (Engine de conversão para o formato binário Parquet)
* **Openpyxl** (Motor de leitura para arquivos modernos do Excel)
* **Tkinter** (Biblioteca nativa para criação da interface visual)
* **Pathlib / OS** (Gerenciamento robusto de caminhos de arquivos no Windows)
* **PyInstaller** (Empacotamento do projeto em um arquivo executável .exe)

---

## 🤖 Créditos e Colaboração Técnica
Este projeto foi idealizado e desenvolvido por **Halbert Soares** como parte de sua evolução em Engenharia e Análise de Dados com Python, SQL e Power BI. 

O desenvolvimento do design da interface gráfica, a lógica de tratamento de erros locais e o refinamento do fluxo de automação contaram com o suporte técnico e a co-criação de um **Modelo de Inteligência Artificial**, funcionando como um parceiro de programação (*AI Pair Programmer*) para garantir as melhores práticas de mercado e resiliência no código.

---

## 🚀 Como Executar o Projeto

Se quiser rodar o código-fonte direto no terminal:

1. Clone o repositório:
```bash
git clone https://github.com
```

2. Ative seu ambiente virtual e instale as dependências:
```bash
pip install pandas pyarrow openpyxl pyinstaller
```

3. Execute o script principal:
```bash
python parquet_save.py
```

Para gerar o seu próprio executável `.exe`, utilize o comando:
```bash
pyinstaller --noconsole --onefile parquet_save.py
```
O arquivo final será gerado dentro da pasta `/dist`.
