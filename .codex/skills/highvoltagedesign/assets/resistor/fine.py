from solve import *
if __name__=='__main__':
    targets=[None,Shape(),shape(2.50,.49,.15),shape(2.448,.45,.15,end=90)]
    for R,g,b in product([2.475,2.49,2.5],[.445,.470],[.14,.15]):
        targets.append(shape(R,g,b,end=90))
    batch('fine',[(s,100) for s in targets])
