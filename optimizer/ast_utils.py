import ast

# Small helpers for the rules that change calls in the ast


def class_name(call):
    """Return the name of the called class, or None if the call has no simple name"""
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def set_arguments(tree, classes, arguments):
    """Set the arguments in every call of the classes"""
    for node in ast.walk(tree):  # every node of the tree, one after another
        if isinstance(node, ast.Call) and class_name(node) in classes:
            # keep all other arguments, then add the new ones
            keywords = []
            for keyword in node.keywords:
                if keyword.arg not in arguments:
                    keywords.append(keyword)
            for name, value in arguments.items():
                keywords.append(ast.keyword(arg=name, value=ast.Constant(value)))
            node.keywords = keywords
    return tree
