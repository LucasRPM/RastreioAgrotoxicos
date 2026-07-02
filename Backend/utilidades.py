def formatar_cpf_cnpj(valor: str) -> str:
    # Remove qualquer caractere não numérico para garantir a formatação limpa
    numeros = "".join(c for c in valor if c.isdigit())
    
    if len(numeros) == 11:  # CPF -> 000.000.000-00
        return f"{numeros[:3]}.{numeros[3:6]}.{numeros[6:9]}-{numeros[9:]}"
    elif len(numeros) == 14:  # CNPJ -> 00.000.000/0000-00
        return f"{numeros[:2]}.{numeros[2:5]}.{numeros[5:8]}/{numeros[8:12]}-{numeros[12:]}"
    
    return valor
