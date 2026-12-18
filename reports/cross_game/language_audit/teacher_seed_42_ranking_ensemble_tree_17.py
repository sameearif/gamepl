def evaluate(features):
    if features[0] <= 0.5:
        if features[2] <= 0.5:
            if features[1] <= 0.5:
                return -0.04850296165619355
            else:
                return 0.01576665876732159
        else:
            if features[7] <= 0.5:
                return 0.09455158177989788
            else:
                return -0.023766503103780288
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                return 0.08135588955384569
            else:
                return 0.05976448258952607
        else:
            if features[6] <= 0.5:
                return 0.0964953769439593
            else:
                return 0.13025186205571904
