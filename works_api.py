"""Request handlers for every Works tool. Each takes a dict and returns a dict (JSON)."""
import math
import re

from algorithms import (SORTERS, BinaryTree, DoubleEndedQueue, LinkedList, Stack,
                        evaluate_postfix, infix_to_postfix, postfix_to_infix, tokenize)

# Shared in-memory state (resets when the server restarts)
linked_list = LinkedList()
stack = Stack()
queue = DoubleEndedQueue()
tree = BinaryTree()


# ---------- helpers ----------
def _text(data, key):
    return str(data.get(key, "")).strip()


def _number(raw):
    value = float(raw)
    return int(value) if value.is_integer() else value


def _numbers(raw):
    parts = [p for p in re.split(r"[,\s]+", raw) if p]
    return [_number(p) for p in parts]


def _text_result(message, result="", ok=True):
    return {"type": "text", "ok": ok, "message": message, "result": result}


def _view(kind, items, message="", ok=True):
    return {"type": kind, "ok": ok, "items": items, "message": message}


# ---------- simple calculators ----------
def uppercase(data):
    text = _text(data, "text")
    if not text:
        return _text_result("Please type something first.", ok=False)
    return _text_result("Result:", text.upper())


def circle(data):
    try:
        r = _number(_text(data, "radius"))
    except ValueError:
        return _text_result("Please enter a valid radius.", ok=False)
    if r < 0:
        return _text_result("Radius can't be negative.", ok=False)
    area = round(math.pi * r ** 2, 4)
    return _text_result(f"A = π × r² = 3.14159 × {r}²", f"{area}")


def triangle(data):
    try:
        b = _number(_text(data, "base"))
        h = _number(_text(data, "height"))
    except ValueError:
        return _text_result("Please enter a valid base and height.", ok=False)
    if b < 0 or h < 0:
        return _text_result("Base and height can't be negative.", ok=False)
    return _text_result(f"A = ½ × b × h = ½ × {b} × {h}", f"{round(0.5 * b * h, 4)}")


# ---------- data structures ----------
def linked_list_api(data):
    action, value = data.get("action", ""), _text(data, "value")
    if action in ("insert_head", "insert_tail", "delete", "search") and not value:
        return _view("linked", linked_list.to_list(), "Please enter a value first.", False)
    msg = ""
    if action == "insert_head":
        linked_list.insert_head(value)
        msg = f"Inserted '{value}' at the head."
    elif action == "insert_tail":
        linked_list.insert_tail(value)
        msg = f"Inserted '{value}' at the tail."
    elif action == "delete":
        ok = linked_list.delete(value)
        msg = f"Deleted '{value}'." if ok else f"'{value}' was not found."
    elif action == "search":
        i = linked_list.search(value)
        msg = f"'{value}' found at index {i}." if i >= 0 else f"'{value}' was not found."
    elif action == "clear":
        linked_list.clear()
        msg = "List cleared."
    return _view("linked", linked_list.to_list(), msg)


def stack_api(data):
    action, value = data.get("action", ""), _text(data, "value")
    msg = ""
    if action == "push":
        if not value:
            return _view("stack", stack.to_list(), "Please enter a value first.", False)
        stack.push(value)
        msg = f"Pushed '{value}'."
    elif action == "pop":
        item = stack.pop()
        msg = f"Popped '{item}'." if item is not None else "Stack is empty."
    elif action == "peek":
        item = stack.peek()
        msg = f"Top item: '{item}'." if item is not None else "Stack is empty."
    elif action == "clear":
        stack.clear()
        msg = "Stack cleared."
    return _view("stack", stack.to_list(), msg)


def queue_api(data):
    action, value = data.get("action", ""), _text(data, "value")
    msg = ""
    if action in ("add_front", "add_rear"):
        if not value:
            return _view("queue", queue.to_list(), "Please enter a value first.", False)
        (queue.add_front if action == "add_front" else queue.add_rear)(value)
        msg = f"Added '{value}' to the {'front' if action == 'add_front' else 'rear'}."
    elif action in ("remove_front", "remove_rear"):
        item = (queue.remove_front if action == "remove_front" else queue.remove_rear)()
        side = "front" if action == "remove_front" else "rear"
        msg = f"Removed '{item}' from the {side}." if item is not None else "Queue is empty."
    elif action == "clear":
        queue.clear()
        msg = "Queue cleared."
    return _view("queue", queue.to_list(), msg)


def sorting(data):
    try:
        nums = _numbers(_text(data, "numbers"))
    except ValueError:
        return {"type": "steps", "ok": False, "message": "Use numbers only, e.g. 5, 2, 9, 1."}
    if len(nums) < 2:
        return {"type": "steps", "ok": False, "message": "Enter at least 2 numbers."}
    if len(nums) > 40:
        return {"type": "steps", "ok": False, "message": "Please use 40 numbers or fewer."}
    steps = SORTERS.get(data.get("algorithm"), SORTERS["bubble"])(nums)
    return {"type": "steps", "ok": True, "steps": steps, "message": f"Sorted in {len(steps) - 1} step(s)."}


def binary_tree(data):
    action, raw = data.get("action", ""), _text(data, "value")
    msg, ok = "", True
    try:
        if action == "insert":
            nums = _numbers(raw)
            if not nums:
                raise ValueError
            added = [n for n in nums if tree.insert(n)]
            msg = f"Inserted: {', '.join(map(str, added)) or 'nothing (duplicates skipped)'}."
        elif action == "search":
            n = _number(raw)
            msg = f"{n} {'is' if tree.search(n) else 'is NOT'} in the tree."
        elif action == "clear":
            tree.clear()
            msg = "Tree cleared."
    except ValueError:
        msg, ok = "Please enter valid number(s).", False
    return {
        "type": "tree", "ok": ok, "message": msg, "levels": tree.levels(),
        "inorder": tree.inorder(), "preorder": tree.preorder(), "postorder": tree.postorder(),
    }


def expression(data):
    action, raw = data.get("action", ""), _text(data, "expr")
    fail = lambda m: {"type": "expression", "ok": False, "message": m}
    if not raw:
        return fail("Please enter an expression first.")
    try:
        tokens = tokenize(raw)
        if action == "to_postfix":
            result, steps = infix_to_postfix(tokens)
            return {"type": "expression", "ok": True, "message": "Postfix:", "result": " ".join(result),
                    "columns": ["Token", "Stack", "Output"], "rows": steps}
        if action == "to_infix":
            result, steps = postfix_to_infix(tokens)
            return {"type": "expression", "ok": True, "message": "Infix:", "result": result,
                    "columns": ["Token", "Stack"], "rows": steps}
        if action == "evaluate":
            value, steps = evaluate_postfix(tokens)
            return {"type": "expression", "ok": True, "message": "Answer:", "result": f"{value:g}",
                    "columns": ["Token", "Stack"], "rows": steps}
    except ValueError as err:
        return fail(str(err))
    return fail("Pick an action.")


def contact(data):
    name, email, message = _text(data, "name"), _text(data, "email"), _text(data, "message")
    if not (name and email and message):
        return _text_result("Please fill in your name, email and message.", ok=False)
    print(f"[Contact] {name} <{email}>: {message}")  # replace with email/DB later
    return _text_result(f"Thank you, {name}! Your message was sent. 💌")


HANDLERS = {
    "uppercase": uppercase, "circle": circle, "triangle": triangle,
    "linked-list": linked_list_api, "stack": stack_api, "queue": queue_api,
    "sorting": sorting, "binary-tree": binary_tree, "infix-postfix": expression, "contact": contact,
}
