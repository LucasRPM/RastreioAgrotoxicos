import qrcode
import json

def gerar_qr_code_embalagem(id_produto, lote, data_fabricacao, data_validade, fabricante, status, posse_atual, nome_arquivo="qrcode_embalagem.png"):
    """
    Gera um QR Code contendo as informações da embalagem em formato JSON.
    """
    
    # 1. Cria um dicionário com os dados da embalagem
    dados_embalagem = {
        "id": id_produto,
        "lote": lote,
        "data_fabricacao": data_fabricacao,
        "data_validade": data_validade,
        "fabricante": fabricante,
        "status": status,
        "posse_atual": posse_atual
    }
    
    # 2. Converte o dicionário para uma string JSON
    dados_json = json.dumps(dados_embalagem, ensure_ascii=False)

    # 3. Configura o QR Code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )

    # 4. Adiciona a string JSON ao QR code
    qr.add_data(dados_json)
    qr.make(fit=True)

    # 5. Gera a imagem e salva
    img = qr.make_image(fill_color="black", back_color="white")
    
    img.save(nome_arquivo)
    print(f"QR Code da embalagem gerado com sucesso! Arquivo: {nome_arquivo}")
    return nome_arquivo

# ==========================================
# TESTANDO A FUNÇÃO
# ==========================================
if __name__ == "__main__":
    # Teste usando os campos de acordo com a sua tabela AGROTOXICOS
    gerar_qr_code_embalagem(
        id_produto=105,
        lote="LT-2026-X89",
        data_fabricacao="2026-06-01",
        data_validade="2028-06-01",
        fabricante=3,           # Ex: ID da Entidade Fabricante
        status="Em transporte",
        posse_atual=12          # Ex: ID da Entidade Transportadora atual
    )
