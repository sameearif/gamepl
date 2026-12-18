def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 0.5:
            if features[1] <= 0.5:
                return -0.08017264698972032
            else:
                return 0.011101461704812248
        else:
            if features[7] <= 0.5:
                return 0.03366634514446912
            else:
                return -0.025124037443204423
    else:
        if features[3] <= 0.5:
            if features[1] <= 0.5:
                return 0.07406396117961976
            else:
                return 0.09009142045963547
        else:
            if features[4] <= 0.5:
                return 0.05978834580638335
            else:
                return 0.04251315036372081
