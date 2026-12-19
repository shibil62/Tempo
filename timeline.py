def spans(ranges):
    cursor=0.
    for l,r in ranges:
        yield cursor,cursor+(r-l),l,r
        cursor+=r-l

def extract(ranges,start,end):
    result=[]
    for a,b,l,r in spans(ranges):
        x,y=max(a,start),min(b,end)
        if y-x>=.05-1e-8:
            result.append((l+(x-a),l+(y-a)))
    return result

def cut_ranges(ranges,a,b,trim):
    if trim:return extract(ranges,a,b)
    return extract(ranges,0,a)+extract(ranges,b,float('inf'))

def locate(ranges,t):
    for a,b,l,r in spans(ranges):
        if t<b-1e-8:return l+max(0,t-a),r
    return max(l,r-.06),r

def duration(ranges):
    return sum(r-l for l,r in ranges)
