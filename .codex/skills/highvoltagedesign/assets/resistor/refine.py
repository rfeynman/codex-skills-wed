from solve import *
# Compare construction and numerical references, then adjust one interface at a time.
if __name__=='__main__':
    pool=[None,Shape()]
    for R in [2.448,2.475,2.50,2.525,2.55,2.60]:
        for lip,end in [(.15,100),(.15,90),(.14,90)]:
            pool.append(shape(R,.45,lip,end=end))
    for g,w,h in product([.42,.46,.50],[.16,.20,.25,.32],[.51,.56]):
        pool.append(shape(2.50,g,.15,h,w,90))
    batch('refine',[(s,72) for s in pool])
