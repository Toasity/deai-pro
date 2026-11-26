from optimizer.ast_utils import set_arguments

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


def n_jobs(tree):
    """Sets n_jobs=-1 in calls"""
    return set_arguments(tree, N_JOBS_CLASSES, {"n_jobs": -1})
