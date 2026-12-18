def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.02453589417986939
            else:
                return -0.09298567004278051
        else:
            if features[7] <= 0.5:
                return 0.10998614037015852
            else:
                return -0.0050879764722051215
    else:
        if features[3] <= 0.5:
            if features[1] <= 0.5:
                return 0.16929425881805135
            else:
                return 0.19108871298071292
        else:
            if features[6] <= 0.5:
                return 0.12997809911349067
            else:
                return 0.17775476006060886
