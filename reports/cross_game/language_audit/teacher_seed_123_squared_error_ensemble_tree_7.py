def evaluate(features):
    if features[3] <= 0.5:
        if features[4] <= 0.5:
            return 0.0037620705198701697
        else:
            return 0.03801236640126421
    else:
        if features[9] <= 0.5:
            return -0.036854668139845836
        else:
            return 0.00951949324210357
