def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.046149861699258575
            else:
                return -0.18537486636120876
        else:
            if features[7] <= 0.5:
                return 0.263126243429762
            else:
                return -0.001745845581922765
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.2196331008170647
            else:
                return 0.272749959845356
        else:
            if features[6] <= 0.5:
                return 0.4051154321848001
            else:
                return 0.37183584702783506
