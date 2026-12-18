def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.12034062824865144
            else:
                return -0.034807183575724675
        else:
            if features[6] <= 0.5:
                return 0.10313988370117706
            else:
                return -0.02846849763936303
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.12104801599366549
            else:
                return 0.15361199224560276
        else:
            if features[5] <= 0.5:
                return 0.16970177882554854
            else:
                return 0.2025578953197143
