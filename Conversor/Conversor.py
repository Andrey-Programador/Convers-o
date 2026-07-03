import streamlit as st
import pandas as pd
from PIL import Image
from pdf2docx import Converter
from docx2pdf import convert
import tempfile
import os
import io


# ==============================
# CONFIGURAÇÃO DA PÁGINA
# ==============================
st.set_page_config(
    page_title="Conversor Universal",
    page_icon="🔄",
    layout="centered"
)


# ==============================
# FUNÇÕES AUXILIARES
# ==============================
def apagar_arquivo(caminho):
    """
    Apaga um arquivo se ele existir.
    Essa função evita erro caso o arquivo já tenha sido removido.
    """
    if caminho and os.path.exists(caminho):
        os.remove(caminho)


def mostrar_passos(passos):
    """
    Mostra os passos do processo na tela.
    """
    for passo in passos:
        st.write(f"✅ {passo}")


def criar_arquivo_temporario(arquivo_upload, sufixo):
    """
    Cria um arquivo temporário físico a partir do upload do Streamlit.

    Por que isso existe?
    O st.file_uploader mantém o arquivo em memória.
    Algumas bibliotecas, como pdf2docx e docx2pdf, precisam de um caminho físico.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=sufixo) as temp:
        temp.write(arquivo_upload.read())
        return temp.name


def criar_caminho_saida_temporario(sufixo):
    """
    Cria apenas um caminho temporário para o arquivo de saída.
    """
    temp = tempfile.NamedTemporaryFile(delete=False, suffix=sufixo)
    caminho = temp.name
    temp.close()
    return caminho


# ==============================
# INTERFACE
# ==============================
st.title("🔄 Conversor Universal de Arquivos")
st.write("Converta arquivos com Python + Streamlit e veja o processo acontecendo.")

st.divider()

tipo_conversao = st.selectbox(
    "Escolha o tipo de conversão:",
    [
        "PDF → Word",
        "Word → PDF",
        "PNG → JPG",
        "CSV → Excel",
        "Excel → CSV"
    ]
)

arquivo = st.file_uploader("Envie seu arquivo aqui:")

st.divider()


# ==============================
# PDF → WORD
# ==============================
if tipo_conversao == "PDF → Word" and arquivo is not None:
    caminho_pdf = None
    caminho_docx = None

    try:
        st.subheader("📄 Convertendo PDF para Word")

        progresso = st.progress(0)

        mostrar_passos([
            "Arquivo PDF recebido pelo Streamlit",
            "Criando arquivo temporário para leitura",
        ])

        caminho_pdf = criar_arquivo_temporario(arquivo, ".pdf")
        progresso.progress(25)

        caminho_docx = criar_caminho_saida_temporario(".docx")

        mostrar_passos([
            "Inicializando motor de conversão PDF → DOCX",
            "Lendo estrutura do PDF",
            "Gerando arquivo Word"
        ])

        cv = Converter(caminho_pdf)
        cv.convert(caminho_docx)
        cv.close()

        progresso.progress(80)

        with open(caminho_docx, "rb") as f:
            arquivo_convertido = f.read()

        progresso.progress(100)

        st.success("Conversão concluída com sucesso!")

        st.download_button(
            label="📥 Baixar arquivo Word",
            data=arquivo_convertido,
            file_name="convertido.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    except Exception as erro:
        st.error("Ocorreu um erro ao converter PDF para Word.")
        st.exception(erro)

    finally:
        apagar_arquivo(caminho_pdf)
        apagar_arquivo(caminho_docx)


# ==============================
# WORD → PDF
# ==============================
elif tipo_conversao == "Word → PDF" and arquivo is not None:
    caminho_docx = None
    caminho_pdf = None

    try:
        st.subheader("📝 Convertendo Word para PDF")

        progresso = st.progress(0)

        mostrar_passos([
            "Arquivo Word recebido pelo Streamlit",
            "Criando arquivo temporário DOCX"
        ])

        caminho_docx = criar_arquivo_temporario(arquivo, ".docx")
        progresso.progress(30)

        caminho_pdf = criar_caminho_saida_temporario(".pdf")

        mostrar_passos([
            "Inicializando conversão DOCX → PDF",
            "Gerando arquivo PDF"
        ])

        convert(caminho_docx, caminho_pdf)

        progresso.progress(80)

        with open(caminho_pdf, "rb") as f:
            arquivo_convertido = f.read()

        progresso.progress(100)

        st.success("Conversão concluída com sucesso!")

        st.download_button(
            label="📥 Baixar arquivo PDF",
            data=arquivo_convertido,
            file_name="convertido.pdf",
            mime="application/pdf"
        )

    except Exception as erro:
        st.error("Ocorreu um erro ao converter Word para PDF.")
        st.warning(
            "A conversão Word → PDF com docx2pdf normalmente exige Windows com Microsoft Word instalado."
        )
        st.exception(erro)

    finally:
        apagar_arquivo(caminho_docx)
        apagar_arquivo(caminho_pdf)


# ==============================
# PNG → JPG
# ==============================
elif tipo_conversao == "PNG → JPG" and arquivo is not None:
    try:
        st.subheader("🖼 Convertendo PNG para JPG")

        progresso = st.progress(0)

        mostrar_passos([
            "Imagem recebida pelo Streamlit",
            "Abrindo imagem com Pillow"
        ])

        imagem = Image.open(arquivo)
        progresso.progress(30)

        mostrar_passos([
            "Convertendo imagem para RGB",
            "Removendo transparência, se existir",
            "Gerando arquivo JPG em memória"
        ])

        imagem_rgb = imagem.convert("RGB")

        buffer = io.BytesIO()
        imagem_rgb.save(buffer, format="JPEG", quality=95)
        arquivo_convertido = buffer.getvalue()

        progresso.progress(100)

        st.image(imagem_rgb, caption="Prévia da imagem convertida", use_container_width=True)

        st.success("Conversão concluída com sucesso!")

        st.download_button(
            label="📥 Baixar imagem JPG",
            data=arquivo_convertido,
            file_name="imagem_convertida.jpg",
            mime="image/jpeg"
        )

    except Exception as erro:
        st.error("Ocorreu um erro ao converter PNG para JPG.")
        st.exception(erro)


# ==============================
# CSV → EXCEL
# ==============================
elif tipo_conversao == "CSV → Excel" and arquivo is not None:
    try:
        st.subheader("📊 Convertendo CSV para Excel")

        progresso = st.progress(0)

        mostrar_passos([
            "Arquivo CSV recebido pelo Streamlit",
            "Lendo CSV com pandas"
        ])

        df = pd.read_csv(arquivo)
        progresso.progress(40)

        st.write("Prévia dos dados:")
        st.dataframe(df.head())

        mostrar_passos([
            "Transformando dados em planilha Excel",
            "Gerando arquivo XLSX em memória"
        ])

        buffer = io.BytesIO()

        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Dados")

        arquivo_convertido = buffer.getvalue()

        progresso.progress(100)

        st.success("Conversão concluída com sucesso!")

        st.download_button(
            label="📥 Baixar Excel",
            data=arquivo_convertido,
            file_name="tabela_convertida.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as erro:
        st.error("Ocorreu um erro ao converter CSV para Excel.")
        st.exception(erro)


# ==============================
# EXCEL → CSV
# ==============================
elif tipo_conversao == "Excel → CSV" and arquivo is not None:
    try:
        st.subheader("📈 Convertendo Excel para CSV")

        progresso = st.progress(0)

        mostrar_passos([
            "Arquivo Excel recebido pelo Streamlit",
            "Lendo planilha com pandas"
        ])

        df = pd.read_excel(arquivo, engine="openpyxl")
        progresso.progress(40)

        st.write("Prévia dos dados:")
        st.dataframe(df.head())

        mostrar_passos([
            "Convertendo DataFrame para CSV",
            "Gerando arquivo CSV em memória"
        ])

        arquivo_convertido = df.to_csv(index=False).encode("utf-8-sig")

        progresso.progress(100)

        st.success("Conversão concluída com sucesso!")

        st.download_button(
            label="📥 Baixar CSV",
            data=arquivo_convertido,
            file_name="tabela_convertida.csv",
            mime="text/csv"
        )

    except Exception as erro:
        st.error("Ocorreu um erro ao converter Excel para CSV.")
        st.exception(erro)


# ==============================
# ESTADO INICIAL
# ==============================
elif arquivo is None:
    st.info("Envie um arquivo para começar a conversão.")