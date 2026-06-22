class Node:
    #Узел абстрактного синтаксического дерева (AST) формулы.
    __slots__ = ['type', 'value', 'left', 'right']

    def __init__(self, node_type, value, left=None, right=None):
        self.type = node_type  #'NUM', 'VAR', 'OP'
        self.value = value
        self.left = left
        self.right = right

    def __str__(self):
        #Строковое представление дерева (инфиксная запись со скобками)
        if self.type in ('NUM', 'VAR'):
            return str(self.value)
        
        #Добавляем скобки для операций, чтобы сохранить приоритет при выводе
        left_str = f"({self.left})" if self.left else ""
        right_str = f"({self.right})" if self.right else ""
        return f"{left_str} {self.value} {right_str}"