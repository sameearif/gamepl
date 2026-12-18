def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 1.5:
            if features[4] <= 0.5:
                return -0.049545383236262674
            else:
                return 0.05614151383682749
        else:
            if features[7] <= 0.5:
                return 0.11202150420573426
            else:
                return -0.03364435074352743
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.07149322395839341
            else:
                return 0.0999091394331867
        else:
            if features[6] <= 0.5:
                return 0.12010694963087876
            else:
                return 0.1542319410187067
