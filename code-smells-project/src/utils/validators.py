CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
STATUS_PEDIDO_VALIDOS = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]


def validate_product_payload(dados, require_all=True):
    if not dados:
        return "Dados inválidos"
    required = ["nome", "preco", "estoque"]
    if require_all:
        for field in required:
            if field not in dados:
                labels = {"nome": "Nome é obrigatório", "preco": "Preço é obrigatório", "estoque": "Estoque é obrigatório"}
                return labels[field]

    nome = dados.get("nome", "")
    preco = dados.get("preco")
    estoque = dados.get("estoque")
    categoria = dados.get("categoria", "geral")

    if preco is not None and preco < 0:
        return "Preço não pode ser negativo"
    if estoque is not None and estoque < 0:
        return "Estoque não pode ser negativo"
    if nome and len(nome) < 2:
        return "Nome muito curto"
    if nome and len(nome) > 200:
        return "Nome muito longo"
    if categoria not in CATEGORIAS_VALIDAS:
        return "Categoria inválida. Válidas: " + str(CATEGORIAS_VALIDAS)
    return None


def parse_float(value):
    if value in (None, ""):
        return None
    return float(value)
