import string
from dataclasses import dataclass

from .erros import ErroLexico

RESERVADAS = {
    "if": "IF", "else": "ELSE", "while": "WHILE", "for": "FOR",
    "print": "PRINT", "true": "TRUE", "false": "FALSE",
}


FINAIS = {
    "q_id": "ID", "q_int": "INT",
    "q_mais": "MAIS", "q_menos": "MENOS", "q_mult": "MULT", "q_div": "DIV",
    "q_lp": "LPAREN", "q_rp": "RPAREN", "q_lb": "LBRACE", "q_rb": "RBRACE",
    "q_pv": "PONTO_VIRGULA",
    "q_atrib": "ATRIB", "q_igual": "IGUAL", "q_dif": "DIFERENTE",
    "q_menor": "MENOR", "q_menor_ig": "MENOR_IGUAL",
    "q_maior": "MAIOR", "q_maior_ig": "MAIOR_IGUAL",
    "q_comlinha": "COMENTARIO", "q_comfim": "COMENTARIO",
}

COMENTARIO_ABERTO = {"q_combloco", "q_comstar"}

SIMBOLOS_UNITARIOS = "+-*/(){};=<>!"
LETRAS = set(string.ascii_letters + "_")
DIGITOS = set(string.digits)


def classe(c):
    if c in SIMBOLOS_UNITARIOS:
        return c
    if c in LETRAS:
        return "LETRA"
    if c in DIGITOS:
        return "DIGITO"
    if c == "\n":
        return "NL"
    if c in " \t\r":
        return "ESPACO"
    return "OUTRO"

TRANSICOES = {
    ("q0", "LETRA"): "q_id",
    ("q_id", "LETRA"): "q_id", ("q_id", "DIGITO"): "q_id",
    ("q0", "DIGITO"): "q_int",
    ("q_int", "DIGITO"): "q_int",
    ("q_int", "LETRA"): "q_numruim",
    ("q0", "+"): "q_mais", ("q0", "-"): "q_menos", ("q0", "*"): "q_mult",
    ("q0", "("): "q_lp", ("q0", ")"): "q_rp",
    ("q0", "{"): "q_lb", ("q0", "}"): "q_rb", ("q0", ";"): "q_pv",
    ("q0", "/"): "q_div",
    ("q_div", "/"): "q_comlinha",
    ("q_div", "*"): "q_combloco",
    ("q_comlinha", "NL"): None, ("q_comlinha", "ANY"): "q_comlinha",
    ("q_combloco", "*"): "q_comstar", ("q_combloco", "ANY"): "q_combloco",
    ("q_comstar", "*"): "q_comstar", ("q_comstar", "/"): "q_comfim",
    ("q_comstar", "ANY"): "q_combloco",
    ("q0", "="): "q_atrib", ("q_atrib", "="): "q_igual",
    ("q0", "<"): "q_menor", ("q_menor", "="): "q_menor_ig",
    ("q0", ">"): "q_maior", ("q_maior", "="): "q_maior_ig",
    ("q0", "!"): "q_bang", ("q_bang", "="): "q_dif",
}


def proximo_estado(estado, cls):
    if (estado, cls) in TRANSICOES:
        return TRANSICOES[(estado, cls)]
    return TRANSICOES.get((estado, "ANY"))


@dataclass
class Token:
    tipo: str
    lexema: str
    linha: int
    coluna: int

    def __repr__(self):
        return f"Token({self.tipo}, {self.lexema!r}, {self.linha}:{self.coluna})"


class Lexer:
    def __init__(self, fonte):
        self.fonte = fonte

    def tokenizar(self):
        src, n = self.fonte, len(self.fonte)
        tokens = []
        i, linha, col = 0, 1, 1

        def avancar(texto, linha, col):
            for ch in texto:
                if ch == "\n":
                    linha, col = linha + 1, 1
                else:
                    col += 1
            return linha, col

        while i < n:
            cls0 = classe(src[i])
            if cls0 in ("ESPACO", "NL"):
                linha, col = avancar(src[i], linha, col)
                i += 1
                continue

            estado, j, ultimo = "q0", i, None
            while j < n:
                prox = proximo_estado(estado, classe(src[j]))
                if prox is None:
                    break
                estado, j = prox, j + 1
                if estado == "q_numruim":
                    k = j
                    while k < n and classe(src[k]) in ("LETRA", "DIGITO"):
                        k += 1
                    raise ErroLexico(
                        "L002",
                        f"número malformado '{src[i:k]}': dígitos seguidos de letra",
                        linha, col)
                if estado in FINAIS:
                    ultimo = (estado, j)

            if estado in COMENTARIO_ABERTO:  # chegou ao EOF dentro de /* ... */
                raise ErroLexico("L003", "comentário de bloco '/*' não fechado", linha, col)
            if ultimo is None:
                dica = " (você quis dizer '!='?)" if src[i] == "!" else ""
                raise ErroLexico("L001", f"caractere inválido {src[i]!r}{dica}", linha, col)

            est, fim = ultimo
            lexema = src[i:fim]
            tipo = FINAIS[est]
            if tipo == "ID":
                tipo = RESERVADAS.get(lexema, "ID")
            if tipo != "COMENTARIO":
                tokens.append(Token(tipo, lexema, linha, col))
            linha, col = avancar(lexema, linha, col)
            i = fim

        tokens.append(Token("EOF", "", linha, col))
        return tokens


def tokenizar(fonte):
    return Lexer(fonte).tokenizar()


def tabela_transicoes_markdown():
    linhas = ["| Estado | Classe de entrada | Próximo estado |", "|---|---|---|"]
    for (e, c), p in TRANSICOES.items():
        linhas.append(f"| `{e}` | `{c}` | {'(bloqueada)' if p is None else '`' + p + '`'} |")
    return "\n".join(linhas)
