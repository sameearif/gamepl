def evaluate(features):
    if features[3] <= 0.5:
        if features[6] <= 0.5:
            return 0.020110110498563982
        else:
            return -0.0059752538407111715
    else:
        if features[9] <= 0.5:
            return -0.02646447460437583
        else:
            return 0.0005582815156650208
