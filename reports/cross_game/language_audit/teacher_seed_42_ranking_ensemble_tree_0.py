def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.05000000000000011
            else:
                return -0.20961727183513912
        else:
            if features[7] <= 0.5:
                return 0.3040476190476223
            else:
                return -0.0019531249999999913
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.2395209580838325
            else:
                return 0.29396551724137976
        else:
            if features[6] <= 0.5:
                return 0.4590476190476194
            else:
                return 0.4041666666666664
