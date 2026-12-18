def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.027258159848953453
            else:
                return -0.10251700881139676
        else:
            if features[6] <= 0.5:
                return 0.11240506566127902
            else:
                return -0.015267845878376889
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.16143570393869328
            else:
                return 0.1913592751772333
        else:
            if features[5] <= 0.5:
                return 0.21771449975144191
            else:
                return 0.20544394658798598
