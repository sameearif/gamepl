def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            return 0.017129385399251875
        else:
            return 0.10555041315915586
    else:
        if features[3] <= 0.5:
            return 0.24280707331820178
        else:
            return 0.17181773653384
