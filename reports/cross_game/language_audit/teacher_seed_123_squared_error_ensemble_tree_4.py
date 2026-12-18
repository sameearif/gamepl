def evaluate(features):
    if features[7] <= 0.5:
        if features[6] <= 0.5:
            return 0.0686422115522659
        else:
            return 0.003861901937897674
    else:
        if features[1] <= 0.5:
            return -0.021536809691254946
        else:
            return 0.018290053852508967
