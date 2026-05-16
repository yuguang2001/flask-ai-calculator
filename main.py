import re

from flask import Flask, render_template, request


app = Flask(__name__)
TOKEN_PATTERN = re.compile(r"\s*(\d+(?:\.\d+)?|[+\-*/()])")


def apply_operator(left, operator, right):
    if operator == "+":
        return left + right
    if operator == "-":
        return left - right
    if operator == "*":
        return left * right
    if operator == "/":
        if right == 0:
            raise ZeroDivisionError("不能除以 0")
        return left / right

    raise ValueError("不支持的运算符")


def tokenize(expression):
    tokens = []
    position = 0

    while position < len(expression):
        match = TOKEN_PATTERN.match(expression, position)
        if not match:
            raise ValueError("表达式中包含不支持的字符")

        tokens.append(match.group(1))
        position = match.end()

    return tokens


def calculate(expression):
    tokens = tokenize(expression)
    if not tokens:
        raise ValueError("请输入表达式")

    parser = ExpressionParser(tokens)
    result = parser.parse_expression()

    if parser.has_more_tokens():
        raise ValueError("表达式中括号或运算符位置不正确")

    return result


class ExpressionParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def has_more_tokens(self):
        return self.position < len(self.tokens)

    def peek(self):
        if self.has_more_tokens():
            return self.tokens[self.position]
        return None

    def take(self):
        token = self.peek()
        self.position += 1
        return token

    def parse_expression(self):
        result = self.parse_term()

        while self.peek() in ("+", "-"):
            operator = self.take()
            right = self.parse_term()
            result = apply_operator(result, operator, right)

        return result

    def parse_term(self):
        result = self.parse_factor()

        while self.peek() in ("*", "/"):
            operator = self.take()
            right = self.parse_factor()
            result = apply_operator(result, operator, right)

        return result

    def parse_factor(self):
        token = self.peek()

        if token is None:
            raise ValueError("表达式不能以运算符结尾")

        if token == "+":
            self.take()
            return self.parse_factor()

        if token == "-":
            self.take()
            return -self.parse_factor()

        if token == "(":
            self.take()
            result = self.parse_expression()
            if self.peek() != ")":
                raise ValueError("括号不匹配")
            self.take()
            return result

        if token == ")":
            raise ValueError("括号不匹配")

        self.take()
        return float(token)


@app.route("/", methods=["GET", "POST"])
def index():
    expression = ""
    result = None
    error = None

    if request.method == "POST":
        expression = request.form.get("expression", "").strip()

        try:
            result = calculate(expression)
        except ValueError as exc:
            error = f"输入错误：{exc}"
        except ZeroDivisionError as exc:
            error = f"计算错误：{exc}"

    return render_template(
        "index.html",
        expression=expression,
        result=result,
        error=error,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
