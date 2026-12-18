def evaluate(features):
    if features[7] <= 0.5:
        if features[1] <= 0.5:
            return 0.1796658071269556
        else:
            return 0.38417895123970486
    else:
        if features[1] <= 0.5:
            return -0.0028986882143585565
        else:
            return 0.08605410447761143
