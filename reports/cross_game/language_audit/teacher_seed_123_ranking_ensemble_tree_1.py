def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.04405396650175283
            else:
                return -0.176866294554151
        else:
            if features[7] <= 0.5:
                return 0.2115471603628118
            else:
                return -0.010521983207939383
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.27440929000170694
            else:
                return 0.21131427871400044
        else:
            if features[6] <= 0.5:
                return 0.41524712679148373
            else:
                return 0.2820094466257325
