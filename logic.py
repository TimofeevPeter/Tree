from structures import Node

def tokenize(expression):
    #Разбивает строку формулы на список токенов
    tokens = []
    i = 0
    while i < len(expression):
        if expression[i].isspace():
            i += 1
            continue
        if expression[i] in '+-*/()':
            tokens.append(expression[i])
            i += 1
        elif expression[i].isdigit():
            j = i
            while j < len(expression) and expression[j].isdigit():
                j += 1
            tokens.append(expression[i:j])
            i = j
        elif expression[i].isalpha():
            tokens.append(expression[i])
            i += 1
        else:
            raise ValueError(f"Недопустимый символ в формуле: '{expression[i]}'")
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def parse(self):
        if not self.tokens:
            raise ValueError("Пустая формула")
        tree = self._expr()
        if self.pos < len(self.tokens):
            raise ValueError("Лишние символы в конце формулы")
        return tree

    def _expr(self):
        """Expr -> Term (('+' | '-') Term)*"""
        node = self._term()
        while self.pos < len(self.tokens) and self.tokens[self.pos] in ('+', '-'):
            op = self.tokens[self.pos]
            self.pos += 1
            right = self._term()
            node = Node('OP', op, node, right)
        return node

    def _term(self):
        """Term -> Factor (('*' | '/') Factor)*"""
        node = self._factor()
        while self.pos < len(self.tokens) and self.tokens[self.pos] in ('*', '/'):
            op = self.tokens[self.pos]
            self.pos += 1
            right = self._factor()
            node = Node('OP', op, node, right)
        return node

    def _factor(self):
        """Factor -> Number | Variable | '(' Expr ')' | '-' Factor"""
        if self.pos >= len(self.tokens):
            raise ValueError("Неожиданный конец формулы")

        token = self.tokens[self.pos]

        if token == '(':
            self.pos += 1
            node = self._expr()
            if self.pos >= len(self.tokens) or self.tokens[self.pos] != ')':
                raise ValueError("Отсутствует закрывающая скобка ')'")
            self.pos += 1
            return node
        elif token == '-':  #Унарный минус
            self.pos += 1
            right = self._factor()
            #Представляем как (0 - x) для унификации дерева
            return Node('OP', '-', Node('NUM', 0), right)
        elif token.isdigit():
            self.pos += 1
            return Node('NUM', int(token))
        elif token.isalpha() and len(token) == 1:
            self.pos += 1
            return Node('VAR', token)
        else:
            raise ValueError(f"Неожиданный токен: '{token}'")


def is_identical(n1, n2):
    #Проверяет структурное равенство двух поддеревьев
    if n1 is None and n2 is None:
        return True
    if n1 is None or n2 is None:
        return False
    if n1.type != n2.type or n1.value != n2.value:
        return False
    if n1.type == 'OP':
        return is_identical(n1.left, n2.left) and is_identical(n1.right, n2.right)
    return True

def simplify(node):
    """
    Рекурсивно упрощает дерево, вынося общий множитель.
    Паттерны: (f1*f3 ± f2*f3) -> (f1 ± f2)*f3 и (f1*f2 ± f1*f3) -> f1*(f2 ± f3)
    """
    if node is None:
        return None

    #Постобход: сначала упрощаем потомков
    node.left = simplify(node.left)
    node.right = simplify(node.right)

    #Ищем паттерн: (L1 * L2) ± (R1 * R2)
    if node.type == 'OP' and node.value in ('+', '-'):
        if (node.left.type == 'OP' and node.left.value == '*' and
                node.right.type == 'OP' and node.right.value == '*'):
            
            L1, L2 = node.left.left, node.left.right
            R1, R2 = node.right.left, node.right.right

            #Проверяем 4 варианта расположения общего множителя
            if is_identical(L1, R1):
                return Node('OP', '*', Node('OP', node.value, L2, R2), L1)
            if is_identical(L1, R2):
                return Node('OP', '*', Node('OP', node.value, L2, R1), L1)
            if is_identical(L2, R1):
                return Node('OP', '*', Node('OP', node.value, L1, R2), L2)
            if is_identical(L2, R2):
                return Node('OP', '*', Node('OP', node.value, L1, R1), L2)

    return node


def evaluate(node, variables):
    """Вычисляет значение дерева по заданным переменным."""
    if node.type == 'NUM':
        return node.value
    if node.type == 'VAR':
        if node.value not in variables:
            raise ValueError(f"Переменная '{node.value}' не задана для вычисления")
        return variables[node.value]
    if node.type == 'OP':
        left = evaluate(node.left, variables)
        right = evaluate(node.right, variables)
        if node.value == '+': return left + right
        if node.value == '-': return left - right
        if node.value == '*': return left * right
        if node.value == '/':
            if right == 0:
                raise ZeroDivisionError("Деление на ноль при вычислении")
            return left / right
    raise ValueError("Неизвестный тип узла")


def process_formula(expression_str, variables=None):
    """
    Главная функция: парсит, упрощает и вычисляет формулу.
    Возвращает кортеж (упрощенная_строка, результат_вычисления).
    """
    tokens = tokenize(expression_str)
    parser = Parser(tokens)
    tree = parser.parse()
    
    simplified_tree = simplify(tree)
    simplified_str = str(simplified_tree)
    
    result = None
    if variables:
        result = evaluate(simplified_tree, variables)
        
    return simplified_str, result