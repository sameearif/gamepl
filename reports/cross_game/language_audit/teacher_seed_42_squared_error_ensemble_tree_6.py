def evaluate(features):
    if features[1] <= 0.5:
        if features[0] <= 0.5:
            return -0.010725314111056093
        else:
            return 0.03587253560435897
    else:
        if features[9] <= 0.5:
            return 0.058521881385254895
        else:
            return 0.00469268642462203
