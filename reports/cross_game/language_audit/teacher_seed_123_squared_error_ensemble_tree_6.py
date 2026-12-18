def evaluate(features):
    if features[7] <= 0.5:
        if features[4] <= 0.5:
            return 0.004422061203490325
        else:
            return 0.0717758539972977
    else:
        if features[4] <= 0.5:
            return -0.0036781364579312366
        else:
            return -0.042295544739551987
