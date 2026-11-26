class MiniLangError(Exception):
    categoria = "erro"

    def __init__(self, codigo, mensagem, linha, coluna):
        self.codigo = codigo
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna
        super().__init__(
            f"[{codigo}] Erro {self.categoria} (linha {linha}, coluna {coluna}): {mensagem}"
        )


class ErroLexico(MiniLangError):
    categoria = "léxico"


class ErroSintatico(MiniLangError):
    categoria = "sintático"


class ErroSemantico(MiniLangError):
    categoria = "semântico"
