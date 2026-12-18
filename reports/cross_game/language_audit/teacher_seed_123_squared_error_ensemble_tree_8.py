def evaluate(features):
    if features[9] <= 2.5:
        if features[6] <= 0.5:
            return 0.004409923696662738
        else:
            return -0.004539718327674856
    else:
        if features[4] <= 0.5:
            return 0.12626706191695972
        else:
            return -0.055628434618783244
