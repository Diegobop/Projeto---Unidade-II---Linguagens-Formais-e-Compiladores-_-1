from .ast_nodes import (Atribuicao, BinOp, Bloco, Bool, For, If, Num, Print,
                        Programa, Unario, Var, While)
from .erros import ErroSintatico
from .lexer import tokenizar

DESCRICAO = {
    "PONTO_VIRGULA": "';'", "LPAREN": "'('", "RPAREN": "')'", "LBRACE": "'{'",
    "RBRACE": "'}'", "ATRIB": "'='", "ID": "identificador", "EOF": "fim do arquivo",
    "INT": "número", "FOR": "'for'", "WHILE": "'while'", "IF": "'if'",
    "PRINT": "'print'", "ELSE": "'else'", "TRUE": "'true'", "FALSE": "'false'",
}


def desc(tok):
    if tok.tipo == "EOF":
        return "fim do arquivo"
    return f"'{tok.lexema}'"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    @property
    def atual(self):
        return self.tokens[self.pos]

    def avancar(self):
        tok = self.tokens[self.pos]
        if tok.tipo != "EOF":
            self.pos += 1
        return tok

    def erro(self, codigo, msg, tok=None):
        tok = tok or self.atual
        raise ErroSintatico(codigo, msg, tok.linha, tok.coluna)

    def esperar(self, tipo, contexto=""):
        if self.atual.tipo != tipo:
            extra = f" {contexto}" if contexto else ""
            self.erro("S001", f"esperado {DESCRICAO[tipo]}{extra}, encontrado {desc(self.atual)}")
        return self.avancar()

    def programa(self):
        cmds = []
        while self.atual.tipo != "EOF":
            cmds.append(self.comando())
        return Programa(cmds, linha=1, coluna=1)

    def comando(self):
        t = self.atual.tipo
        if t == "ID":
            a = self.atribuicao()
            self.esperar("PONTO_VIRGULA", "ao final da atribuição")
            return a
        if t == "PRINT":
            return self.impressao()
        if t == "IF":
            return self.condicional()
        if t == "WHILE":
            return self.enquanto()
        if t == "FOR":
            return self.para()
        if t == "LBRACE":
            return self.bloco()
        if t == "RBRACE":
            self.erro("S003", "'}' sem '{' correspondente")
        self.erro("S003", f"comando esperado, encontrado {desc(self.atual)}")

    def atribuicao(self):
        nome = self.esperar("ID")
        self.esperar("ATRIB", "após o nome da variável")
        return Atribuicao(nome.lexema, self.expressao(), linha=nome.linha, coluna=nome.coluna)

    def impressao(self):
        tok = self.esperar("PRINT")
        self.esperar("LPAREN", "após 'print'")
        e = self.expressao()
        self.esperar("RPAREN", "ao final de print(...)")
        self.esperar("PONTO_VIRGULA", "ao final do comando print")
        return Print(e, linha=tok.linha, coluna=tok.coluna)

    def bloco(self, comando="bloco"):
        if self.atual.tipo != "LBRACE":
            self.erro("S005", f"'{comando}' exige um bloco '{{ ... }}', encontrado {desc(self.atual)}")
        abre = self.avancar()
        cmds = []
        while self.atual.tipo != "RBRACE":
            if self.atual.tipo == "EOF":
                self.erro("S006", f"bloco aberto na linha {abre.linha} não foi fechado: esperado '}}'")
            cmds.append(self.comando())
        self.avancar()
        return Bloco(cmds, linha=abre.linha, coluna=abre.coluna)

    def condicional(self):
        tok = self.esperar("IF")
        self.esperar("LPAREN", "após 'if'")
        cond = self.expressao()
        self.esperar("RPAREN", "após a condição do if")
        entao = self.bloco("if")
        senao = None
        if self.atual.tipo == "ELSE":
            self.avancar()
            senao = self.bloco("else")
        return If(cond, entao, senao, linha=tok.linha, coluna=tok.coluna)

    def enquanto(self):
        tok = self.esperar("WHILE")
        self.esperar("LPAREN", "após 'while'")
        cond = self.expressao()
        self.esperar("RPAREN", "após a condição do while")
        return While(cond, self.bloco("while"), linha=tok.linha, coluna=tok.coluna)

    def para(self):
        tok = self.esperar("FOR")
        self.esperar("LPAREN", "após 'for'")
        init = self._clausula_atrib("inicialização")
        if self.atual.tipo != "PONTO_VIRGULA":
            self.erro("S004", "'for' exige 3 cláusulas separadas por ';': "
                              f"faltou ';' após a inicialização, encontrado {desc(self.atual)}")
        self.avancar()
        if self.atual.tipo == "PONTO_VIRGULA":
            self.erro("S004", "cláusula de condição vazia no 'for' (não permitido nesta versão)")
        cond = self.expressao()
        if self.atual.tipo != "PONTO_VIRGULA":
            self.erro("S004", "'for' exige 3 cláusulas: faltou ';' após a condição "
                              f"(a cláusula de atualização é obrigatória), encontrado {desc(self.atual)}")
        self.avancar()
        upd = self._clausula_atrib("atualização")
        self.esperar("RPAREN", "ao final das cláusulas do for")
        return For(init, cond, upd, self.bloco("for"), linha=tok.linha, coluna=tok.coluna)

    def _clausula_atrib(self, nome):
        proximo = self.tokens[self.pos + 1].tipo if self.pos + 1 < len(self.tokens) else "EOF"
        if self.atual.tipo != "ID" or proximo != "ATRIB":
            quando = "vazia" if self.atual.tipo in ("PONTO_VIRGULA", "RPAREN") else "inválida"
            self.erro("S004", f"cláusula de {nome} {quando} no 'for': esperada uma atribuição "
                              f"(id = expr), encontrado {desc(self.atual)}")
        return self.atribuicao()

    def expressao(self):
        return self._binario(self.relacional, ("IGUAL", "DIFERENTE"))

    def relacional(self):
        return self._binario(self.soma, ("MENOR", "MAIOR", "MENOR_IGUAL", "MAIOR_IGUAL"))

    def soma(self):
        return self._binario(self.termo, ("MAIS", "MENOS"))

    def termo(self):
        return self._binario(self.unario, ("MULT", "DIV"))

    def _binario(self, proximo_nivel, ops):
        esq = proximo_nivel()
        while self.atual.tipo in ops:
            op = self.avancar()
            dir_ = proximo_nivel()
            esq = BinOp(op.lexema, esq, dir_, linha=op.linha, coluna=op.coluna)
        return esq

    def unario(self):
        if self.atual.tipo == "MENOS":
            op = self.avancar()
            return Unario("-", self.unario(), linha=op.linha, coluna=op.coluna)
        return self.fator()

    def fator(self):
        tok = self.atual
        if tok.tipo == "INT":
            self.avancar()
            return Num(int(tok.lexema), linha=tok.linha, coluna=tok.coluna)
        if tok.tipo in ("TRUE", "FALSE"):
            self.avancar()
            return Bool(tok.tipo == "TRUE", linha=tok.linha, coluna=tok.coluna)
        if tok.tipo == "ID":
            self.avancar()
            return Var(tok.lexema, linha=tok.linha, coluna=tok.coluna)
        if tok.tipo == "LPAREN":
            self.avancar()
            e = self.expressao()
            self.esperar("RPAREN", "para fechar a expressão entre parênteses")
            return e
        self.erro("S002", f"expressão esperada, encontrado {desc(tok)}")


def parse(fonte):
    return Parser(tokenizar(fonte)).programa()
