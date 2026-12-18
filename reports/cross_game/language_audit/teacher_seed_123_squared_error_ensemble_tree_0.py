def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            return 0.11373810856183549
        else:
            return 0.4319029850746269
    else:
        if features[1] <= 0.5:
            return 0.6210247349823321
        else:
            return 0.8671497584541062
