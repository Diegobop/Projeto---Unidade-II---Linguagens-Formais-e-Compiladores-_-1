# MiniLang — Compilador-Interpretador

Projeto da Unidade II de Linguagens Formais e Compiladores — Ciência da Computação, UNIT.

## Sobre o projeto

Compilador-interpretador da linguagem MiniLang, composto por Lexer, Parser, AST e Interpretador.

Suporta operações aritméticas, variáveis, booleanos, condicionais, laços while e for, além do tratamento de erros léxicos, sintáticos e semânticos.

## Integrantes

- Lucas Santos Nascimento
- Diego Barbosa de Oliveira Pereira
- Sávio Marques dos anjos Santos

## Instalação

```bash
python -m pip install -r requirements.txt
```

## Execução

Programa válido:

```bash
python -m src.interpreter exemplos/programa_valido.ml
```

Programa inválido:

```bash
python -m src.interpreter exemplos/programa_invalido.ml
```

## Testes

```bash
python -m pytest
```

## Uso de IA

As ferramentas utilizadas e suas finalidades estão documentadas em [declaracao_IA.md](declaracao_IA.md).

## Vídeo de apresentação

https://github.com/Diegobop/minilang-compilador/edit/main/README.md#:~:text=apresentacao.mp4,diario_de_bordo.md
