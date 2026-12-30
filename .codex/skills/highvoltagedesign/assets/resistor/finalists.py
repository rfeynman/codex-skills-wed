from probe import *
# The original offset baseline at 160 is checked directly against the archived run.
choices=[Shape(r,z,b,.51,w,90) for r,z,b,w in [
 (2.475,3.515,.15,.16),(2.49,3.53,.15,.16),(2.50,3.54,.15,.16),
 (2.475,3.535,.15,.2),(2.475,3.515,.14,.16),(2.448,3.49,.15,.16),
 (2.50,3.555,.15,.2),(2.46,3.50,.14,.16)]]+[Shape()]
if __name__=='__main__':
    assert make(None,160)==original.read_text()
    print('baseline',solve(base/'baseline',None,160),flush=True)
    batch('matched',[(s,160) for s in choices],keep=True)
