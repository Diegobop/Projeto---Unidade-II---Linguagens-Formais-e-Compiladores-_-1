from dataclasses import dataclass, field, fields
from typing import List, Optional


@dataclass
class Node:
    linha: int = field(default=0, compare=False, kw_only=True)
    coluna: int = field(default=0, compare=False, kw_only=True)


@dataclass
class Programa(Node):
    comandos: List[Node]


@dataclass
class Bloco(Node):
    comandos: List[Node]


@dataclass
class Atribuicao(Node):
    nome: str
    expr: Node


@dataclass
class Print(Node):
    expr: Node


@dataclass
class If(Node):
    condicao: Node
    entao: Bloco
    senao: Optional[Bloco] = None


@dataclass
class While(Node):
    condicao: Node
    corpo: Bloco


@dataclass
class For(Node):
    inicializacao: Atribuicao
    condicao: Node
    atualizacao: Atribuicao
    corpo: Bloco

@dataclass
class BinOp(Node):
    op: str
    esq: Node
    dir: Node


@dataclass
class Unario(Node):
    op: str
    operando: Node


@dataclass
class Num(Node):
    valor: int


@dataclass
class Bool(Node):
    valor: bool


@dataclass
class Var(Node):
    nome: str


def formatar_ast(no, nivel=0, rotulo=""):
    """Representacao textual indentada da AST (usada no relatorio e nos testes)."""
    pad = "  " * nivel
    escalares, filhos = [], []
    for f in fields(no):
        if f.name in ("linha", "coluna"):
            continue
        v = getattr(no, f.name)
        if isinstance(v, Node) or (isinstance(v, list)):
            filhos.append((f.name, v))
        elif v is not None:
            escalares.append(f"{f.name}={v!r}")
    cab = f"{pad}{rotulo}{type(no).__name__}" + (f"({', '.join(escalares)})" if escalares else "")
    linhas = [cab]
    for nome, v in filhos:
        if isinstance(v, list):
            for k, item in enumerate(v):
                linhas.append(formatar_ast(item, nivel + 1, f"{nome}[{k}]: "))
        else:
            linhas.append(formatar_ast(v, nivel + 1, f"{nome}: "))
    return "\n".join(linhas)
