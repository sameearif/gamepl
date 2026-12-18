def evaluate(features):
    if features[2] <= 0.5:
        if features[1] <= 0.5:
            return -0.006058569516046311
        else:
            return 0.009894172360214311
    else:
        if features[7] <= 0.5:
            return 0.031928158105065024
        else:
            return -0.01309315471182936
