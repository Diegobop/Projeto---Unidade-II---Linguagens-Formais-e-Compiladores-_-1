"""Interpretador da MiniLang (semantica dinamica sobre a AST) e tabela de simbolos.

Uso:  python -m src.interpreter exemplos/programa_valido.ml
"""
import sys

from .ast_nodes import (Atribuicao, BinOp, Bloco, Bool, For, If, Num, Print,
                        Programa, Unario, Var, While)
from .erros import ErroSemantico, MiniLangError
from .parser import parse

LIMITE_PADRAO = 100_000  


def tipo_de(v):
    return "bool" if isinstance(v, bool) else "int"  


def formatar(v):
    return ("true" if v else "false") if isinstance(v, bool) else str(v)


class TabelaSimbolos:
    """Escopo unico: dict nome -> (tipo, valor). Operacoes: inserir e buscar."""

    def __init__(self):
        self._tab = {}

    def inserir(self, nome, valor, no):
        """Insere ou atualiza. O tipo de uma variavel e fixado na 1a atribuicao."""
        t = tipo_de(valor)
        if nome in self._tab and self._tab[nome][0] != t:
            raise ErroSemantico(
                "M005",
                f"tipo incompatível na atribuição: '{nome}' é {self._tab[nome][0]}, "
                f"mas recebeu {t}", no.linha, no.coluna)
        self._tab[nome] = (t, valor)

    def buscar(self, nome, no):
        if nome not in self._tab:
            raise ErroSemantico("M001", f"variável '{nome}' não definida", no.linha, no.coluna)
        return self._tab[nome][1]

    def definida(self, nome):
        return nome in self._tab

    def como_dict(self):
        return {k: v for k, (_, v) in self._tab.items()}


class Interpretador:
    def __init__(self, escrever=None, max_iteracoes=LIMITE_PADRAO):
        self.tabela = TabelaSimbolos()
        self.saida = []
        self._escrever = escrever or self.saida.append
        self.max_iteracoes = max_iteracoes

    def executar(self, no):
        getattr(self, "exec_" + type(no).__name__)(no)

    def exec_Programa(self, no):
        for c in no.comandos:
            self.executar(c)

    exec_Bloco = exec_Programa

    def exec_Atribuicao(self, no):
        self.tabela.inserir(no.nome, self.avaliar(no.expr), no)

    def exec_Print(self, no):
        self._escrever(formatar(self.avaliar(no.expr)))

    def _condicao(self, expr, comando):
        v = self.avaliar(expr)
        if tipo_de(v) != "bool":
            raise ErroSemantico("M004", f"a condição do '{comando}' deve ser booleana, "
                                        f"mas é {tipo_de(v)}", expr.linha, expr.coluna)
        return v

    def exec_If(self, no):
        if self._condicao(no.condicao, "if"):
            self.executar(no.entao)
        elif no.senao is not None:
            self.executar(no.senao)

    def _guarda(self, contador, no, nome):
        if contador > self.max_iteracoes:
            raise ErroSemantico("M006", f"limite de {self.max_iteracoes} iterações excedido "
                                        f"no '{nome}' (possível laço infinito)", no.linha, no.coluna)

    def exec_While(self, no):
        n = 0
        while self._condicao(no.condicao, "while"):
            n += 1
            self._guarda(n, no, "while")
            self.executar(no.corpo)

    def exec_For(self, no):
        self.executar(no.inicializacao)
        n = 0
        while self._condicao(no.condicao, "for"):
            n += 1
            self._guarda(n, no, "for")
            self.executar(no.corpo)
            self.executar(no.atualizacao)


    def avaliar(self, no):
        if isinstance(no, (Num, Bool)):
            return no.valor
        if isinstance(no, Var):
            return self.tabela.buscar(no.nome, no)
        if isinstance(no, Unario):
            v = self.avaliar(no.operando)
            if tipo_de(v) != "int":
                raise ErroSemantico("M003", "operador '-' exige inteiro", no.linha, no.coluna)
            return -v
        if isinstance(no, BinOp):
            return self._binop(no)
        raise TypeError(f"nó de expressão desconhecido: {no!r}")

    def _binop(self, no):
        a, b = self.avaliar(no.esq), self.avaliar(no.dir)
        ta, tb = tipo_de(a), tipo_de(b)
        op = no.op
        if op in ("==", "!="):
            if ta != tb:
                raise ErroSemantico("M003", f"tipos incompatíveis em '{op}': {ta} e {tb}",
                                    no.linha, no.coluna)
            return (a == b) if op == "==" else (a != b)
        if ta != "int" or tb != "int":
            raise ErroSemantico("M003", f"operador '{op}' exige inteiros, recebeu {ta} e {tb}",
                                no.linha, no.coluna)
        if op == "+": return a + b
        if op == "-": return a - b
        if op == "*": return a * b
        if op == "/":
            if b == 0:
                raise ErroSemantico("M002", "divisão por zero", no.linha, no.coluna)
            q = abs(a) // abs(b)                      
            return q if (a >= 0) == (b >= 0) else -q
        if op == "<": return a < b
        if op == ">": return a > b
        if op == "<=": return a <= b
        if op == ">=": return a >= b
        raise AssertionError(op)


def executar_fonte(fonte, escrever=None, max_iteracoes=LIMITE_PADRAO):
    """Pipeline completo: lexer -> parser -> AST -> interpretador.
    Sem `escrever`, devolve a lista de linhas impressas."""
    interp = Interpretador(escrever, max_iteracoes)
    interp.executar(parse(fonte))
    return interp.saida if escrever is None else None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("uso: python -m src.interpreter <arquivo.ml>", file=sys.stderr)
        return 2
    with open(argv[0], encoding="utf-8") as f:
        fonte = f.read()
    try:
        executar_fonte(fonte, escrever=print)
    except MiniLangError as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
