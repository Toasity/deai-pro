import ast

# Let sklearn models with an n_jobs parameter use all CPU cores
# NOTE: usually seeds were set before 

N_JOBS_CLASSES = {
    # spaceship_titanic
    "RandomForestClassifier",
    # nyc_taxi
    "RandomForestRegressor", "ExtraTreesRegressor",
    # not used in any trajectory yet
    "ExtraTreesClassifier",
    # other sklearn 
    "IsolationForest", "RandomTreesEmbedding",
    "BaggingClassifier", "BaggingRegressor",
    "KNeighborsClassifier", "KNeighborsRegressor",
}


def class_name(call):
    """Return the name of the called class, or None if the call has no simple name"""
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def n_jobs(tree):
    """Sets n_jobs=-1 in calls"""
    for node in ast.walk(tree):  # every node of the tree, one after another
        if isinstance(node, ast.Call) and class_name(node) in N_JOBS_CLASSES:
            # keep all arguments except n_jobs, then add n_jobs=-1
            keywords = []
            for keyword in node.keywords:
                if keyword.arg != "n_jobs":
                    keywords.append(keyword)
            keywords.append(ast.keyword(arg="n_jobs", value=ast.Constant(-1)))
            node.keywords = keywords
    return tree
