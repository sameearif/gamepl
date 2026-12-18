def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                if features[4] <= 0.5:
                    return 0.2068003721464961
                else:
                    return 0.3687499999999987
            else:
                if features[9] <= 0.5:
                    return 0.03298515667949431
                else:
                    return 0.05625674665780817
        else:
            if features[7] <= 0.5:
                if features[9] <= 0.5:
                    return 0.8645151695419387
                else:
                    return 0.49003155479059013
            else:
                if features[6] <= 0.5:
                    return 0.33931698774080526
                else:
                    return 0.2500000000000002
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[6] <= 0.5:
                    return 0.691438763376934
                else:
                    return 0.6960227272727285
            else:
                if features[6] <= 0.5:
                    return 0.5573364177131532
                else:
                    return 0.6296296296296303
        else:
            if features[4] <= 0.5:
                if features[5] <= 0.5:
                    return 0.8335240274599539
                else:
                    return 0.845269820119919
            else:
                return 0.9173131170662907
