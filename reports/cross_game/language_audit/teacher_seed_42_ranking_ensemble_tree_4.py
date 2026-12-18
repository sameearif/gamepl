def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.03580757628251071
            else:
                return -0.12863597307036187
        else:
            if features[7] <= 0.5:
                return 0.165955512764641
            else:
                return 0.0020459065724806524
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.17051723071352615
            else:
                return 0.21890916753760264
        else:
            if features[5] <= 0.5:
                return 0.2866489104909325
            else:
                return 0.2733932879652502
