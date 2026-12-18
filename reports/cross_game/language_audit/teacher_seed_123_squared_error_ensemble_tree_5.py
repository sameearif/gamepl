def evaluate(features):
    if features[6] <= 0.5:
        if features[1] <= 0.5:
            return 0.0069004354585311305
        else:
            return 0.05286875815110799
    else:
        if features[0] <= 0.5:
            return -0.016583155973118283
        else:
            return 0.060491660129956604
