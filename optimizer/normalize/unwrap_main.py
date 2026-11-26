import ast


def is_main_guard(node):
    return (
        isinstance(node, ast.If)
        and ast.unparse(node.test) == "__name__ == '__main__'"
        and len(node.body) == 1
        and ast.unparse(node.body[0]) == "main()"
    )


def has_return(func):
    # only returns of func itself, not of functions defined inside it
    todo = list(func.body)
    while todo:
        node = todo.pop()
        if isinstance(node, ast.Return):
            return True
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            todo.extend(ast.iter_child_nodes(node))
    return False


def unwrap_main(tree):
    # def main(): ...  +  if __name__ == "__main__": main()   ->   main's body at module level
    main = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"), None)
    if main is None or main.args.args or has_return(main):
        return tree
    if not any(is_main_guard(n) for n in tree.body):
        return tree

    body = []
    for node in tree.body:
        if node is main:
            continue
        if is_main_guard(node):
            body.extend(main.body)
        else:
            body.append(node)
    tree.body = body
    return tree
