def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.09876329677121277
            else:
                return -0.02799560942095592
        else:
            if features[7] <= 0.5:
                return 0.08464825525247077
            else:
                return -0.0004019156805359249
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.09070898487160008
            else:
                return 0.12407507739599369
        else:
            if features[6] <= 0.5:
                return 0.14687917277812987
            else:
                return 0.1809364814182221
