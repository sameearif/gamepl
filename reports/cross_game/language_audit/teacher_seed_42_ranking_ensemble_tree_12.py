def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.09405829038039526
            else:
                return -0.024879473201536998
        else:
            if features[6] <= 0.5:
                return 0.0731283053139217
            else:
                return -0.009350207528108929
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.08428577091486847
            else:
                return 0.11636886089350605
        else:
            if features[6] <= 0.5:
                return 0.13640177573659237
            else:
                return 0.17068203052790867
