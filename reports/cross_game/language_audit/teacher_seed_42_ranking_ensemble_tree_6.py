def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return -0.08437210411718486
            else:
                return 0.037867836711533306
        else:
            if features[4] <= 0.5:
                return 0.042525939361176796
            else:
                return 0.2329811731125968
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.14259867477863744
            else:
                return 0.18521994556230345
        else:
            if features[6] <= 0.5:
                return 0.22163999523192582
            else:
                return 0.2478784050013962
