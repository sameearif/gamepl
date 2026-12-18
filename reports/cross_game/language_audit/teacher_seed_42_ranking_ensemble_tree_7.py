def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.12107030361018412
            else:
                return -0.044866181214574766
        else:
            if features[7] <= 0.5:
                return 0.12193354119291573
            else:
                return -0.00142400021640874
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.12776413949506862
            else:
                return 0.16868087145976673
        else:
            if features[6] <= 0.5:
                return 0.20198969872196273
            else:
                return 0.23159514193538733
