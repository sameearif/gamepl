def evaluate(features):
    if features[7] <= 0.5:
        if features[0] <= 0.5:
            if features[9] <= 1.5:
                return -0.02029118046923947
            else:
                return 0.10370188528242276
        else:
            if features[1] <= 0.5:
                return 0.0710755815559013
            else:
                return 0.0972928685055751
    else:
        if features[9] <= 0.5:
            if features[4] <= 0.5:
                return -0.0857040539320641
            else:
                return -0.12456061877789608
        else:
            if features[1] <= 0.5:
                return -0.03869640905603215
            else:
                return 0.01671313683694979
