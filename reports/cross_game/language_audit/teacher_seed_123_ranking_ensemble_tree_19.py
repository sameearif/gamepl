def evaluate(features):
    if features[0] <= 0.5:
        if features[2] <= 0.5:
            if features[9] <= 0.5:
                return -0.06756080539454146
            else:
                return -0.01508307715610757
        else:
            if features[7] <= 0.5:
                return 0.09795643034535473
            else:
                return -0.015332887673662532
    else:
        if features[3] <= 0.5:
            if features[6] <= 0.5:
                return 0.06590480304724357
            else:
                return 0.11103534810492519
        else:
            if features[5] <= 0.5:
                return 0.0009392116631132485
            else:
                return 0.10675631208644412
