def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.1035425308303702
            else:
                return -0.021014660235625378
        else:
            if features[6] <= 0.5:
                return 0.08350468112308977
            else:
                return -0.0193020001036123
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.08198586545247814
            else:
                return 0.11265304654222238
        else:
            if features[4] <= 0.5:
                return 0.14436202065528117
            else:
                return 0.12011163234923225
