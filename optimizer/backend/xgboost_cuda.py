from optimizer.ast_utils import set_arguments

# Train XGBoost models on the GPU instead of the CPU
# NOTE: the results are not exactly the same as on the CPU (other sampling and order of sums), so scores can move a little

XGBOOST_CLASSES = {
    # spaceship_titanic
    "XGBClassifier",
    # house_price
    "XGBRegressor",
    # not used in any trajectory yet
    "XGBRanker", "XGBRFClassifier", "XGBRFRegressor",
}


def xgboost_cuda(tree):
    """Sets device="cuda" in calls"""
    return set_arguments(tree, XGBOOST_CLASSES, {"device": "cuda"})
