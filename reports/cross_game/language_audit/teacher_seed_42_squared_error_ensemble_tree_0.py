def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            return 0.10660324566312256
        else:
            return 0.46968283582089554
    else:
        if features[1] <= 0.5:
            return 0.5874558303886925
        else:
            return 0.8768115942028986
