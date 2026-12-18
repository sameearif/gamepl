def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.10963418728378503
            else:
                return -0.0378465940859355
        else:
            if features[6] <= 0.5:
                return 0.09127081349906649
            else:
                return -0.015546255727713662
    else:
        if features[3] <= 0.5:
            if features[1] <= 0.5:
                return 0.15729846281200976
            else:
                return 0.1731034922343502
        else:
            if features[6] <= 0.5:
                return 0.1182198415639231
            else:
                return 0.16178755978920806
