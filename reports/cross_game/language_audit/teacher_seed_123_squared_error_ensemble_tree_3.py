def evaluate(features):
    if features[1] <= 0.5:
        if features[0] <= 0.5:
            return -0.004339074916515671
        else:
            return 0.10962362693557988
    else:
        if features[6] <= 0.5:
            return 0.15861289059496958
        else:
            return -0.01222959835266359
