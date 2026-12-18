def evaluate(features):
    if features[2] <= 0.5:
        if features[7] <= 0.5:
            return -0.004388521283163403
        else:
            return 0.0034901431676578666
    else:
        if features[7] <= 0.5:
            return 0.018276422829175642
        else:
            return -0.009891938617272566
