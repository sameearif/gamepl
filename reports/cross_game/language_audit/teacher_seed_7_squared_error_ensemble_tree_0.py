def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            return 0.10982092893116956
        else:
            return 0.4528917910447761
    else:
        if features[1] <= 0.5:
            return 0.6201413427561837
        else:
            return 0.8478260869565217
