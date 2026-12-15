#!/usr/bin/env python3
"""
MINI-LANG COMPILER
A hand-written lexer, recursive-descent parser, semantic analyser,
three-address-code generator, optimizer, and GCC assembly backend.

Usage:
    python minilang.py program.mini
    python minilang.py program.mini --run

Mini-Lang example:
    int x = 5;
    float price = 12.5;
    read(x);
    if (x > 0) {
        write(x + 2);
    } else {
        write(0);
    }
    while (x > 0) {
        x = x - 1;
    }
    write(price);
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass

# --------------------------- 1. LEXICAL ANALYSIS ---------------------------

TOKEN_RE = re.compile(
    r"(?P<SPACE>[ \t\r\n]+)"
    r"|(?P<COMMENT>//[^\n]*)"
    r"|(?P<FLOAT>\d+\.\d+)"
    r"|(?P<INT>\d+)"
    r"|(?P<ID>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<OP>==|!=|<=|>=|[+\-*/=<>])"
    r"|(?P<PUNCT>[(){},;])"
    r"|(?P<BAD>.)"
)

KEYWORDS = {"int", "float", "if", "else", "while", "read", "write"}

@dataclass
class Token:
    kind: str
    value: str
    line: int

def lex(source):
    tokens = []
    line = 1
    pos = 0
    while pos < len(source):
        match = TOKEN_RE.match(source, pos)
        if not match:
            raise SyntaxError(f"Lexical error at line {line}")
        kind = match.lastgroup
        value = match.group()
        if kind == "BAD":
            raise SyntaxError(f"Lexical error: unexpected character {value!r} at line {line}")
        if kind not in ("SPACE", "COMMENT"):
            if kind == "ID" and value in KEYWORDS:
                kind = "KEYWORD"
            tokens.append(Token(kind, value, line))
        line += value.count("\\n")
        pos = match.end()
    tokens.append(Token("EOF", "", line))
    return tokens

# ---------------------------- 2. SYNTAX ANALYSIS ---------------------------

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def current(self):
        return self.tokens[self.i]

    def accept(self, value):
        if self.current().value == value:
            tok = self.current()
            self.i += 1
            return tok
        return None

    def expect(self, value):
        tok = self.accept(value)
        if not tok:
            t = self.current()
            raise SyntaxError(f"Line {t.line}: expected {value!r}, found {t.value!r}")
        return tok

    def expect_kind(self, kind):
        t = self.current()
        if t.kind != kind:
            raise SyntaxError(f"Line {t.line}: expected {kind}, found {t.value!r}")
        self.i += 1
        return t

    def parse(self):
        statements = []
        while self.current().kind != "EOF":
            statements.append(self.statement())
        return ("block", statements)

    def statement(self):
        t = self.current()
        if t.value in ("int", "float"):
            typ = self.current().value
            self.i += 1
            name = self.expect_kind("ID").value
            init = None
            if self.accept("="):
                init = self.expression()
            self.expect(";")
            return ("decl", typ, name, init)

        if t.value == "read":
            self.i += 1
            self.expect("(")
            name = self.expect_kind("ID").value
            self.expect(")")
            self.expect(";")
            return ("read", name)

        if t.value == "write":
            self.i += 1
            self.expect("(")
            expr = self.expression()
            self.expect(")")
            self.expect(";")
            return ("write", expr)

        if t.value == "if":
            self.i += 1
            self.expect("(")
            cond = self.expression()
            self.expect(")")
            yes = self.statement()
            no = None
            if self.accept("else"):
                no = self.statement()
            return ("if", cond, yes, no)

        if t.value == "while":
            self.i += 1
            self.expect("(")
            cond = self.expression()
            self.expect(")")
            body = self.statement()
            return ("while", cond, body)

        if self.accept("{"):
            items = []
            while self.current().value != "}":
                if self.current().kind == "EOF":
                    raise SyntaxError("Unclosed block")
                items.append(self.statement())
            self.expect("}")
            return ("block", items)

        if t.kind == "ID":
            name = self.expect_kind("ID").value
            self.expect("=")
            expr = self.expression()
            self.expect(";")
            return ("assign", name, expr)

        raise SyntaxError(f"Line {t.line}: unexpected token {t.value!r}")

    # Precedence: comparison < addition/subtraction < multiplication/division
    def expression(self):
        node = self.additive()
        while self.current().value in ("<", ">", "<=", ">=", "==", "!="):
            op = self.current().value
            self.i += 1
            node = ("bin", op, node, self.additive())
        return node

    def additive(self):
        node = self.term()
        while self.current().value in ("+", "-"):
            op = self.current().value
            self.i += 1
            node = ("bin", op, node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.current().value in ("*", "/"):
            op = self.current().value
            self.i += 1
            node = ("bin", op, node, self.factor())
        return node

    def factor(self):
        t = self.current()
        if self.accept("("):
            node = self.expression()
            self.expect(")")
            return node
        if self.accept("-"):
            return ("unary", "-", self.factor())
        if t.kind == "INT":
            self.i += 1
            return ("number", t.value, "int")
        if t.kind == "FLOAT":
            self.i += 1
            return ("number", t.value, "float")
        if t.kind == "ID":
            self.i += 1
            return ("var", t.value)
        raise SyntaxError(f"Line {t.line}: expected expression, found {t.value!r}")

# ---------------------------- 3. SEMANTIC ANALYSIS -------------------------

class Semantic:
    def __init__(self):
        self.symbols = {}

    def expression_type(self, node):
        kind = node[0]
        if kind == "number":
            return node[2]
        if kind == "var":
            name = node[1]
            if name not in self.symbols:
                raise TypeError(f"Semantic error: variable '{name}' used before declaration")
            return self.symbols[name]
        if kind == "unary":
            return self.expression_type(node[2])
        if kind == "bin":
            left = self.expression_type(node[2])
            right = self.expression_type(node[3])
            if node[1] in ("<", ">", "<=", ">=", "==", "!="):
                return "int"
            return "float" if "float" in (left, right) else "int"
        raise TypeError("Unknown expression")

    def check(self, node):
        kind = node[0]
        if kind == "block":
            for s in node[1]:
                self.check(s)
        elif kind == "decl":
            _, typ, name, init = node
            if name in self.symbols:
                raise TypeError(f"Semantic error: duplicate declaration of '{name}'")
            self.symbols[name] = typ
            if init is not None:
                source_type = self.expression_type(init)
                if typ == "int" and source_type == "float":
                    raise TypeError(f"Semantic error: cannot assign float expression to int '{name}'")
        elif kind == "assign":
            _, name, expr = node
            if name not in self.symbols:
                raise TypeError(f"Semantic error: assignment to undeclared variable '{name}'")
            source_type = self.expression_type(expr)
            if self.symbols[name] == "int" and source_type == "float":
                raise TypeError(f"Semantic error: cannot assign float expression to int '{name}'")
        elif kind == "read":
            if node[1] not in self.symbols:
                raise TypeError(f"Semantic error: read of undeclared variable '{node[1]}'")
        elif kind == "write":
            self.expression_type(node[1])
        elif kind == "if":
            self.expression_type(node[1])
            self.check(node[2])
            if node[3] is not None:
                self.check(node[3])
        elif kind == "while":
            self.expression_type(node[1])
            self.check(node[2])

# ------------------------ 4. INTERMEDIATE CODE (TAC) -----------------------

class IRGenerator:
    def __init__(self):
        self.code = []
        self.temp_count = 0
        self.label_count = 0

    def temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, *instruction):
        self.code.append(tuple(instruction))

    def expr(self, node):
        kind = node[0]
        if kind == "number":
            return node[1]
        if kind == "var":
            return node[1]
        if kind == "unary":
            value = self.expr(node[2])
            result = self.temp()
            self.emit("neg", result, value)
            return result
        if kind == "bin":
            left = self.expr(node[2])
            right = self.expr(node[3])
            result = self.temp()
            self.emit("bin", result, node[1], left, right)
            return result
        raise ValueError("Invalid expression node")

    def statement(self, node):
        kind = node[0]
        if kind == "block":
            for s in node[1]:
                self.statement(s)
        elif kind == "decl":
            if node[3] is not None:
                self.emit("assign", node[2], self.expr(node[3]))
        elif kind == "assign":
            self.emit("assign", node[1], self.expr(node[2]))
        elif kind == "read":
            self.emit("read", node[1])
        elif kind == "write":
            self.emit("write", self.expr(node[1]))
        elif kind == "if":
            false_label = self.label()
            end_label = self.label() if node[3] is not None else false_label
            condition = self.expr(node[1])
            self.emit("iffalse", condition, false_label)
            self.statement(node[2])
            if node[3] is not None:
                self.emit("goto", end_label)
                self.emit("label", false_label)
                self.statement(node[3])
                self.emit("label", end_label)
            else:
                self.emit("label", false_label)
        elif kind == "while":
            start = self.label()
            end = self.label()
            self.emit("label", start)
            condition = self.expr(node[1])
            self.emit("iffalse", condition, end)
            self.statement(node[2])
            self.emit("goto", start)
            self.emit("label", end)

    def generate(self, ast):
        self.statement(ast)
        return self.code

# ----------------------------- 5. OPTIMIZATION -----------------------------

def is_number(value):
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False

def fmt_number(value):
    if float(value).is_integer():
        return str(int(value))
    return repr(float(value))

def optimize(code):
    # Constant folding and simple algebraic simplification.
    folded = []
    constants = {}
    for ins in code:
        op = ins[0]
        if op == "bin":
            _, dest, operator, a, b = ins
            a = constants.get(a, a)
            b = constants.get(b, b)
            if is_number(a) and is_number(b):
                x, y = float(a), float(b)
                try:
                    result = {
                        "+": lambda: x + y, "-": lambda: x - y,
                        "*": lambda: x * y, "/": lambda: x / y,
                        "<": lambda: x < y, ">": lambda: x > y,
                        "<=": lambda: x <= y, ">=": lambda: x >= y,
                        "==": lambda: x == y, "!=": lambda: x != y
                    }[operator]()
                    constants[dest] = fmt_number(float(result))
                    folded.append(("assign", dest, constants[dest]))
                    continue
                except ZeroDivisionError:
                    pass
            if operator == "+" and b == "0":
                folded.append(("assign", dest, a)); constants.pop(dest, None); continue
            if operator == "*" and b == "1":
                folded.append(("assign", dest, a)); constants.pop(dest, None); continue
            folded.append(("bin", dest, operator, a, b))
            constants.pop(dest, None)
        elif op == "neg":
            _, dest, value = ins
            value = constants.get(value, value)
            if is_number(value):
                constants[dest] = fmt_number(-float(value))
                folded.append(("assign", dest, constants[dest]))
            else:
                folded.append(("neg", dest, value))
                constants.pop(dest, None)
        elif op == "assign":
            _, dest, value = ins
            value = constants.get(value, value)
            if is_number(value):
                constants[dest] = value
            else:
                constants.pop(dest, None)
            folded.append(("assign", dest, value))
        else:
            folded.append(ins)
            # Input and control flow can change values; conservatively clear constants.
            if op in ("read", "label", "goto", "iffalse"):
                constants.clear()

    # Dead temporary elimination: remove temp computations never used.
    result = list(folded)
    changed = True
    while changed:
        changed = False
        used = set()
        for ins in result:
            if ins[0] == "bin":
                used.update((ins[3], ins[4]))
            elif ins[0] in ("assign", "neg", "write", "iffalse"):
                used.add(ins[2] if ins[0] in ("assign", "neg") else ins[1])
        new = []
        for ins in result:
            if ins[0] in ("bin", "neg") and ins[1].startswith("t") and ins[1] not in used:
                changed = True
                continue
            new.append(ins)
        result = new
    return result

# --------------------------- 6. TARGET GENERATION -------------------------

def c_value(value):
    if is_number(value):
        return value
    return value

def generate_c(code, symbols):
    lines = [
        "#include <stdio.h>",
        "int main(void) {"
    ]
    for name, typ in symbols.items():
        # double storage supports both Mini-Lang int and float values.
        lines.append(f"    double {name} = 0.0;")
    temps = sorted({
        item for ins in code for item in ins[1:]
        if isinstance(item, str) and re.fullmatch(r"t\d+", item)
    }, key=lambda x: int(x[1:]))
    for temp in temps:
        lines.append(f"    double {temp} = 0.0;")

    for ins in code:
        op = ins[0]
        if op == "assign":
            lines.append(f"    {ins[1]} = {c_value(ins[2])};")
        elif op == "bin":
            _, dest, operator, a, b = ins
            lines.append(f"    {dest} = ({a} {operator} {b});")
        elif op == "neg":
            lines.append(f"    {ins[1]} = -({ins[2]});")
        elif op == "read":
            lines.append(f'    if (scanf("%lf", &{ins[1]}) != 1) return 1;')
        elif op == "write":
            lines.append(f'    printf("%g\\n", (double)({ins[1]}));')
        elif op == "label":
            lines.append(f"    {ins[1]}: ;")
        elif op == "goto":
            lines.append(f"    goto {ins[1]};")
        elif op == "iffalse":
            lines.append(f"    if (!({ins[1]})) goto {ins[2]};")
    lines += ["    return 0;", "}"]
    return "\n".join(lines) + "\n"

# ------------------------------- DRIVER -----------------------------------

def show_ir(title, code):
    print("\n" + title)
    if not code:
        print("  <empty>")
    for ins in code:
        print("  " + " ".join(map(str, ins)))

def main():
    ap = argparse.ArgumentParser(description="Mini-Lang compiler")
    ap.add_argument("source", help="Mini-Lang source file")
    ap.add_argument("--run", action="store_true", help="run the compiled program")
    args = ap.parse_args()

    try:
        with open(args.source, "r", encoding="utf-8") as f:
            source = f.read()

        tokens = lex(source)
        print("LEXICAL ANALYSIS: successful")
        print("TOKENS:")
        print(" ".join(f"{t.kind}:{t.value}" for t in tokens if t.kind != "EOF"))

        ast = Parser(tokens).parse()
        print("\nSYNTAX ANALYSIS: successful (AST generated)")

        semantic = Semantic()
        semantic.check(ast)
        print("SEMANTIC ANALYSIS: successful")
        print("SYMBOL TABLE:", semantic.symbols)

        generator = IRGenerator()
        original_ir = generator.generate(ast)
        show_ir("ORIGINAL THREE-ADDRESS CODE (TAC)", original_ir)

        optimized_ir = optimize(original_ir)
        show_ir("OPTIMIZED THREE-ADDRESS CODE", optimized_ir)

        c_source = generate_c(optimized_ir, semantic.symbols)
        with open("minilang_backend.c", "w", encoding="utf-8") as f:
            f.write(c_source)

        # GCC translates the generated low-level C representation to assembly,
        # then assembles and links that assembly into a native executable.
        subprocess.run(["gcc", "-S", "-o", "minilang_output.s", "minilang_backend.c"], check=True)
        subprocess.run(["gcc", "-o", "minilang_program", "minilang_backend.c"], check=True)

        print("\nTARGET CODE: minilang_output.s generated")
        print("EXECUTABLE: minilang_program generated")
        print("\nGenerated backend C code:")
        print(c_source)

        if args.run:
            print("PROGRAM OUTPUT:")
            subprocess.run(["./minilang_program"], check=True)

    except (SyntaxError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print("COMPILATION FAILED:", error)
        sys.exit(1)

if __name__ == "__main__":
    main()