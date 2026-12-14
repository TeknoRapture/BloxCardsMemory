"""Read a conservative Lua table-literal subset without executing Lua.

This is a data reader, not a Lua interpreter. Unsupported expressions remain
opaque nodes with source spans. It never imports, evaluates, or calls source
code. Tables preserve duplicate fields and the distinction between named and
positional keys, which matters for separating cards, abilities, and alt art.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass
from typing import Any, Iterator


class LuaReadError(ValueError):
    """Malformed or unsupported module structure."""


@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    start: int
    end: int


@dataclass
class Field:
    key: Any
    value: "Node"
    explicit: bool
    start: int
    end: int


@dataclass
class Node:
    kind: str
    value: Any
    start: int
    end: int
    line_start: int
    line_end: int

    def fields(self) -> list[Field]:
        return self.value if self.kind == "table" else []

    def get(self, key: Any) -> "Node | None":
        for item in reversed(self.fields()):
            if type(item.key) is type(key) and item.key == key:
                return item.value
        return None

    def scalar(self, key: Any, default: Any = None) -> Any:
        node = self.get(key)
        return node.value if node is not None and node.kind == "literal" else default

    def effective_fields(self) -> list[Field]:
        """Last assignment wins, nil removes a field; retain source order."""
        result: dict[tuple[type, Any], Field] = {}
        for item in self.fields():
            if isinstance(item.key, Node):
                continue
            key = (type(item.key), item.key)
            if item.value.kind == "literal" and item.value.value is None:
                result.pop(key, None)
            else:
                result[key] = item
        return list(result.values())

    def duplicates(self) -> list[str]:
        seen: set[tuple[type, Any]] = set()
        duplicates: list[str] = []
        for item in self.fields():
            if isinstance(item.key, Node):
                continue
            key = (type(item.key), item.key)
            if key in seen:
                duplicates.append(str(item.key))
            seen.add(key)
        return duplicates


_LONG_OPEN = re.compile(r"\[(=*)\[")
_NUMBER = re.compile(
    r"(?:0[xX][0-9A-Fa-f]+(?:\.[0-9A-Fa-f]*)?(?:[pP][+-]?\d+)?"
    r"|(?:\d+\.(?!\.)\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?)"
)
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _long_string(text: str, start: int) -> tuple[str, int] | None:
    match = _LONG_OPEN.match(text, start)
    if match is None:
        return None
    close = "]" + match.group(1) + "]"
    end = text.find(close, match.end())
    if end < 0:
        raise LuaReadError(f"Unterminated long string/comment at offset {start}")
    value = text[match.end():end]
    # Lua ignores a newline immediately after a long-bracket opener.
    if value.startswith("\r\n"):
        value = value[2:]
    elif value.startswith(("\r", "\n")):
        value = value[1:]
    return value.replace("\r\n", "\n").replace("\r", "\n"), end + len(close)


def _quoted_string(text: str, start: int) -> tuple[str, int]:
    quote = text[start]
    pos = start + 1
    out: list[str] = []
    escapes = {"a": "\a", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v"}
    while pos < len(text):
        char = text[pos]
        if char == quote:
            return "".join(out), pos + 1
        if char in "\r\n":
            raise LuaReadError(f"Unescaped newline in quoted string at offset {pos}")
        if char != "\\":
            out.append(char)
            pos += 1
            continue
        pos += 1
        if pos >= len(text):
            break
        escape = text[pos]
        if escape in escapes:
            out.append(escapes[escape])
            pos += 1
        elif escape in "\\\"'":
            out.append(escape)
            pos += 1
        elif escape in "\r\n":
            if text[pos:pos + 2] == "\r\n":
                pos += 1
            out.append("\n")
            pos += 1
        elif escape == "z":
            pos += 1
            while pos < len(text) and text[pos].isspace():
                pos += 1
        elif escape == "x":
            digits = text[pos + 1:pos + 3]
            if not re.fullmatch(r"[0-9a-fA-F]{2}", digits):
                raise LuaReadError(f"Invalid hex string escape at offset {pos}")
            out.append(chr(int(digits, 16)))
            pos += 3
        elif escape == "u" and text[pos + 1:pos + 2] == "{":
            end = text.find("}", pos + 2)
            if end < 0 or not re.fullmatch(r"[0-9a-fA-F]+", text[pos + 2:end]):
                raise LuaReadError(f"Invalid Unicode string escape at offset {pos}")
            try:
                out.append(chr(int(text[pos + 2:end], 16)))
            except ValueError as exc:
                raise LuaReadError("Unicode string escape out of range") from exc
            pos = end + 1
        elif escape.isdigit():
            end = pos
            while end < min(pos + 3, len(text)) and text[end].isdigit():
                end += 1
            number = int(text[pos:end])
            if number > 255:
                raise LuaReadError(f"Decimal string escape out of range at offset {pos}")
            out.append(chr(number))
            pos = end
        else:
            raise LuaReadError(f"Unsupported string escape at offset {pos}")
    raise LuaReadError(f"Unterminated quoted string at offset {start}")


def tokenize(text: str) -> list[Token]:
    tokens: list[Token] = []
    pos = 0
    if text.startswith("\ufeff"):
        pos = 1
    while pos < len(text):
        char = text[pos]
        if char.isspace():
            pos += 1
            continue
        if text.startswith("--", pos):
            long_comment = _long_string(text, pos + 2)
            if long_comment is not None:
                pos = long_comment[1]
            else:
                end = text.find("\n", pos + 2)
                pos = len(text) if end < 0 else end + 1
            continue
        if char in "\"'":
            value, end = _quoted_string(text, pos)
            tokens.append(Token("string", value, pos, end))
            pos = end
            continue
        long = _long_string(text, pos) if char == "[" else None
        if long is not None:
            tokens.append(Token("string", long[0], pos, long[1]))
            pos = long[1]
            continue
        number = _NUMBER.match(text, pos)
        if number is not None:
            raw = number.group()
            if raw.lower().startswith("0x"):
                value = float.fromhex(raw) if "." in raw or "p" in raw.lower() else int(raw, 16)
            else:
                value = float(raw) if any(c in raw for c in ".eE") else int(raw)
            tokens.append(Token("number", value, pos, number.end()))
            pos = number.end()
            continue
        name = _NAME.match(text, pos)
        if name is not None:
            tokens.append(Token("name", name.group(), pos, name.end()))
            pos = name.end()
            continue
        operator = next((op for op in ("...", "..", "::", "==", "~=", "<=", ">=", "//", "<<", ">>", "+=", "-=", "*=", "/=") if text.startswith(op, pos)), None)
        value = operator or char
        tokens.append(Token("symbol", value, pos, pos + len(value)))
        pos += len(value)
    tokens.append(Token("eof", "", len(text), len(text)))
    return tokens


class Reader:
    def __init__(self, text: str):
        self.text = text
        self.tokens = tokenize(text)
        self.pos = 0
        self.newlines = [-1] + [i for i, char in enumerate(text) if char == "\n"]
        self.issues: list[dict[str, Any]] = []

    def token(self, ahead: int = 0) -> Token:
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def line(self, offset: int) -> int:
        return bisect.bisect_left(self.newlines, offset)

    def node(self, kind: str, value: Any, start: int, end: int) -> Node:
        return Node(kind, value, start, end, self.line(start), self.line(max(start, end - 1)))

    def expect(self, value: str) -> Token:
        token = self.token()
        if token.value != value:
            raise LuaReadError(f"Expected {value!r} at line {self.line(token.start)}, found {token.value!r}")
        self.pos += 1
        return token

    def opaque(self, stop: set[str], reason: str = "unsupported expression") -> Node:
        start = self.token().start
        delimiters: list[str] = []
        blocks: list[str] = []
        pending_loop_do = 0
        while self.token().kind != "eof":
            token = self.token()
            value = token.value
            if token.kind == "symbol":
                if not delimiters and not blocks and value in stop:
                    break
                if value in ("(", "[", "{"):
                    delimiters.append({"(": ")", "[": "]", "{": "}"}[value])
                elif value in (")", "]", "}"):
                    if not delimiters or delimiters[-1] != value:
                        raise LuaReadError(f"Unbalanced expression delimiter at line {self.line(token.start)}")
                    delimiters.pop()
            elif token.kind == "name":
                if value in ("function", "if", "for", "while", "repeat"):
                    blocks.append(value)
                    if value in ("for", "while"):
                        pending_loop_do += 1
                elif value == "do":
                    if pending_loop_do:
                        pending_loop_do -= 1
                    else:
                        blocks.append(value)
                elif value == "end" and blocks:
                    blocks.pop()
                elif value == "until" and blocks and blocks[-1] == "repeat":
                    blocks.pop()
            self.pos += 1
        if self.token().kind == "eof" and (delimiters or blocks):
            raise LuaReadError("Unterminated unsupported expression")
        end = self.tokens[max(self.pos - 1, 0)].end
        self.issues.append({"code": "UNSUPPORTED_EXPRESSION", "line_start": self.line(start), "line_end": self.line(max(start, end - 1)), "reason": reason})
        return self.node("unknown", reason, start, end)

    def expression(self, stop: set[str]) -> Node:
        saved = self.pos
        token = self.token()
        if token.value == "{" and token.kind == "symbol":
            node = self.table()
        elif token.kind in ("string", "number"):
            self.pos += 1
            node = self.node("literal", token.value, token.start, token.end)
        elif token.kind == "name" and token.value in ("true", "false", "nil"):
            self.pos += 1
            node = self.node("literal", {"true": True, "false": False, "nil": None}[token.value], token.start, token.end)
        elif token.value == "-" and self.token(1).kind == "number":
            self.pos += 2
            last = self.tokens[self.pos - 1]
            node = self.node("literal", -last.value, token.start, last.end)
        else:
            return self.opaque(stop)
        if self.token().kind == "eof" or (self.token().kind == "symbol" and self.token().value in stop):
            return node
        # A leading literal is not sufficient: e.g. 3 * 4 or "x" .. call().
        self.pos = saved
        return self.opaque(stop, "expression extends beyond a supported literal")

    def table(self) -> Node:
        start = self.expect("{").start
        fields: list[Field] = []
        next_index = 1
        while self.token().value != "}" or self.token().kind != "symbol":
            if self.token().kind == "eof":
                raise LuaReadError(f"Unterminated table at line {self.line(start)}")
            field_start = self.token().start
            if self.token().value == "[" and self.token().kind == "symbol":
                self.pos += 1
                key_node = self.expression({"]"})
                self.expect("]")
                self.expect("=")
                key = key_node.value if key_node.kind == "literal" else key_node
                explicit = True
            elif self.token().kind == "name" and self.token(1).value == "=":
                key = self.token().value
                self.pos += 2
                explicit = True
            else:
                key = next_index
                next_index += 1
                explicit = False
            value = self.expression({",", ";", "}"})
            fields.append(Field(key, value, explicit, field_start, value.end))
            if self.token().value in (",", ";") and self.token().kind == "symbol":
                self.pos += 1
            elif self.token().value != "}" or self.token().kind != "symbol":
                raise LuaReadError(f"Missing table separator at line {self.line(self.token().start)}")
        end = self.expect("}").end
        return self.node("table", fields, start, end)

    def module(self) -> Node:
        # Only a returned literal table is supported. Executable module setup
        # must be separately reviewed and is never evaluated by this reader.
        self.expect("return")
        node = self.expression({";"})
        if self.token().value == ";":
            self.pos += 1
        if self.token().kind != "eof":
            raise LuaReadError(f"Unsupported code after return at line {self.line(self.token().start)}")
        if node.kind != "table":
            raise LuaReadError("Module does not return a supported table literal")
        return node


def read_module(text: str) -> tuple[Node, list[dict[str, Any]]]:
    reader = Reader(text)
    return reader.module(), reader.issues


def walk(node: Node) -> Iterator[Node]:
    yield node
    if node.kind == "table":
        for item in node.fields():
            if isinstance(item.key, Node):
                yield from walk(item.key)
            yield from walk(item.value)
