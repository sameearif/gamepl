def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.04503553297106646
            else:
                return -0.18126968311435693
        else:
            if features[7] <= 0.5:
                return 0.2369176995567398
            else:
                return -0.003985608153308449
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.25579435632949427
            else:
                return 0.291284591512213
        else:
            if features[6] <= 0.5:
                return 0.3838725027796628
            else:
                return 0.32187806618075165
