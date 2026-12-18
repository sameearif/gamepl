def evaluate(features):
    if features[8] <= 1.5:
        if features[9] <= 0.5:
            return 0.004297310466700161
        else:
            return -0.004436550507823081
    else:
        if features[9] <= 0.5:
            return -0.031718978736685624
        else:
            return 0.017936216267195052
