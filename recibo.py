from reportlab.lib.pagesizes import A4  # Importa tamanho da página padrão A4
from reportlab.pdfgen import canvas     # Importa classe para gerar PDFs
from reportlab.lib.units import mm      # Importa unidade de medida (milímetros)
import os                               # Biblioteca para manipular arquivos e pastas
import datetime                         # Biblioteca para trabalhar com datas e horas

# Função para gerar o recibo
def gerar_recibo(venda: dict, salvar_como_pdf=True) -> str:
    """
    Gera um recibo em PDF sem QR Code e sem quebras de linha desnecessárias.
    """

    # Criar pasta 'recibos' caso não exista
    pasta_recibos = "recibos"
    os.makedirs(pasta_recibos, exist_ok=True)

    # Nome do arquivo com timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = os.path.join(pasta_recibos, f"recibo_{timestamp}.pdf")

    # Criar objeto para desenhar o PDF
    c = canvas.Canvas(nome_arquivo, pagesize=A4)

    # Pega largura e altura da página
    largura, altura = A4
    x_margem, y_margem = 20*mm, 20*mm  # Define margens

    # ------------------- Cabeçalho -------------------
    c.setFont("Helvetica-Bold", 16)  # Fonte em negrito
    c.drawString(x_margem, altura - y_margem, "Recibo de Venda - Cliente Software PDV")

    c.setFont("Helvetica", 12)  # Fonte normal
    # Usamos um deslocamento constante (-15) para não criar espaços grandes
    linha_atual = altura - y_margem - 15
    c.drawString(x_margem, linha_atual,
                 f"Data da transação: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

    linha_atual -= 15  # Próxima linha
    c.drawString(x_margem, linha_atual, "Fornecedor: xxxxxxxxx PDV")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, "Endereço: xxxxxxxxxx, Cidade - Estado")

    # ------------------- Informações do Produto (sem espaçamentos extras) -------------------
    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Produto: {venda['nome']}")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Quantidade: {venda['quantidade']}")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Desconto: {venda.get('desconto', 0)}%")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Total: R$ {venda['total']:.2f}")

    # Calcula troco
    valor_pago = venda.get('valor_pago', 0)
    troco = valor_pago - venda['total']

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Valor pago: R$ {valor_pago:.2f}")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Troco: R$ {troco:.2f}")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Forma de pagamento: {venda.get('forma_pagamento', 'Dinheiro')}")

    linha_atual -= 15
    c.drawString(x_margem, linha_atual, f"Descrição: {venda.get('descricao', 'Aquisição de produtos')}")

    # ------------------- Rodapé -------------------
    c.setFont("Helvetica-Oblique", 10)  # Fonte itálica
    c.drawString(x_margem, y_margem, "Obrigado pela preferência!")

    # Finalizar PDF
    c.showPage()
    c.save()

    return os.path.abspath(nome_arquivo)
