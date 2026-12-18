def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.03904024107141066
            else:
                return -0.1448797380646713
        else:
            if features[7] <= 0.5:
                return 0.19375264156352412
            else:
                return 0.0006316698178920381
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.18537366964336235
            else:
                return 0.2355357659961914
        else:
            if features[4] <= 0.5:
                return 0.30990985844528407
            else:
                return 0.32447624967916006
