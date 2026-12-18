def evaluate(features):
    if features[0] <= 0.5:
        if features[4] <= 0.5:
            return 0.016423723056404733
        else:
            return 0.19527691973081435
    else:
        if features[3] <= 0.5:
            return 0.24585484751269207
        else:
            return 0.19216717622951274
