def evaluate(features):
    if features[3] <= 0.5:
        if features[9] <= 0.5:
            return 0.009554426855478273
        else:
            return -0.0042007277531498485
    else:
        if features[9] <= 0.5:
            return -0.018114666002829717
        else:
            return 0.007435776220622785
