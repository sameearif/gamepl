def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return -0.1020746442959219
            else:
                return 0.059078437354257635
        else:
            if features[4] <= 0.5:
                return 0.03729817561790702
            else:
                return 0.2950300875211925
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.20558357327403587
            else:
                return 0.1555643746948507
        else:
            if features[5] <= 0.5:
                return 0.24675943445069526
            else:
                return 0.30184313362443294
