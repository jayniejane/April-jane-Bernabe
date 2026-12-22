"""Pure data-structure and sorting logic used by the Works pages."""
from collections import deque


# ---------- Linked List ----------
class _Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def insert_head(self, value):
        node = _Node(value)
        node.next = self.head
        self.head = node

    def insert_tail(self, value):
        node = _Node(value)
        if not self.head:
            self.head = node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = node

    def delete(self, value):
        prev, cur = None, self.head
        while cur:
            if cur.value == value:
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                return True
            prev, cur = cur, cur.next
        return False

    def search(self, value):
        cur, index = self.head, 0
        while cur:
            if cur.value == value:
                return index
            cur, index = cur.next, index + 1
        return -1

    def to_list(self):
        items, cur = [], self.head
        while cur:
            items.append(cur.value)
            cur = cur.next
        return items

    def clear(self):
        self.head = None


# ---------- Stack (LIFO) ----------
class Stack:
    def __init__(self):
        self._items = []

    def push(self, value):
        self._items.append(value)

    def pop(self):
        return self._items.pop() if self._items else None

    def peek(self):
        return self._items[-1] if self._items else None

    def to_list(self):
        return list(self._items)  # bottom -> top

    def clear(self):
        self._items.clear()


# ---------- Queue / Deque ----------
class DoubleEndedQueue:
    def __init__(self):
        self._items = deque()

    def add_front(self, value):
        self._items.appendleft(value)

    def add_rear(self, value):
        self._items.append(value)

    def remove_front(self):
        return self._items.popleft() if self._items else None

    def remove_rear(self):
        return self._items.pop() if self._items else None

    def to_list(self):
        return list(self._items)  # front -> rear

    def clear(self):
        self._items.clear()


# ---------- Binary Tree (Binary Search Tree) ----------
class _TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BinaryTree:
    def __init__(self):
        self.root = None

    def insert(self, value):
        """Returns False if the value already exists."""
        node = _TreeNode(value)
        if not self.root:
            self.root = node
            return True
        cur = self.root
        while True:
            if value == cur.value:
                return False
            side = "left" if value < cur.value else "right"
            nxt = getattr(cur, side)
            if nxt is None:
                setattr(cur, side, node)
                return True
            cur = nxt

    def search(self, value):
        cur = self.root
        while cur:
            if value == cur.value:
                return True
            cur = cur.left if value < cur.value else cur.right
        return False

    def inorder(self):
        return self._walk(self.root, "in")

    def preorder(self):
        return self._walk(self.root, "pre")

    def postorder(self):
        return self._walk(self.root, "post")

    def _walk(self, node, order):
        if not node:
            return []
        left = self._walk(node.left, order)
        right = self._walk(node.right, order)
        if order == "in":
            return left + [node.value] + right
        if order == "pre":
            return [node.value] + left + right
        return left + right + [node.value]

    def levels(self):
        result, current = [], [self.root] if self.root else []
        while current:
            result.append([n.value for n in current])
            current = [c for n in current for c in (n.left, n.right) if c]
        return result

    def clear(self):
        self.root = None


# ---------- Sorting (each returns every step for the animation) ----------
def bubble_sort(nums):
    a = list(nums)
    steps = [a[:]]
    for i in range(len(a)):
        swapped = False
        for j in range(len(a) - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                steps.append(a[:])
                swapped = True
        if not swapped:
            break
    return steps


def selection_sort(nums):
    a = list(nums)
    steps = [a[:]]
    for i in range(len(a)):
        smallest = min(range(i, len(a)), key=a.__getitem__)
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            steps.append(a[:])
    return steps


def insertion_sort(nums):
    a = list(nums)
    steps = [a[:]]
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        if a[j + 1] != key:
            a[j + 1] = key
            steps.append(a[:])
    return steps


SORTERS = {
    "bubble": bubble_sort,
    "selection": selection_sort,
    "insertion": insertion_sort,
}


# ---------- Infix / Postfix ----------
import re as _re

_TOKEN = _re.compile(r"\d+\.?\d*|[A-Za-z_]\w*|[-+*/%^()]")
PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 3}


def tokenize(expr):
    """Split an expression into tokens. Raises ValueError on invalid characters."""
    tokens = _TOKEN.findall(expr)
    if "".join(tokens) != "".join(expr.split()):
        raise ValueError("The expression has invalid characters.")
    return tokens


def infix_to_postfix(tokens):
    """Shunting-yard. Returns (postfix_tokens, steps) where steps = [token, stack, output]."""
    stack, output, steps = [], [], []
    for tok in tokens:
        if tok in PRECEDENCE:
            while (stack and stack[-1] != "("
                   and (PRECEDENCE[stack[-1]] > PRECEDENCE[tok]
                        or (PRECEDENCE[stack[-1]] == PRECEDENCE[tok] and tok != "^"))):
                output.append(stack.pop())
            stack.append(tok)
        elif tok == "(":
            stack.append(tok)
        elif tok == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("Mismatched parentheses.")
            stack.pop()
        else:
            output.append(tok)
        steps.append([tok, " ".join(stack), " ".join(output)])
    while stack:
        top = stack.pop()
        if top == "(":
            raise ValueError("Mismatched parentheses.")
        output.append(top)
        steps.append(["pop " + top, " ".join(stack), " ".join(output)])
    return output, steps


def postfix_to_infix(tokens):
    """Returns (infix_string, steps) where steps = [token, stack]."""
    stack, steps = [], []
    for tok in tokens:
        if tok in PRECEDENCE:
            if len(stack) < 2:
                raise ValueError("Invalid postfix expression.")
            b, a = stack.pop(), stack.pop()
            stack.append(f"({a} {tok} {b})")
        else:
            stack.append(tok)
        steps.append([tok, "  |  ".join(stack)])
    if len(stack) != 1:
        raise ValueError("Invalid postfix expression.")
    result = stack[0]
    if result.startswith("(") and result.endswith(")"):
        result = result[1:-1]
    return result, steps


def evaluate_postfix(tokens):
    """Returns (value, steps) where steps = [token, stack]. Numbers only."""
    ops = {
        "+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b,
        "/": lambda a, b: a / b, "%": lambda a, b: a % b, "^": lambda a, b: a ** b,
    }
    stack, steps = [], []
    for tok in tokens:
        if tok in ops:
            if len(stack) < 2:
                raise ValueError("Invalid postfix expression.")
            b, a = stack.pop(), stack.pop()
            try:
                stack.append(ops[tok](a, b))
            except ZeroDivisionError:
                raise ValueError("Can't divide by zero.")
        else:
            try:
                stack.append(float(tok))
            except ValueError:
                raise ValueError(f"'{tok}' is not a number. Use numbers only to evaluate.")
        steps.append([tok, " ".join(f"{v:g}" for v in stack)])
    if len(stack) != 1:
        raise ValueError("Invalid postfix expression.")
    return stack[0], steps
