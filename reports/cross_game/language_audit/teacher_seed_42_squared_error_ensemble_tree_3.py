def evaluate(features):
    if features[7] <= 0.5:
        if features[1] <= 0.5:
            return 0.04516423202839138
        else:
            return 0.13842217751553326
    else:
        if features[1] <= 0.5:
            return -0.020495816016254494
        else:
            return 0.018578235190086178
